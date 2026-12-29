"""The companion's window: Tkinter on Windows and Linux, a small native program on macOS."""
import json
import os
import sys
import time
import traceback

from . import paths
from .companions import FRAMES, HEIGHT, WIDTH
from .core import Core
from .state import STATES

KEY = "#ff00fe"  # the color Windows makes transparent


def lock():
    """One instance only. The lock vanishes with the process."""
    f = open(os.path.join(paths.DATA, "lock"), "a+")
    try:
        if paths.WIN:
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        return None
    return f


class Windows:
    """A key color made transparent by the system, which also lets clicks through."""
    background = KEY

    def __init__(self):
        import ctypes
        from ctypes import wintypes
        self.c, self.w = ctypes, wintypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
        u = self.u = ctypes.WinDLL("user32")
        u.GetAncestor.restype = wintypes.HWND
        u.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int] * 4 + [wintypes.UINT]

    def created(self, root, core):
        self.root = root
        root.attributes("-transparentcolor", KEY)
        root.attributes("-topmost", True)

    def bounds(self):
        x, y, w, h = (self.u.GetSystemMetrics(i) for i in (76, 77, 78, 79))  # every screen
        return x, y, x + w, y + h

    def corner(self):
        r = self.w.RECT()
        self.u.SystemParametersInfoW(0x30, 0, self.c.byref(r), 0)  # main screen without the taskbar
        return r.right, r.bottom

    def ready(self, core):
        from .notify import WindowsBalloon
        self.hwnd = self.w.HWND(self.u.GetAncestor(self.root.winfo_id(), 2))
        # neither taskbar nor Alt+Tab, and a click does not take the keyboard
        self.u.SetWindowLongW(self.hwnd, -20, self.u.GetWindowLongW(self.hwnd, -20) | 0x80 | 0x08000000)
        self.balloon = WindowsBalloon(self.hwnd)
        self.timer = None

        def show(title, text):
            self.balloon.show(title, text)
            if self.timer:
                self.root.after_cancel(self.timer)
            self.timer = self.root.after(10000, self.balloon.hide)
        core.notifier = show

    def sheet(self, image):
        pass

    def no_background(self):
        pass

    def cut(self, row, frame, zoom, badge):
        pass

    def front(self):
        # NOSIZE | NOMOVE | NOACTIVATE: back to the front without stealing the keyboard
        self.u.SetWindowPos(self.hwnd, self.w.HWND(-1), 0, 0, 0, 0, 0x13)

    def closing(self):
        self.balloon.hide()


