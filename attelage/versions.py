"""Which version of each CLI is installed, whether Attelage knows it, and how to update it.

Reading the installed versions never leaves the computer. Only latest(), used by `attelage versions` and
`attelage update`, asks the npm registry and GitHub.
"""
import json
import os
import re
import shutil
import subprocess
import threading
import urllib.request

from . import paths

REPOSITORY = "akisch01/attelage"
# npm package that tells the latest version, the CLI's own update command, and the newest version Attelage was checked with.
# None: that CLI does not publish its latest version, or was never checked for real.
KNOWN = {
    "claude": ("@anthropic-ai/claude-code", ["update"], (2, 1, 358)),
    "codex": ("@openai/codex", ["update"], (0, 180, 0)),
    "gemini": ("@google/gemini-cli", None, (0, 74, 1)),  # no update command: through npm
    "antigravity": (None, ["update"], None),
    "copilot": ("@github/copilot", ["update"], (1, 0, 129)),
    "cortex": (None, ["update"], None),
    "opencode": ("opencode-ai", ["upgrade"], (2, 6, 7)),
}
NEXT_PACKAGE = {("opencode", 2): "@opencode/cli"}  # a CLI whose new major version is another package


def parse(text):
    m = re.search(r"(?<![\d.])(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(map(int, m.groups())) if m else None


def text(version):
    return ".".join(map(str, version)) if version else "?"


def program(agent):
    return next(filter(None, map(shutil.which, agent.programs)), None)


def run(cmd, timeout=30, **more):
    # On Windows, the companion has no console: without this flag each command would flash one.
    flags = {"creationflags": 0x08000000} if paths.WIN else {}
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, timeout=timeout, cwd=paths.HOME, **dict(flags, **more))


def of(exe):
    """The version a program announces, or None."""
    try:
        return parse(run([exe, "--version"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout.decode("utf-8", "replace"))
    except (OSError, subprocess.SubprocessError):
        return None


def signature(exe):
    """Changes when the program is updated, without running it."""
    try:
        real = os.path.realpath(exe)
        s = os.stat(real)
        return [real, s.st_mtime_ns, s.st_size]
    except (OSError, TypeError):
        return None


def untested(name, version):
    """A new major version may change its hooks, as OpenCode 2 did."""
    known = KNOWN[name][2]
    return bool(version and known and version[0] > known[0])


def fetch(url, timeout=8):
    request = urllib.request.Request(url, headers={"User-Agent": "attelage", "Accept": "*/*"})
    with urllib.request.urlopen(request, timeout=timeout) as r:
        return r.read()


def latest(name, version=None):
    """The latest published version, within the same major one when a CLI ships them apart. None if unknown or offline."""
    package = NEXT_PACKAGE.get((name, version[0] if version else None), KNOWN[name][0])
    if not package:
        return None
    try:
        return parse(str(json.loads(fetch("https://registry.npmjs.org/%s/latest" % package.replace("/", "%2F")))["version"]))
    except (OSError, ValueError, KeyError, TypeError):
        return None


def latest_attelage():
    try:
        return parse(fetch("https://raw.githubusercontent.com/%s/main/attelage/__init__.py" % REPOSITORY).decode("utf-8", "replace"))
    except (OSError, ValueError):
        return None


def update_command(name, exe):
    """The command that updates this CLI, as its makers document it. None if we cannot tell."""
    if KNOWN[name][1]:
        return [exe] + KNOWN[name][1]
    npm = shutil.which("npm")
    folder = os.path.dirname(exe)
    from_npm = "node_modules" in os.path.realpath(exe) or os.path.isdir(os.path.join(folder, "node_modules", *KNOWN[name][0].split("/")))
    return [npm, "install", "-g", KNOWN[name][0] + "@latest"] if npm and from_npm else None


def together(function, items):
    """{item: function(item)}, all at once: starting seven CLIs one after the other is slow."""
    out = {}

    def one(x):
        out[x] = function(x)
    threads = [threading.Thread(target=one, args=(x,), daemon=True) for x in items]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return out


class Watcher(threading.Thread):
    """While the companion is open, notices within a minute that a connected CLI changed version, and says so if it matters.

    It only reads: files that belong to the user are changed by `attelage update`, with their agreement.
    """
    EVERY = 60

    def __init__(self, agents, tell, file=None):
        super().__init__(daemon=True)
        self.agents, self.tell, self.file = agents, tell, file or os.path.join(paths.DATA, "versions.json")
        self.known = paths.read_json(self.file, {})
        self.problems = {}  # agent name -> (kind, version)
        self.wake = threading.Event()

    def look(self):
        changed = False
        for a in self.agents:
            exe = program(a)
            if not exe or not a.connected():
                self.problems.pop(a.name, None)
                continue
            now, old = signature(exe), self.known.get(a.name)
            old = old if isinstance(old, dict) else {}
            moved = now != old.get("signature")
            if not moved and "checked" in vars(a):
                # Same program: only our own connection may have been repaired since.
                if a.name in self.problems and not a.trouble():
                    del self.problems[a.name]
                continue
            a.forget_version()
            version, kind = a.version(), a.trouble()
            a.checked = True
            if kind:
                self.problems[a.name] = (kind, version)
            else:
                self.problems.pop(a.name, None)
            if moved or old.get("problem") != kind:
                self.known[a.name] = {"signature": now, "version": text(version), "problem": kind}
                changed = True
                if kind:
                    self.tell(a, kind, version)  # once per version, not at each start
        if changed:
            try:
                paths.write_atomic(self.file, json.dumps(self.known).encode())
            except OSError:
                pass

    def run(self):
        while True:
            try:
                self.look()
            except Exception:  # never worth closing the companion
                pass
            self.wake.wait(self.EVERY)
            self.wake.clear()
