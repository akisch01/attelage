"""Native notifications and sounds, without any dependency. Never raises."""
import shutil
import subprocess

from .paths import MAC, WIN

_children = []


def _run(cmd):
    _children[:] = [p for p in _children if p.poll() is None]
    try:
        _children.append(subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    except OSError:
        pass


class WindowsBalloon:
    """Shell_NotifyIcon: shown by Windows 10 and 11 as a regular notification, without starting PowerShell."""

    def __init__(self, hwnd):
        import ctypes
        from ctypes import wintypes as w

        class Data(ctypes.Structure):
            _fields_ = [("cbSize", w.DWORD), ("hWnd", w.HWND), ("uID", w.UINT), ("uFlags", w.UINT), ("uCallbackMessage", w.UINT),
                        ("hIcon", w.HICON), ("szTip", w.WCHAR * 128), ("dwState", w.DWORD), ("dwStateMask", w.DWORD),
                        ("szInfo", w.WCHAR * 256), ("uVersion", w.UINT), ("szInfoTitle", w.WCHAR * 64), ("dwInfoFlags", w.DWORD),
                        ("guidItem", ctypes.c_byte * 16), ("hBalloonIcon", w.HICON)]
        user = ctypes.WinDLL("user32")
        user.LoadIconW.restype, user.LoadIconW.argtypes = w.HICON, [w.HINSTANCE, ctypes.c_void_p]
        self.call = ctypes.WinDLL("shell32").Shell_NotifyIconW
        self.call.argtypes = [w.DWORD, ctypes.POINTER(Data)]
        self.byref, self.shown = ctypes.byref, False
        self.data = Data(cbSize=ctypes.sizeof(Data), hWnd=hwnd, uID=1, hIcon=user.LoadIconW(None, 32512), szTip="Attelage")

    def show(self, title, text):
        self.hide()
        d = self.data
        d.uFlags, d.dwInfoFlags = 0x2 | 0x4 | 0x10, 0x10  # icon, tip, info; the sound is ours to play
        d.szInfoTitle, d.szInfo = title[:63], text[:255]
        self.shown = bool(self.call(0, self.byref(d)))

    def hide(self):
        if self.shown:
            self.call(2, self.byref(self.data))
            self.shown = False


def notify(title, text):
    if MAC:
        _run(["osascript", "-e", "on run a", "-e", "display notification (item 2 of a) with title (item 1 of a)", "-e", "end run", title, text])
    elif not WIN and shutil.which("notify-send"):
        _run(["notify-send", "-a", "Attelage", "--", title, text])


def play(kind):
    bad = kind != "done"
    if WIN:
        import winsound
        winsound.MessageBeep(0x30 if bad else 0x40)
    elif MAC:
        _run(["afplay", "/System/Library/Sounds/%s.aiff" % ("Ping" if bad else "Glass")])
    elif shutil.which("canberra-gtk-play"):
        _run(["canberra-gtk-play", "-i", "dialog-warning" if bad else "complete"])
    elif shutil.which("paplay"):
        _run(["paplay", "/usr/share/sounds/freedesktop/stereo/%s.oga" % ("dialog-warning" if bad else "complete")])