class Linux:
    """X11 (or XWayland): the window is cut out along the pixels of the drawing."""
    background = "#2b1d26"

    def __init__(self):
        import ctypes
        self.c = ctypes

        class Rect(ctypes.Structure):
            _fields_ = [("x", ctypes.c_short), ("y", ctypes.c_short), ("w", ctypes.c_ushort), ("h", ctypes.c_ushort)]
        self.Rect = Rect
        self.x, self.ext = ctypes.CDLL("libX11.so.6"), ctypes.CDLL("libXext.so.6")
        p, i, u = ctypes.c_void_p, ctypes.c_int, ctypes.c_ulong
        self.x.XOpenDisplay.restype = p
        self.x.XOpenDisplay.argtypes = [ctypes.c_char_p]
        self.x.XFlush.argtypes = self.x.XFree.argtypes = [p]
        self.x.XRaiseWindow.argtypes = [p, u]
        self.x.XSetWindowBackgroundPixmap.argtypes = [p, u, u]
        self.x.XQueryTree.argtypes = [p, u, p, p, p, p]
        self.ext.XShapeQueryExtension.argtypes = [p, p, p]
        self.ext.XShapeCombineRectangles.argtypes = [p, u, i, i, i, p, i, i, i]
        self.d = self.x.XOpenDisplay(None)
        a, b = i(), i()
        if not self.d or not self.ext.XShapeQueryExtension(self.d, ctypes.byref(a), ctypes.byref(b)):
            raise RuntimeError("No X11 display with the Shape extension (on Wayland, XWayland is required).")

    def created(self, root, core):
        self.root = root

    def sheet(self, image):
        """Lists the opaque runs of every frame once and for all."""
        self.runs = {}
        for row in range(len(STATES)):
            for frame in range(FRAMES):
                runs = self.runs[row, frame] = []
                for y in range(HEIGHT):
                    start = None
                    for x in range(WIDTH + 1):
                        solid = x < WIDTH and not image.transparency_get(frame * WIDTH + x, row * HEIGHT + y)
                        if solid and start is None:
                            start = x
                        elif not solid and start is not None:
                            runs.append((start, y, x - start))
                            start = None

    def bounds(self):
        r = self.root
        x, y = r.winfo_vrootx(), r.winfo_vrooty()
        return x, y, x + r.winfo_vrootwidth(), y + r.winfo_vrootheight()

    def corner(self):
        # The main screen when xrandr knows it, else the whole desktop. 48 px are left for a possible panel.
        import re
        import subprocess
        try:
            out = subprocess.run(["xrandr", "--query"], capture_output=True, text=True, timeout=3).stdout
            found = re.findall(r" connected (primary )?(\d+)x(\d+)\+(\d+)\+(\d+)", out)
        except (OSError, subprocess.SubprocessError):
            found = []
        if found:
            _, w, h, x, y = max(found, key=lambda m: bool(m[0]))
            return int(x) + int(w), int(y) + int(h) - 48
        b = self.bounds()
        return b[2], b[3] - 48

    def ready(self, core):
        # Tk puts its window inside a wrapper: that one, right below the root, is the one to cut.
        c = self.c
        self.window = self.root.winfo_id()
        while True:
            top, parent, children, n = c.c_ulong(), c.c_ulong(), c.c_void_p(), c.c_uint()
            if not self.x.XQueryTree(self.d, self.window, c.byref(top), c.byref(parent), c.byref(children), c.byref(n)):
                raise RuntimeError("X11 window not found.")
            if children:
                self.x.XFree(children)
            if parent.value in (0, top.value):
                break
            self.window = parent.value

    def no_background(self):
        """Nothing to clear: otherwise X paints the outline in a dark color before each frame."""
        windows = (self.root.winfo_id(), self.root.winfo_children()[0].winfo_id())
        self.root.update()  # both X connections must know the same windows
        for w in windows:
            self.x.XSetWindowBackgroundPixmap(self.d, w, 0)

    def cut(self, row, frame, zoom, badge):
        runs = self.runs[row, frame]
        r = (self.Rect * len(runs))(*[(x * zoom, y * zoom, n * zoom, zoom) for x, y, n in runs])
        extra = (self.Rect * len(badge))(*[(x * zoom, y * zoom, w * zoom, h * zoom) for x, y, w, h, _c in badge])
        self.ext.XShapeCombineRectangles(self.d, self.window, 0, 0, 0, r, len(runs), 0, 3)
        if badge:
            self.ext.XShapeCombineRectangles(self.d, self.window, 0, 0, 0, extra, len(badge), 1, 0)  # 1 = union, any order
        self.x.XFlush(self.d)

    def front(self):
        self.x.XRaiseWindow(self.d, self.window)
        self.x.XFlush(self.d)

    def closing(self):
        pass


