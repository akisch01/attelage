"""Optional start at login. Off unless the user asks for it."""
import os
import plistlib
import shlex

from . import paths

RUN = r"Software\Microsoft\Windows\CurrentVersion\Run"


def _command():
    return [paths.python(), "-I", os.path.join(paths.APP, "run.py"), "start"]


def _file():
    if paths.MAC:
        return os.path.join(paths.HOME, "Library", "LaunchAgents", "io.github.akisch01.attelage.plist")
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(paths.HOME, ".config"), "autostart", "attelage.desktop")


def enabled():
    if paths.WIN:
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN) as k:
                winreg.QueryValueEx(k, "Attelage")
            return True
        except OSError:
            return False
    return os.path.isfile(_file())


def enable(on):
    if paths.WIN:
        import subprocess
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN) as k:
            if on:
                winreg.SetValueEx(k, "Attelage", 0, winreg.REG_SZ, subprocess.list2cmdline(_command()))
            elif enabled():
                winreg.DeleteValue(k, "Attelage")
    elif not on:
        if enabled():
            os.remove(_file())
    elif paths.MAC:
        # AbandonProcessGroup: the companion must outlive the command that starts it.
        paths.write_atomic(_file(), plistlib.dumps({"Label": "io.github.akisch01.attelage", "ProgramArguments": _command(),
                                                    "RunAtLoad": True, "AbandonProcessGroup": True}))
    else:
        text = "[Desktop Entry]\nType=Application\nName=Attelage\nExec=%s\nX-GNOME-Autostart-enabled=true\n"
        paths.write_atomic(_file(), (text % " ".join(map(shlex.quote, _command()))).encode())
