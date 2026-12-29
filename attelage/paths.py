"""Where things live, and the user's settings."""
import json
import os
import sys

WIN, MAC = sys.platform == "win32", sys.platform == "darwin"
HOME = os.path.expanduser("~")
DATA = os.path.join(os.environ.get("LOCALAPPDATA") or HOME, "Attelage") if WIN else os.path.join(HOME, ".local", "share", "attelage")
PACKAGE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(DATA, "app")
HOOK = os.path.join(DATA, "hook.py")
PORT = os.path.join(DATA, "port")
LOG = os.path.join(DATA, "log.txt")
HISTORY = os.path.join(DATA, "history.jsonl")
CONFIG = os.path.join(DATA, "config.json")
MANIFEST = os.path.join(DATA, "install.json")
LAUNCHER = os.path.join(DATA, "attelage.cmd" if WIN else "attelage")
MAC_WINDOW = os.path.join(DATA, "window_mac")
USER_COMPANIONS = os.path.join(DATA, "companions")

DEFAULTS = {
    "companion": "donkey", "zoom": 0, "position": None, "language": "auto",
    "notifications": True, "notify_after": 30, "sound": False, "history": True, "counter": True,
}


def python():
    """The interpreter hooks and the window run with: outside any virtual environment, without a console on Windows."""
    exe = getattr(sys, "_base_executable", "") or sys.executable
    if WIN:
        quiet = os.path.join(os.path.dirname(exe), "pythonw.exe")
        return quiet if os.path.isfile(quiet) else exe
    return exe


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, type(default)) else default
    except (OSError, ValueError):
        return default


def write_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def valid(name, value):
    if name == "companion":
        return isinstance(value, str)
    if name == "zoom":
        return value in (0, 1, 2, 3, 4) and not isinstance(value, bool)
    if name == "position":
        return value is None or (isinstance(value, list) and len(value) == 2 and all(isinstance(n, int) for n in value))
    if name == "language":
        return value in ("auto", "en", "fr")
    if name == "notify_after":
        return isinstance(value, int) and not isinstance(value, bool) and value >= 0
    return isinstance(value, bool)


def load_config():
    d = read_json(CONFIG, {})
    return {k: d[k] if k in d and valid(k, d[k]) else v for k, v in DEFAULTS.items()}


def save_config(config):
    write_atomic(CONFIG, json.dumps(config, indent=2).encode())
