// The companion's window on macOS. Compiled on the user's machine by `attelage install`.
// Settings: ATTELAGE_SHEET, ATTELAGE_ZOOM, ATTELAGE_POSITION ("x y"). No arguments: Cocoa would take them for files to open.
// Input, one per line:  show <row> <ms> | badge <x,y,w,h,rrggbb;...> | sheet <path> | zoom <n> | corner | menu <json>      End of input = close.
// Output, one per line: ready | place <x> <y> | menu <id>
#import <Cocoa/Cocoa.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

enum { W = 136, H = 88, FRAMES = 8, ROWS = 5, MAX_RECTS = 512 };

typedef struct { int x, y, w, h; unsigned color; } Rect_;

static NSImage *loadSheet(NSString *path) {
    NSImageRep *rep = [NSBitmapImageRep imageRepWithContentsOfFile:path];
    if (!rep) return nil;
    [rep setSize:NSMakeSize([rep pixelsWide], [rep pixelsHigh])];
    NSImage *image = [[NSImage alloc] initWithSize:[rep size]];
    [image addRepresentation:rep];
    return image;
}

@interface Companion : NSView {
    NSImage *sheet;
    NSMutableData *input;
    int row, frame_, zoom, rects;
    Rect_ badge[MAX_RECTS];
    double step, elapsed;
    NSPoint grab;
}
- (id)initWithSheet:(NSImage *)s zoom:(int)z;
- (void)corner;
- (void)tick:(NSTimer *)t;
@end

@implementation Companion
- (id)initWithSheet:(NSImage *)s zoom:(int)z {
    self = [super initWithFrame:NSMakeRect(0, 0, W * z, H * z)];
    if (self) {
        sheet = s;
        zoom = z;
        row = 4;
        step = 0.3;
        input = [[NSMutableData alloc] init];
    }
    return self;
}
- (BOOL)isOpaque { return NO; }
- (BOOL)acceptsFirstMouse:(NSEvent *)e { return YES; }
- (void)drawRect:(NSRect)r {
    [[NSColor clearColor] set];
    NSRectFillUsingOperation([self bounds], NSCompositingOperationCopy);
    [[NSGraphicsContext currentContext] setImageInterpolation:NSImageInterpolationNone];
    [sheet drawInRect:[self bounds]
             fromRect:NSMakeRect(frame_ * W, (ROWS - 1 - row) * H, W, H)
            operation:NSCompositingOperationSourceOver
             fraction:1.0];
    for (int i = 0; i < rects; i++) {  // the agent counter; Cocoa counts from the bottom
        Rect_ b = badge[i];
        [[NSColor colorWithCalibratedRed:((b.color >> 16) & 255) / 255.0
                                   green:((b.color >> 8) & 255) / 255.0
                                    blue:(b.color & 255) / 255.0
                                   alpha:1.0] set];
        NSRectFill(NSMakeRect(b.x * zoom, (H - b.y - b.h) * zoom, b.w * zoom, b.h * zoom));
    }
}

- (void)say:(NSString *)line {
    printf("%s\n", [line UTF8String]);
    fflush(stdout);
}
- (void)tellPlace {
    NSPoint o = [[self window] frame].origin;
    [self say:[NSString stringWithFormat:@"place %d %d", (int)o.x, (int)o.y]];
}
- (void)mouseDown:(NSEvent *)e {
    if ([e modifierFlags] & NSEventModifierFlagControl) { [self rightMouseDown:e]; return; }
    NSPoint s = [NSEvent mouseLocation], o = [[self window] frame].origin;
    grab = NSMakePoint(s.x - o.x, s.y - o.y);
}
- (void)mouseDragged:(NSEvent *)e {
    NSPoint s = [NSEvent mouseLocation];
    [[self window] setFrameOrigin:NSMakePoint(s.x - grab.x, s.y - grab.y)];
}
- (void)mouseUp:(NSEvent *)e { [self tellPlace]; }
- (void)rightMouseDown:(NSEvent *)e {
    if ([self menu]) [NSMenu popUpContextMenu:[self menu] withEvent:e forView:self];
}
- (void)choose:(NSMenuItem *)item { [self say:[@"menu " stringByAppendingString:[item representedObject]]]; }

- (NSMenu *)build:(NSArray *)items {
    NSMenu *m = [[NSMenu alloc] initWithTitle:@""];
    [m setAutoenablesItems:NO];
    for (id it in items) {
        if (![it isKindOfClass:[NSDictionary class]]) { [m addItem:[NSMenuItem separatorItem]]; continue; }
        NSString *choice = [it objectForKey:@"id"];
        NSMenuItem *entry = [[NSMenuItem alloc] initWithTitle:[it objectForKey:@"label"]
                                                       action:choice ? @selector(choose:) : NULL
                                                keyEquivalent:@""];
        [m addItem:entry];
        NSArray *sub = [it objectForKey:@"items"];
        if (sub) [m setSubmenu:[self build:sub] forItem:entry];
        [entry setEnabled:choice != nil || sub != nil];
        if (choice) {
            [entry setTarget:self];
            [entry setRepresentedObject:choice];
        }
        if ([[it objectForKey:@"check"] boolValue]) [entry setState:1];
    }
    return m;
}

