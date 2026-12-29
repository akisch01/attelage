"""One adapter per CLI: where its hooks live, and how to add or remove ours without touching anything else."""
import copy
import json
import os
import re
import shutil

from . import paths, versions
from .i18n import _
from .paths import HOME

OURS = re.compile(r"(attelage|anecocher|ane-cocher)[\\/]+hook\.py", re.I)  # the last two: the prototype's folders


class Refused(Exception):
    pass


class TooOld(Refused):
    """This version of the CLI cannot run our hooks."""


# ---------------------------------------------------------------- JSON files that belong to the user
def no_duplicates(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("a key appears twice")
    return d


def read(path):
    """Returns (bytes or None, data). Refuses any file we could not write back faithfully."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError:
        return None, {}
    try:
        d = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=no_duplicates) if raw.strip() else {}
        if not isinstance(d, dict):
            raise ValueError("it is not a JSON object")
    except ValueError as e:
        raise Refused(_("I won't touch {path}: {why}.", path=path, why=e))
    return raw, d


def write_like(raw, d):
    """Serializes d with the indentation, line endings and BOM of the original."""
    old = (raw or b"").decode("utf-8-sig")
    m = re.search(r'\n([ \t]+)"', old)
    text = json.dumps(d, ensure_ascii=False, indent=m.group(1) if m else 2)
    if not old or old.endswith("\n"):
        text += "\n"
    if "\r\n" in old:
        text = text.replace("\n", "\r\n")
    return (b"\xef\xbb\xbf" if (raw or b"").startswith(b"\xef\xbb\xbf") else b"") + text.encode("utf-8")


def ours(h):
    if not isinstance(h, dict):
        return False
    args = h.get("args") if isinstance(h.get("args"), list) else []
    return any(isinstance(x, str) and OURS.search(x) for x in [h.get("command"), *args])


def strip(d):
    """Removes our entries from a Claude-style "hooks" section, and only what became empty because of that."""
    d = copy.deepcopy(d)
    hooks = d.get("hooks")
    if not isinstance(hooks, dict):
        return d
    touched = False
    for event in list(hooks):
        if not isinstance(hooks[event], list):
            continue
        groups, changed = [], False
        for g in hooks[event]:
            if isinstance(g, dict) and isinstance(g.get("hooks"), list) and any(map(ours, g["hooks"])):
                changed = True
                g["hooks"] = [h for h in g["hooks"] if not ours(h)]
                if not g["hooks"]:
                    continue
            groups.append(g)
        if changed:
            touched = True
            hooks[event] = groups
            if not groups:
                del hooks[event]
    if touched and not hooks:
        del d["hooks"]
    return d


def plain(p):
    """A path every shell accepts without quotes: cmd, PowerShell and Git Bash do not agree on quoting."""
    if not paths.WIN:
        import shlex
        return shlex.quote(p)
    if " " in p:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        if ctypes.windll.kernel32.GetShortPathNameW(p, buf, 1024):
            p = buf.value
    p = p.replace("\\", "/")
    if not re.fullmatch(r"[\w:/.~-]+", p):
        raise Refused(_("I won't touch {path}: {why}.", path=p, why="unsupported characters"))
    return p


def command(agent, *more):
    return " ".join([plain(paths.python()), "-I -S", plain(paths.DATA) + "/hook.py", agent, *more])


# ---------------------------------------------------------------- adapters
class Agent:
    """Claude-style file: {"hooks": {Event: [{"matcher": ..., "hooks": [handler]}]}}."""
    name = label = ""
    programs = ()
    folders = ()
    events = ()
    note = None
    need = None  # oldest version that can run our hooks, when its makers tell
    _version = False

    def path(self):
        raise NotImplementedError

    def found(self):
        return any(map(shutil.which, self.programs)) or any(map(os.path.isdir, self.folders))

    def version(self):
        """The installed version, or None if unknown. Asked once: it starts the CLI."""
        if self._version is False:
            exe = versions.program(self)
            self._version = versions.of(exe) if exe else None
        return self._version

    def forget_version(self):
        self._version = False

    def check_version(self):
        v = self.version()
        if v and self.need and v < self.need:
            raise TooOld(_("{name} {v} is too old (needs {need}). Run: attelage update", name=self.label,
                           v=versions.text(v), need=versions.text(self.need)))

    def trouble(self):
        """What a change of version broke: "old", "reconnect", "new", or None."""
        try:
            before, after, _d = self.plan(True)
        except TooOld:
            return "old"
        except (Refused, OSError):
            return None
        if before != after:
            return "reconnect"
        return "new" if versions.untested(self.name, self.version()) else None

    def handler(self, event):
        raise NotImplementedError

    def matcher(self, matcher):
        return {"matcher": matcher} if matcher else {}

    def wanted(self):
        return self.events

    def add(self, d):
        d = strip(d)
        hooks = d.setdefault("hooks", {})
        if not isinstance(hooks, dict) or not all(isinstance(g, list) for g in hooks.values()):
            raise Refused(_("I won't touch {path}: {why}.", path=self.path(), why='unexpected "hooks" section'))
        for event, matcher in self.wanted():
            hooks.setdefault(event, []).append(dict(self.matcher(matcher), hooks=[self.handler(event)]))
        return d

    def remove(self, d):
        return strip(d)

    def warnings(self, d):
        return [_("Hooks are turned off in {path} (disableAllHooks).", path=self.path())] if d.get("disableAllHooks") else []

    # what the installer uses: bytes in, bytes out (None = no file)
    def plan(self, install):
        if install:
            self.check_version()
        raw, d = read(self.path())
        new = self.add(d) if install else self.remove(d)
        if new == d:
            return raw, raw, d
        return raw, write_like(raw, new) if new or raw is not None else None, d

    def connected(self):
        try:
            raw, d = read(self.path())
            return self.remove(d) != d
        except (Refused, OSError):
            return False


class OwnFile(Agent):
    """A file that is entirely ours, in a folder the CLI scans."""

    def content(self):
        raise NotImplementedError

    def plan(self, install):
        if install:
            self.check_version()
        try:
            with open(self.path(), "rb") as f:
                raw = f.read()
        except FileNotFoundError:
            raw = None
        return raw, self.content() if install else None, {}

    def connected(self):
        return os.path.isfile(self.path())


class Claude(Agent):
    name, label, programs = "claude", "Claude Code", ("claude",)
    need, need_interrupt = (2, 1, 139), (2, 1, 335)  # "args" form; Interrupt event
    events = (
        ("UserPromptSubmit", None), ("PreToolUse", "AskUserQuestion|ExitPlanMode"), ("PermissionRequest", None),
        ("PostToolUse", None), ("PostToolUseFailure", None), ("PostToolBatch", None),
        ("Notification", "permission_prompt"), ("Elicitation", None), ("ElicitationResult", None), ("Stop", None),
        ("StopFailure", None), ("Interrupt", None), ("SessionEnd", None),
    )

    def __init__(self):
        self.root = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(HOME, ".claude")
        self.folders = (self.root,)

    def path(self):
        return os.path.realpath(os.path.join(self.root, "settings.json"))

    def version(self):
        """The oldest version in use, among the terminal, the VS Code extension and the desktop app. None if unknown."""
        if self._version is not False:
            return self._version
        v = super().version()
        found = [v] if v else []
        app = os.environ.get("APPDATA", "") if paths.WIN else os.path.join(HOME, *(("Library", "Application Support") if paths.MAC else (".config",)))
        for folder, pattern in ((os.path.join(HOME, ".vscode", "extensions"), r"anthropic\.claude-code-(\d+)\.(\d+)\.(\d+)"),
                                (os.path.join(app, "Claude", "claude-code"), r"(\d+)\.(\d+)\.(\d+)")):
            try:
                v = [tuple(map(int, m.groups())) for m in (re.match(pattern, n) for n in os.listdir(folder)) if m]
            except OSError:
                continue
            if v:
                found.append(max(v))
        self._version = min(found) if found else None
        return self._version

    def wanted(self):
        # An event unknown to an older version could make it reject the whole settings file.
        v = self.version()
        return [e for e in self.events if e[0] != "Interrupt" or (v and v >= self.need_interrupt)]

    def handler(self, event):
        # No shell at all, and in the background: Claude Code never waits for it.
        return {"type": "command", "command": paths.python(), "args": ["-I", "-S", paths.HOOK, "claude"], "async": True, "timeout": 5}

    def warnings(self, d):
        w = super().warnings(d)
        if len(self.wanted()) < len(self.events):
            w.append(_("Claude Code: the Interrupt event needs {need}, so after Esc the companion keeps working until your next message.",
                       need=".".join(map(str, self.need_interrupt))))
        return w


class Codex(Agent):
    name, label, programs = "codex", "Codex CLI", ("codex",)
    events = (("UserPromptSubmit", None), ("PermissionRequest", None), ("PostToolUse", None), ("Stop", None),
              ("Interrupt", None), ("SessionEnd", None))
    note = "Codex: at the next start, Codex asks to review the new hooks. Trust them (or use /hooks), otherwise they are skipped."

    def __init__(self):
        self.root = os.environ.get("CODEX_HOME") or os.path.join(HOME, ".codex")
        self.folders = (self.root,)

    def path(self):
        return os.path.realpath(os.path.join(self.root, "hooks.json"))

    def handler(self, event):
        h = {"type": "command", "command": command("codex")}
        if event in ("Interrupt", "SessionEnd"):
            return dict(h, timeout=2)
        return dict(h, **{"async": True, "timeout": 5})


class Gemini(Agent):
    name, label, programs = "gemini", "Gemini CLI", ("gemini",)
    events = (("BeforeAgent", "*"), ("AfterTool", "*"), ("Notification", "ToolPermission"), ("AfterAgent", "*"), ("SessionEnd", "*"))

    def path(self):
        return os.path.realpath(os.path.join(HOME, ".gemini", "settings.json"))

    def found(self):
        return bool(shutil.which("gemini")) or os.path.isfile(self.path())

    def handler(self, event):
        return {"name": "attelage", "type": "command", "command": command("gemini"), "timeout": 5000}  # milliseconds here


class Antigravity(Agent):
    """{"hook name": {Event: [...]}}. PreToolUse is left out on purpose: its answer would change the user's permissions."""
    name, label, programs = "antigravity", "Antigravity", ("agy", "antigravity")
    folders = (os.path.join(HOME, ".gemini", "antigravity-cli"), os.path.join(HOME, ".gemini", "antigravity"))

    def path(self):
        return os.path.realpath(os.path.join(HOME, ".gemini", "config", "hooks.json"))

    def add(self, d):
        def h(event):
            return {"type": "command", "command": command("antigravity", event), "timeout": 5}
        return dict(self.remove(d), attelage={
            "PreInvocation": [h("PreInvocation")],
            "PostToolUse": [{"matcher": "*", "hooks": [h("PostToolUse")]}],
            "Stop": [h("Stop")],
        })

    def remove(self, d):
        return {k: v for k, v in d.items() if k != "attelage"}


class Copilot(OwnFile):
    name, label, programs = "copilot", "GitHub Copilot CLI", ("copilot",)
    events = ("userPromptSubmitted", "notification", "postToolUse", "postToolUseFailure", "agentStop", "errorOccurred", "sessionEnd")

    def __init__(self):
        self.root = os.environ.get("COPILOT_HOME") or os.path.join(HOME, ".copilot")
        self.folders = (self.root,)

    def path(self):
        return os.path.join(self.root, "hooks", "attelage.json")

    def content(self):
        hooks = {}
        for e in self.events:
            h = {"type": "command", "exec": paths.python(), "args": ["-I", "-S", paths.HOOK, "copilot", e], "timeoutSec": 5}
            if e == "notification":
                h["matcher"] = "permission_prompt|elicitation_dialog"
            hooks[e] = [h]
        return (json.dumps({"version": 1, "hooks": hooks}, indent=2) + "\n").encode("utf-8")


class Cortex(Agent):
    name, label, programs = "cortex", "Snowflake Cortex Code", ("cortex",)
    folders = (os.path.join(HOME, ".snowflake", "cortex"),)
    events = (("UserPromptSubmit", "*"), ("PreToolUse", "^(ask_user_question|exit_plan_mode)$"), ("PermissionRequest", "*"),
              ("PostToolUse", "*"), ("Stop", "*"), ("SessionEnd", "*"))

    def path(self):
        return os.path.realpath(os.path.join(self.folders[0], "hooks.json"))

    def handler(self, event):
        return {"type": "command", "command": command("cortex"), "timeout": 5}


class OpenCode(OwnFile):
    name, label, programs = "opencode", "OpenCode", ("opencode",)
    need = (1, 18, 29)  # first version that accepts a plugin file made for both formats

    def __init__(self):
        self.root = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config"), "opencode")
        self.folders = (self.root,)

    def path(self):
        return os.path.join(self.root, "plugins", "attelage.js")

    def content(self):
        with open(os.path.join(paths.PACKAGE, "opencode_plugin.js"), encoding="utf-8") as f:
            return f.read().replace('"__PORT_FILE__"', json.dumps(paths.PORT)).encode("utf-8")


ALL = [Claude(), Codex(), Gemini(), Antigravity(), Copilot(), Cortex(), OpenCode()]
BY_NAME = {a.name: a for a in ALL}