def run_tk(core):
    import tkinter as tk

    system = Windows() if paths.WIN else Linux()
    root = tk.Tk()
    root.withdraw()
    root.title("Attelage")
    root.overrideredirect(True)
    root.configure(bg=system.background)
    system.created(root, core)
    canvas = tk.Canvas(root, bg=system.background, bd=0, highlightthickness=0, cursor="fleur")
    picture = canvas.create_image(0, 0, anchor="nw")
    canvas.pack()
    v = {"frame": 0, "state": "idle", "pos": [0, 0], "grab": None, "zoom": 0, "sheet": None, "menu": None, "badge": []}
    images = {}

    def place(x, y):
        x0, y0, x1, y1 = system.bounds()
        w, h = WIDTH * v["zoom"], HEIGHT * v["zoom"]
        v["pos"] = [max(x0, min(int(x), x1 - w)), max(y0, min(int(y), y1 - h))]
        root.geometry("+%d+%d" % tuple(v["pos"]))

    def corner():
        x, y = system.corner()
        place(x - WIDTH * v["zoom"] - 12, y - HEIGHT * v["zoom"])

    def load():
        """Loads the current companion at the current size, keeping the bottom right corner in place."""
        right, bottom = v["pos"][0] + WIDTH * v["zoom"], v["pos"][1] + HEIGHT * v["zoom"]
        first = not v["zoom"]
        z = v["zoom"] = core.config["zoom"] or max(2, min(4, round(root.winfo_fpixels("1i") / 48)))
        core.config["zoom"] = z
        if v["sheet"] != core.companion.sheet:
            v["sheet"], v["image"] = core.companion.sheet, tk.PhotoImage(file=core.companion.sheet)
            system.sheet(v["image"])
        canvas.configure(width=WIDTH * z, height=HEIGHT * z)
        images.clear()
        for row in range(len(STATES)):
            for i in range(FRAMES):
                p = tk.PhotoImage()
                root.tk.call(p, "copy", v["image"], "-from", i * WIDTH, row * HEIGHT, (i + 1) * WIDTH, (row + 1) * HEIGHT, "-zoom", z)
                images[row, i] = p
        if not first:
            place(right - WIDTH * z, bottom - HEIGHT * z)
            count()
            system.no_background()
            draw()
            core.save(position=v["pos"])

    def count():
        """Draws the agent counter over the picture."""
        canvas.delete("badge")
        z = v["zoom"]
        for x, y, w, h, color in v["badge"]:
            canvas.create_rectangle(x * z, y * z, (x + w) * z, (y + h) * z, fill=color, width=0, tags="badge")

    def draw():
        row = STATES.index(v["state"])
        canvas.itemconfigure(picture, image=images[row, v["frame"]])
        root.update_idletasks()
        system.cut(row, v["frame"], v["zoom"], v["badge"])

    # --- mouse: drag to move, right-click for the menu
    def press(e):
        v["grab"] = (e.x_root - v["pos"][0], e.y_root - v["pos"][1])

    def drag(e):
        if v["grab"]:
            place(e.x_root - v["grab"][0], e.y_root - v["grab"][1])

    def release(_e):
        v["grab"] = None
        core.save(position=v["pos"])

    def choose(choice):
        if not core.act(choice):
            root.destroy()

    def build(parent, items):
        m = tk.Menu(parent, tearoff=0)
        for it in items:
            if it == "-":
                m.add_separator()
            elif "items" in it:
                m.add_cascade(label=it["label"], menu=build(m, it["items"]))
            elif "check" in it:
                on = tk.BooleanVar(m, it["check"])
                m.add_checkbutton(label=it["label"], variable=on, command=lambda c=it["id"]: choose(c))
                m.keep = getattr(m, "keep", []) + [on]
            elif "id" in it:
                m.add_command(label=it["label"], command=lambda c=it["id"]: choose(c))
            else:
                m.add_command(label=it["label"], state="disabled")
        return m

    def popup(e):
        if v["menu"]:
            v["menu"].destroy()
        v["menu"] = build(root, core.menu())
        v["menu"].tk_popup(e.x_root, e.y_root)

    canvas.bind("<Button-1>", press)
    canvas.bind("<B1-Motion>", drag)
    canvas.bind("<ButtonRelease-1>", release)
    canvas.bind("<ButtonRelease-3>", popup)  # on press, releasing would pick whatever entry lands under the pointer

    def listen():
        if not core.poll():
            root.destroy()
            return
        if core.changed:
            core.changed = False
            load()
        if core.corner:
            core.corner = False
            corner()
            core.save(position=v["pos"])
        counted = core.badge != v["badge"]
        if counted:
            v["badge"] = core.badge
            count()
        if core.state != v["state"]:
            v["state"], v["frame"] = core.state, 0
            draw()
        elif counted:
            draw()
        root.after(60, listen)

    def animate():
        v["frame"] = (v["frame"] + 1) % FRAMES
        draw()
        root.after(core.companion.speed[v["state"]], animate)

    def front():
        if not (v["menu"] and v["menu"].winfo_ismapped()):
            system.front()
        root.after(2000, front)

    load()
    if core.config["position"]:
        place(*core.config["position"])
    else:
        corner()
    root.update()
    system.ready(core)
    system.no_background()
    draw()
    root.deiconify()
    front()
    core.open()
    listen()
    animate()
    root.bind("<Destroy>", lambda e: system.closing() if e.widget is root else None)
    root.mainloop()