- (void)corner {
    NSRect v = [[[NSScreen screens] objectAtIndex:0] visibleFrame];  // without the Dock and the menu bar
    [[self window] setFrameOrigin:NSMakePoint(NSMaxX(v) - W * zoom - 12, NSMinY(v))];
}
- (void)obey:(NSString *)line {
    NSRange space = [line rangeOfString:@" "];
    NSString *order = space.length ? [line substringToIndex:space.location] : line;
    NSString *rest = space.length ? [line substringFromIndex:space.location + 1] : @"";
    if ([order isEqualToString:@"show"]) {
        int r, ms;
        if (sscanf([rest UTF8String], "%d %d", &r, &ms) == 2 && r >= 0 && r < ROWS && ms >= 20) {
            row = r;
            step = ms / 1000.0;
            frame_ = 0;
            elapsed = 0;
        }
    } else if ([order isEqualToString:@"badge"]) {
        rects = 0;
        for (NSString *part in [rest componentsSeparatedByString:@";"]) {
            Rect_ b;
            if (rects < MAX_RECTS && sscanf([part UTF8String], "%d,%d,%d,%d,%x", &b.x, &b.y, &b.w, &b.h, &b.color) == 5) badge[rects++] = b;
        }
    } else if ([order isEqualToString:@"sheet"]) {
        NSImage *s = loadSheet(rest);
        if (s) sheet = s;
    } else if ([order isEqualToString:@"zoom"]) {
        int z = [rest intValue];
        if (z >= 1 && z <= 4 && z != zoom) {
            zoom = z;
            NSRect f = [[self window] frame];
            [[self window] setFrame:NSMakeRect(NSMaxX(f) - W * z, NSMinY(f), W * z, H * z) display:YES];
            [self tellPlace];
        }
    } else if ([order isEqualToString:@"corner"]) {
        [self corner];
        [self tellPlace];
    } else if ([order isEqualToString:@"menu"]) {
        id items = [NSJSONSerialization JSONObjectWithData:[rest dataUsingEncoding:NSUTF8StringEncoding] options:0 error:NULL];
        if ([items isKindOfClass:[NSArray class]]) [self setMenu:[self build:items]];
    }
    [self setNeedsDisplay:YES];
}
- (void)tick:(NSTimer *)t {
    char part[4096];
    ssize_t n;
    while ((n = read(0, part, sizeof part)) > 0) [input appendBytes:part length:(NSUInteger)n];
    if (n == 0) { [NSApp terminate:nil]; return; }
    for (;;) {
        const char *bytes = [input bytes];
        const char *end = [input length] ? memchr(bytes, '\n', [input length]) : NULL;
        if (!end) break;
        NSUInteger size = (NSUInteger)(end - bytes);
        NSString *line = [[NSString alloc] initWithBytes:bytes length:size encoding:NSUTF8StringEncoding];
        [input replaceBytesInRange:NSMakeRange(0, size + 1) withBytes:NULL length:0];
        if (line) [self obey:line];
    }
    elapsed += [t timeInterval];
    if (elapsed >= step) {
        elapsed = 0;
        frame_ = (frame_ + 1) % FRAMES;
        [self setNeedsDisplay:YES];
    }
}
@end

int main(void) {
    @autoreleasepool {
        const char *path = getenv("ATTELAGE_SHEET"), *z = getenv("ATTELAGE_ZOOM"), *position = getenv("ATTELAGE_POSITION");
        if (!path) return 2;
        int zoom = z ? atoi(z) : 0, x, y;
        if (zoom < 1 || zoom > 4) zoom = 2;
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];  // neither Dock nor Cmd+Tab
        NSImage *sheet = loadSheet([NSString stringWithUTF8String:path]);
        if (!sheet) return 3;
        // NonactivatingPanel: clicking the companion does not take the keyboard away from the terminal.
        NSPanel *panel = [[NSPanel alloc] initWithContentRect:NSMakeRect(0, 0, W * zoom, H * zoom)
                                                    styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
                                                      backing:NSBackingStoreBuffered
                                                        defer:NO];
        [panel setOpaque:NO];
        [panel setBackgroundColor:[NSColor clearColor]];
        [panel setHasShadow:NO];
        [panel setHidesOnDeactivate:NO];
        [panel setReleasedWhenClosed:NO];
        [panel setLevel:NSStatusWindowLevel];
        [panel setCollectionBehavior:NSWindowCollectionBehaviorCanJoinAllSpaces | NSWindowCollectionBehaviorStationary |
                                     NSWindowCollectionBehaviorFullScreenAuxiliary];
        Companion *companion = [[Companion alloc] initWithSheet:sheet zoom:zoom];
        [panel setContentView:companion];
        BOOL placed = NO;
        if (position && sscanf(position, "%d %d", &x, &y) == 2) {
            NSRect r = NSMakeRect(x, y, W * zoom, H * zoom);
            for (NSScreen *s in [NSScreen screens])
                if (NSIntersectsRect(NSInsetRect(r, 40, 30), [s visibleFrame])) placed = YES;
            [panel setFrameOrigin:r.origin];
        }
        if (!placed) [companion corner];  // unknown position, or on a screen that was unplugged
        [panel orderFrontRegardless];
        fcntl(0, F_SETFL, fcntl(0, F_GETFL) | O_NONBLOCK);
        NSTimer *timer = [NSTimer timerWithTimeInterval:0.025 target:companion selector:@selector(tick:) userInfo:nil repeats:YES];
        // Keeps moving while the window is dragged or the menu is open.
        [[NSRunLoop currentRunLoop] addTimer:timer forMode:NSDefaultRunLoopMode];
        [[NSRunLoop currentRunLoop] addTimer:timer forMode:NSEventTrackingRunLoopMode];
#ifdef __APPLE__
        // Otherwise macOS slows down the timers of background apps. The computer can still go to sleep.
        id activity = [[NSProcessInfo processInfo] beginActivityWithOptions:NSActivityUserInitiatedAllowingIdleSystemSleep
                                                                     reason:@"animation"];
        (void)activity;
#endif
        printf("ready\n");
        fflush(stdout);
        [NSApp run];
    }
    return 0;
}