def run_mac(core):
    """window_mac (compiled during the installation) displays; we tell it what to show, it tells us what the mouse does."""
    import select
    import subprocess

    core.config["zoom"] = core.config["zoom"] or 2
    pos = core.config["position"]
    env = dict(os.environ, ATTELAGE_SHEET=core.companion.sheet, ATTELAGE_ZOOM=str(core.config["zoom"]),
               ATTELAGE_POSITION="%d %d" % tuple(pos) if pos else "")
    p = subprocess.Popen([paths.MAC_WINDOW], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
    shown, counted, refresh, rest, ready = None, [], 0, b"", False

    def say(*words):
        p.stdin.write((" ".join(map(str, words)) + "\n").encode("utf-8"))

    try:
        while True:
            readable = select.select([core.socket, p.stdout], [], [], 0.25)[0]
            if p.stdout in readable:
                raw = os.read(p.stdout.fileno(), 4096)
                if not raw:
                    break
                *lines, rest = (rest + raw).split(b"\n")
                go = True
                for words in (line.decode().split(" ") for line in lines):
                    if words[0] == "ready":
                        ready = True
                        core.open()
                    elif words[0] == "place":
                        core.save(position=[int(words[1]), int(words[2])])
                    elif words[0] == "menu":
                        go, refresh = core.act(words[1]) and go, 0
                if not go:
                    break
            if not core.poll():
                break
            if not ready:
                continue
            if core.changed:
                core.changed, shown = False, None
                say("sheet", core.companion.sheet)
                say("zoom", core.config["zoom"])
            if core.corner:
                core.corner = False
                say("corner")
            touched = core.state != shown
            if touched:
                shown = core.state
                say("show", STATES.index(shown), core.companion.speed[shown])
            if core.badge != counted:
                counted, touched = core.badge, True
                say("badge", ";".join("%d,%d,%d,%d,%s" % (x, y, w, h, color[1:]) for x, y, w, h, color in counted))
            # The menu must be ready before the click: refreshed on every change, and every 5 s for the durations.
            now = time.monotonic()
            if touched or now >= refresh:
                refresh = now + 5
                say("menu", json.dumps(core.menu()))
    except BrokenPipeError:
        pass
    finally:
        try:
            p.stdin.close()  # the window closes when this pipe closes
        except OSError:
            pass
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
    if not ready:
        raise RuntimeError("window_mac stopped with code %s" % p.returncode)


def main():
    try:
        os.makedirs(paths.DATA, exist_ok=True)
        held = lock()
        if not held:
            return 0
        core = Core()
        try:
            (run_mac if os.path.isfile(paths.MAC_WINDOW) else run_tk)(core)
        finally:
            core.close()
    except Exception:
        with open(paths.LOG, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
