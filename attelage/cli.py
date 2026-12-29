"""attelage: the command line."""
import argparse
import difflib
import json
import os
import shutil
import socket
import subprocess
import sys
import time

from . import __version__, agents, autostart, companions, paths, versions
from .core import WORDS
from .i18n import _, duration, language, set_language
from .paths import MAC, WIN
from .state import STATES

SHORTCUT = os.path.join(paths.HOME, ".local", "bin", os.path.basename(paths.LAUNCHER))


class Stop(Exception):
    pass


def ask(question, yes):
    if yes:
        return True
    try:
        return input(question + _(" [y/N] ")).strip().lower() in ("y", "yes", "o", "oui")
    except EOFError:
        print()
        return False


# ---------------------------------------------------------------- talking to the companion
def tell(wait=False, folder=None, **m):
    """Sends an order to the companion. Returns its status if wait, or None when it is not running."""
    try:
        with open(os.path.join(folder or paths.DATA, "port"), encoding="ascii") as f:
            port, m["token"] = f.read().split()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(1.0)
            s.sendto(json.dumps(m).encode(), ("127.0.0.1", int(port)))
            return json.loads(s.recvfrom(65535)[0]) if wait else {}
    except (OSError, ValueError):
        return None


def running():
    return tell(True, e="ping")


def start(quiet=False):
    run = os.path.join(paths.APP, "run.py")
    if not os.path.isfile(run):
        raise Stop(_("Not installed yet. Run: python -m attelage install"))
    if running():
        print(_("The companion is already running."))
        return
    if os.path.exists(paths.LOG):
        os.remove(paths.LOG)
    cmd = [paths.python(), "-I", run, "_window"]
    opt = dict(cwd=paths.HOME, close_fds=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # detached from the terminal, to survive its closing
    if WIN:
        try:
            subprocess.Popen(cmd, creationflags=0x8 | 0x200 | 0x01000000, **opt)
        except OSError:
            subprocess.Popen(cmd, creationflags=0x8 | 0x200, **opt)
    else:
        subprocess.Popen(cmd, start_new_session=True, **opt)
    for _i in range(60):
        time.sleep(0.25)
        if running():
            if not quiet:
                print(_("The companion is here. Drag it anywhere; right-click for the menu."))
            return
        if os.path.exists(paths.LOG):
            break
    raise Stop(_("The window did not open. Details, if any: {path}", path=paths.LOG))


def stop(quiet=False):
    if not running():
        if not quiet:
            print(_("The companion is not running."))
        return
    tell(e="quit")
    for _i in range(60):
        time.sleep(0.1)
        if not os.path.exists(paths.PORT):
            time.sleep(0.3)
            if not quiet:
                print(_("Stopped. The hooks stay in place but do nothing."))
            return
    raise Stop(_("The companion does not respond."))


# ---------------------------------------------------------------- install
def check_system():
    """Makes sure the window can open, before touching anything."""
    if sys.version_info < (3, 8):
        raise Stop(_("Python 3.8 or newer is required."))
    if MAC:
        # /usr/bin/clang exists even without Apple's tools: xcode-select knows.
        if subprocess.run(["xcode-select", "-p"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            raise Stop(_("Apple's command line tools are missing. Run \"xcode-select --install\", then try again."))
        return
    try:
        import tkinter  # noqa: F401
    except ImportError:
        if WIN:
            raise Stop(_("This Python has no Tkinter. Use the one from python.org."))
        raise Stop(_("Tkinter is missing. Install it, then try again:") + "\n  Debian, Ubuntu: sudo apt install python3-tk\n"
                   "  Fedora: sudo dnf install python3-tkinter\n  Arch: sudo pacman -S tk")
    if not WIN and not os.environ.get("DISPLAY"):
        raise Stop(_("No X11 display (DISPLAY is empty). Run this from your desktop; on Wayland, XWayland is required."))


def compile_mac(target):
    r = subprocess.run(["xcrun", "clang", "-O2", "-fobjc-arc", "-framework", "Cocoa",
                        os.path.join(paths.PACKAGE, "window_mac.m"), "-o", target], capture_output=True, text=True)
    if r.returncode:
        raise Stop(_("The window could not be compiled:") + "\n" + r.stderr)


def show(path, before, after):
    def lines(b):
        return (b or b"").decode("utf-8-sig", "replace").splitlines()
    print("\n" + _("Planned changes in {path}", path=path) + "\n")
    print("\n".join(difflib.unified_diff(lines(before), lines(after), "current", "new", lineterm="", n=2)) + "\n")


def save(path, before, after):
    """Writes after (None = delete the file), once a copy is kept. Returns the copy's path."""
    try:
        with open(path, "rb") as f:
            now = f.read()
    except FileNotFoundError:
        now = None
    if now != before:
        raise Stop(_("I won't touch {path}: {why}.", path=path, why=_("it changed in the meantime, run the command again")))
    backup = None
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if before is not None:
        folder = os.path.join(os.path.dirname(path), "attelage-backups")  # not next to the file: some CLIs load whole folders
        os.makedirs(folder, exist_ok=True)
        backup = os.path.join(folder, "%s.%s" % (os.path.basename(path), time.strftime("%Y%m%d-%H%M%S")))
        shutil.copy2(path, backup)
    if after is None:
        os.remove(path)
        return backup
    tmp = path + ".attelage-tmp"
    with open(tmp, "wb") as f:
        f.write(after)
    if before is not None:
        shutil.copymode(path, tmp)
    os.replace(tmp, path)
    return backup


def pick_agents(names):
    if not names:
        return [a for a in agents.ALL if a.found()]
    chosen = []
    for n in names.split(","):
        n = n.strip().lower()
        if n not in agents.BY_NAME:
            raise Stop(_("Unknown CLI: {name}. Supported: {names}", name=n, names=", ".join(agents.BY_NAME)))
        chosen.append(agents.BY_NAME[n])
    return chosen


def copy_app():
    """Installs a private copy, so that the downloaded folder can be deleted afterwards."""
    if os.path.normcase(os.path.abspath(paths.PACKAGE)) != os.path.normcase(os.path.join(paths.APP, "attelage")):
        fresh = paths.APP + ".new"
        shutil.rmtree(fresh, ignore_errors=True)
        shutil.copytree(paths.PACKAGE, os.path.join(fresh, "attelage"), ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(fresh, "run.py"), "w", encoding="utf-8") as f:
            f.write("import os\nimport sys\n\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n"
                    "from attelage.cli import main  # noqa: E402\n\nsys.exit(main())\n")
        shutil.rmtree(paths.APP, ignore_errors=True)
        os.replace(fresh, paths.APP)
    shutil.copyfile(os.path.join(paths.APP, "attelage", "hook.py"), paths.HOOK)
    run = os.path.join(paths.APP, "run.py")
    if WIN:
        text = '@"%s" -I "%s" %%* & exit /b\r\n' % (os.path.join(os.path.dirname(paths.python()), "python.exe"), run)
    else:
        import shlex
        text = '#!/bin/sh\nexec %s -I %s "$@"\n' % (shlex.quote(paths.python()), shlex.quote(run))
    with open(paths.LAUNCHER, "w", encoding="oem" if WIN else "utf-8", newline="") as f:
        f.write(text)
    if not WIN:
        os.chmod(paths.LAUNCHER, 0o755)


def shortcut_is_ours():
    try:
        with open(SHORTCUT, encoding="oem" if WIN else "utf-8") as f:
            return os.path.join(paths.APP, "run.py") in f.read()
    except (OSError, ValueError):
        return False


def make_shortcut():
    """Puts `attelage` in ~/.local/bin when that folder is in PATH. Never overwrites someone else's file."""
    known = [os.path.normcase(os.path.normpath(p)) for p in os.environ.get("PATH", "").split(os.pathsep) if p]
    if os.path.normcase(os.path.dirname(SHORTCUT)) in known and (not os.path.exists(SHORTCUT) or shortcut_is_ours()):
        os.makedirs(os.path.dirname(SHORTCUT), exist_ok=True)
        shutil.copy(paths.LAUNCHER, SHORTCUT)
        return "attelage"
    if shutil.which("attelage"):
        return "attelage"
    return '& "$env:LOCALAPPDATA\\Attelage\\attelage.cmd"' if WIN else "~/.local/share/attelage/attelage"


def retire_prototype():
    """The first version of this project was called "ane-cocher": its hooks were replaced above, this removes the rest."""
    old = os.path.join(os.environ.get("LOCALAPPDATA") or paths.HOME, "AneCocher") if WIN else os.path.join(paths.HOME, ".local", "share", "ane-cocher")
    if not os.path.isfile(os.path.join(old, "compagnon.py")):
        return
    try:
        with open(os.path.join(old, "port"), encoding="ascii") as f:
            port, token = f.read().split()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.sendto(json.dumps({"j": token, "e": "quitter"}).encode(), ("127.0.0.1", int(port)))
        time.sleep(2)
    except (OSError, ValueError):
        pass
    link = os.path.join(paths.HOME, ".local", "bin", "ane.cmd" if WIN else "ane")
    try:
        with open(link, encoding="oem" if WIN else "utf-8") as f:
            if os.path.join(old, "ane.py") in f.read():
                f.close()
                os.remove(link)
    except (OSError, ValueError):
        pass
    shutil.rmtree(old, ignore_errors=True)


def install(o):
    check_system()
    if o.companion and o.companion not in companions.available():
        raise Stop(_("Unknown companion: {name}. Available: {names}", name=o.companion, names=", ".join(companions.available())))
    chosen = pick_agents(o.agents)
    if not chosen:
        raise Stop(_("No supported CLI was found. Supported: {names}.", names=", ".join(a.label for a in agents.ALL)))
    missing = [a.label for a in agents.ALL if a not in chosen and not a.found()]
    if missing and not o.agents:
        print(_("Not found, skipped: {names}", names=", ".join(missing)))
    fresh = not os.path.isdir(paths.DATA)
    if not o.dry_run:
        os.makedirs(paths.DATA, exist_ok=True)
        if MAC:
            compile_mac(paths.MAC_WINDOW + ".new")
    agreed, refused, connected = [], False, []
    versions.together(lambda a: a.version(), chosen)  # remembered: each CLI is started once
    for a in chosen:
        try:
            try:
                before, after, data = a.plan(True)
            except agents.TooOld as e:
                # Updating a CLI is the user's decision: --yes only covers our own changes.
                if o.dry_run or o.yes or not offer_update(a, str(e)):
                    raise
                before, after, data = a.plan(True)
            if versions.untested(a.name, a.version()):
                print(_("{name} {v} is newer than what Attelage was checked with. It should work; if not: attelage update",
                        name=a.label, v=versions.text(a.version())))
            for w in a.warnings(data):
                print(w)
        except agents.Refused as e:
            print(e)
            continue
        if before == after:
            print(_("{name}: already connected.", name=a.label))
            connected.append(a)
            continue
        show(a.path(), before, after)
        if before is not None:
            print(_("Everything already in this file is kept."))
        if o.dry_run:
            continue
        if ask(_("{name}: save these changes?", name=a.label), o.yes):
            agreed.append((a, before, after))
        else:
            refused = True
            print(_("{name}: nothing was changed.", name=a.label))
    if o.dry_run:
        print(_("Preview only, nothing was changed."))
        return
    if not agreed and not connected:
        if fresh:
            shutil.rmtree(paths.DATA, ignore_errors=True)
        if not refused:
            raise Stop(_("Nothing was changed."))
        return
    stop(quiet=True)
    copy_app()
    if MAC:
        os.replace(paths.MAC_WINDOW + ".new", paths.MAC_WINDOW)
    manifest = paths.read_json(paths.MANIFEST, {})
    for a, before, after in agreed:
        backup = save(a.path(), before, after)
        # A reinstallation keeps the memory of the user's original file, not of our own previous version.
        origin = manifest.get(a.name, {}).get("backup", backup) if a.name in manifest else backup
        manifest[a.name] = {"path": a.path(), "backup": origin, "written": after.decode("utf-8")}
        paths.write_atomic(paths.MANIFEST, json.dumps(manifest).encode("utf-8"))
        print(_("{name}: connected ({path})", name=a.label, path=a.path()))
        if backup:
            print("  " + _("Backup of the previous file: {path}", path=backup))
        if a.note:
            print("  " + _(a.note))
    retire_prototype()
    if o.companion:
        paths.save_config(dict(paths.load_config(), companion=o.companion))
    name = make_shortcut()
    if agreed:
        print(_("Restart the sessions that were already open in these CLIs."))
    if not o.no_start:
        start()
    print("\n" + _("Commands:"))
    for c in ("start", "stop", "companion", "demo", "status", "versions", "update", "uninstall"):
        print("  %s %s" % (name, c))


# ---------------------------------------------------------------- versions
def busy(a):
    return any(r["agent"].startswith(a.label) for r in (running() or {}).get("sessions", []))


def update_cli(a):
    """Runs the CLI's own update command. Returns True if its version changed."""
    exe = versions.program(a)
    cmd = versions.update_command(a.name, exe) if exe else None
    if not cmd:
        print(_("{name}: update it the way you installed it.", name=a.label))
        return False
    if busy(a):
        print(_("{name}: in use right now. Close its sessions, then run: attelage update", name=a.label))
        return False
    print("> " + " ".join([os.path.basename(cmd[0])] + cmd[1:]), flush=True)
    before = a.version()
    try:
        code = subprocess.run(cmd, cwd=paths.HOME, timeout=900).returncode
    except (OSError, subprocess.SubprocessError) as e:
        code = e
    a.forget_version()
    if code:
        print(_("{name}: the update failed ({why}).", name=a.label, why=code))
    elif a.version() != before:
        print("%s: %s -> %s" % (a.label, versions.text(before), versions.text(a.version())))
    return a.version() != before


def offer_update(a, why):
    print(why)
    return bool(ask(_("{name}: update it now?", name=a.label), False) and update_cli(a))


def show_versions(o):
    found = [a for a in agents.ALL if a.found()]
    versions.together(lambda a: a.version(), found)
    newest = {} if o.offline else versions.together(lambda a: versions.latest(a.name, a.version()), found)
    own = None if o.offline else versions.latest_attelage()
    here = versions.parse(__version__)
    rows = [("Attelage", __version__, versions.text(own) if own else "-", _("update available") if own and own > here else "ok")]
    for a in found:
        v, last = a.version(), newest.get(a)
        kind = a.trouble() if a.connected() else None
        note = (_("version unknown") if not v else _("not connected") if not a.connected() else _("too old, needs {need}", need=versions.text(a.need)) if kind == "old"
                else _("connection to refresh") if kind == "reconnect" else _("newer than checked") if kind == "new"
                else _("update available") if last and v < last else "ok")
        rows.append((a.label, versions.text(v), versions.text(last) if last else "-", note))
    print("  %-24s %-12s %-12s" % ("", _("installed"), _("latest")))
    for r in rows:
        print("  %-24s %-12s %-12s %s" % r)
    if any(r[3] not in ("ok", _("not connected"), _("version unknown")) for r in rows):
        print("\n" + _("To fix or update: attelage update"))


def download(target):
    """Unpacks the current version of Attelage from GitHub. Returns its folder."""
    import io
    import zipfile
    data = versions.fetch("https://codeload.github.com/%s/zip/refs/heads/main" % versions.REPOSITORY, 60)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(target)
    return os.path.join(target, os.listdir(target)[0])


def update(o):
    """Attelage first, since a new CLI often needs a new Attelage; then the CLIs; then our connections."""
    if not o.agents and not o.connect_only:
        own = versions.latest_attelage()
        if own is None:
            print(_("Attelage: could not reach GitHub, this step is skipped."))
        elif own > versions.parse(__version__) and ask("Attelage %s -> %s: %s" % (__version__, versions.text(own), _("install it?")), o.yes):
            import tempfile
            with tempfile.TemporaryDirectory() as d:
                try:
                    folder = download(d)
                except (OSError, ValueError) as e:
                    raise Stop(_("The download failed: {why}", why=e))
                sys.stdout.flush()
                return subprocess.run([sys.executable, "-I", os.path.join(folder, "run.py"), "update", "--connect-only"]
                                      + (["--yes"] if o.yes else []), cwd=paths.HOME).returncode
    chosen = [a for a in pick_agents(o.agents) if a.found() and (o.agents or a.connected())]
    if not chosen:
        raise Stop(_("No connected CLI. Run: attelage install"))
    versions.together(lambda a: a.version(), chosen)
    newest = versions.together(lambda a: versions.latest(a.name, a.version()), chosen)
    for a in chosen:
        v, last = a.version(), newest.get(a)
        old = bool(v and a.need and v < a.need)
        if not v or not (old or (last and v < last)):
            continue
        question = "%s %s%s: %s" % (a.label, versions.text(v), " -> " + versions.text(last) if last else "", _("update it now?"))
        if ask(question, o.yes):
            update_cli(a)
    print("\n" + _("Checking the connections..."))
    install(argparse.Namespace(agents=",".join(a.name for a in chosen), companion=None, yes=o.yes, dry_run=False, no_start=False))


def uninstall(o):
    manifest = paths.read_json(paths.MANIFEST, {})
    planned = []
    for a in agents.ALL:
        try:
            before, after, data = a.plan(False)
        except agents.Refused as e:
            print(e)
            continue
        if before == after:
            continue
        known = manifest.get(a.name, {})
        # Untouched since the installation: give back the original file, byte for byte.
        if before is not None and known.get("written", "").encode("utf-8") == before:
            if known.get("backup") is None:
                after = None if after is None or not a.remove(data) else after
            else:
                try:
                    with open(known["backup"], "rb") as f:
                        original = f.read()
                    d = json.loads(original.decode("utf-8-sig") or "{}")
                    if a.remove(d) == d:
                        after = original
                except (OSError, ValueError):
                    pass
        show(a.path(), before, after)
        planned.append((a.path(), before, after))
    if not planned and not os.path.isdir(paths.DATA):
        print(_("Nothing to uninstall."))
        return
    if not ask(_("Remove these lines and uninstall?") if planned else _("Delete {path}?", path=paths.DATA), o.yes):
        print(_("Nothing was changed."))
        return
    for p in planned:
        backup = save(*p)
        if p[2] is not None:
            print(_("Backup of the previous file: {path}", path=backup))
        else:
            os.remove(backup)  # the file was entirely ours
            try:
                os.rmdir(os.path.dirname(backup))
            except OSError:
                pass
    stop(quiet=True)
    autostart.enable(False)
    if shortcut_is_ours():
        os.remove(SHORTCUT)
    os.chdir(paths.HOME)
    for _i in range(10):
        shutil.rmtree(paths.DATA, ignore_errors=True)
        if not os.path.exists(paths.DATA):
            break
        time.sleep(0.3)
    print(_("Uninstalled. Your own hooks and settings are intact."))
    if os.path.exists(paths.DATA):
        print(_("Some files are left to delete by hand in {path}", path=paths.DATA))


# ---------------------------------------------------------------- everyday commands
def companion(o):
    if o.name == "add":
        if not o.folder:
            raise Stop(_("Not a valid companion: {why}", why="attelage companion add <folder>"))
        try:
            c = companions.Companion(os.path.abspath(o.folder))
        except ValueError as e:
            raise Stop(_("Not a valid companion: {why}", why=e))
        target = os.path.join(paths.USER_COMPANIONS, c.name)
        os.makedirs(target, exist_ok=True)
        for f in ("companion.json", "sheet.png"):
            shutil.copyfile(os.path.join(os.path.abspath(o.folder), f), os.path.join(target, f))
        o.name = c.name
    found, config = companions.available(), paths.load_config()
    if not o.name:
        for n, c in found.items():
            print("%s %-10s %s" % ("*" if n == config["companion"] else " ", n, c.label(language())))
        return
    if o.name not in found:
        raise Stop(_("Unknown companion: {name}. Available: {names}", name=o.name, names=", ".join(found)))
    paths.save_config(dict(config, companion=o.name))
    tell(e="reload")
    print(_("Companion: {name}", name=found[o.name].label(language())))


def demo(o):
    if not running():
        raise Stop(_("The companion is not running."))
    for state, word in [(s, WORDS[s]) for s in STATES]:
        print(_(word))
        tell(e="demo", state=state)
        time.sleep(4)


def status(o):
    s = running()
    if o.json:
        print(json.dumps(dict(s or {}, running=bool(s))))
        return
    print("Attelage %s: %s" % (__version__, _("running") if s else _("stopped")))
    for r in (s or {}).get("sessions", []):
        print("  %s%s: %s, %s" % (r["agent"], " · " + r["project"] if r["project"] else "", _(WORDS[r["state"]]).lower(), duration(r["seconds"])))
    for p in (s or {}).get("problems", []):
        print("  ! " + p)
    list_agents(o)


def list_agents(o):
    for a in agents.ALL:
        print("  %-24s %s" % (a.label, _("connected") if a.connected() else _("not connected") if a.found() else _("not found")))


def stats(o):
    rows = []
    try:
        with open(paths.HISTORY, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    rows.append((r["t"], r["agent"], r["project"], r["seconds"]))
                except (ValueError, KeyError, TypeError):
                    pass
    except OSError:
        pass
    if not rows:
        print(_("No finished task yet."))
        return
    day = time.strftime("%Y%m%d")
    for title, keep in ((_("Today"), [r for r in rows if time.strftime("%Y%m%d", time.localtime(r[0])) == day]),
                        (_("Last 7 days"), [r for r in rows if r[0] > time.time() - 7 * 86400])):
        print("%s: %s" % (title, _("{n} tasks, {time} of agent work", n=len(keep), time=duration(sum(r[3] for r in keep)))))
    for index in (1, 2):
        total = {}
        for r in keep:
            n, s = total.get(r[index], (0, 0))
            total[r[index]] = n + 1, s + r[3]
        print()
        for name, (n, s) in sorted(total.items(), key=lambda x: -x[1][1])[:8]:
            label = agents.BY_NAME[name].label if index == 1 and name in agents.BY_NAME else name or "?"
            print("  %-28s %4d  %s" % (label, n, duration(s)))


def configure(o):
    config = paths.load_config()
    names = [n for n in paths.DEFAULTS if n not in ("companion", "position")]
    if not o.name:
        for n in names:
            print("%-14s %s" % (n, json.dumps(config[n])))
        print("%-14s %s" % ("autostart", json.dumps(autostart.enabled())))
        return
    words = {"on": True, "true": True, "yes": True, "off": False, "false": False, "no": False}
    value = words.get((o.value or "").lower(), int(o.value) if (o.value or "").isdigit() else o.value)
    if o.name == "autostart":
        if not isinstance(value, bool):
            raise Stop(_("Invalid value for {name}: {value}", name=o.name, value=o.value))
        autostart.enable(value)
        print(_("Start at login: {v}", v=_("on") if value else _("off")))
        return
    if o.name not in names:
        raise Stop(_("Unknown setting: {name}. Available: {names}", name=o.name, names=", ".join(names + ["autostart"])))
    if not paths.valid(o.name, value):
        raise Stop(_("Invalid value for {name}: {value}", name=o.name, value=o.value))
    paths.save_config(dict(config, **{o.name: value}))
    tell(e="reload")
    print("%s = %s" % (o.name, json.dumps(value)))


def doctor(o):
    problems = []

    def check(label, ok, hint=""):
        print("[%s] %s%s" % ("ok" if ok else "!!", label, "" if ok or not hint else " - " + hint))
        if not ok:
            problems.append(label)
    check("Python %s, %s" % (sys.version.split()[0], sys.platform), sys.version_info >= (3, 8))
    try:
        check_system()
        check("window", True)
    except Stop as e:
        check("window", False, str(e))
    installed = os.path.isfile(paths.HOOK)
    versions.together(lambda a: a.version(), [a for a in agents.ALL if a.found()])
    check("installed in %s" % paths.DATA, installed)
    for a in agents.ALL:
        if a.found():
            on = a.connected()  # leaving a CLI out is a choice, not a problem
            v = " " + versions.text(a.version()) if a.version() else ""
            kind = a.trouble() if on else None
            if kind in ("old", "reconnect"):
                check(a.label + v, False, _("too old, needs {need}", need=versions.text(a.need)) + ": attelage update" if kind == "old" else "attelage update")
            else:
                print("[%s] %s%s: %s" % ("ok" if on else "--", a.label, v, a.path() if on else "attelage install --agents " + a.name))
    s = running()
    check("companion running", bool(s), "attelage start")
    if s and installed:
        # A real round trip through the hook, with a session of our own that ends right away.
        # Launched from Cortex Code or T3 Code, it must not be taken for one of their own events.
        env = {k: v for k, v in os.environ.items() if k not in ("CORTEX_SESSION_ID", "T3CODE_THREAD_ID")}

        def fire(event):
            subprocess.run([paths.python(), "-I", "-S", paths.HOOK, "claude"], timeout=20, env=env,
                           input=json.dumps({"hook_event_name": event, "session_id": "doctor", "cwd": "/doctor"}).encode())
            time.sleep(0.3)
        began = time.time()
        fire("UserPromptSubmit")
        took = time.time() - began - 0.3
        seen = any(r["project"] == "doctor" for r in (running() or {}).get("sessions", []))
        fire("SessionEnd")
        check("hook to companion (%d ms)" % (took * 1000), seen)
    print(_("All good.") if not problems else _("{n} problem(s) found.", n=len(problems)))
    return 1 if problems else 0


def parser():
    p = argparse.ArgumentParser(prog="attelage", description="Animated desktop companions for AI coding CLIs.")
    p.add_argument("--version", action="version", version="attelage " + __version__)
    sub = p.add_subparsers(dest="command", metavar="command")

    def add(name, run, text):
        s = sub.add_parser(name, help=text, description=text)
        s.set_defaults(run=run)
        return s
    s = add("install", install, "connect the CLIs found on this computer, then start the companion")
    s.add_argument("--agents", metavar="A,B", help="only these CLIs: " + ", ".join(agents.BY_NAME))
    s.add_argument("--companion", metavar="NAME", help="companion to start with")
    s.add_argument("--yes", action="store_true", help="do not ask before saving each file")
    s.add_argument("--dry-run", action="store_true", help="show the changes and stop there")
    s.add_argument("--no-start", action="store_true", help="do not open the window")
    s = add("uninstall", uninstall, "remove the hooks, the companion and its files")
    s.add_argument("--yes", action="store_true", help="do not ask")
    s = add("versions", show_versions, "installed and latest version of each CLI, and whether Attelage works with it")
    s.add_argument("--offline", action="store_true", help="do not look up the latest versions")
    s = add("update", update, "update Attelage, the connected CLIs that need it, and their connections")
    s.add_argument("--agents", metavar="A,B", help="only these CLIs")
    s.add_argument("--yes", action="store_true", help="do not ask, neither for the CLIs nor for the files")
    s.add_argument("--connect-only", action="store_true", help=argparse.SUPPRESS)
    add("start", lambda o: start(), "open the companion")
    add("stop", lambda o: stop(), "close the companion; the hooks stay in place but do nothing")
    s = add("companion", companion, "list the companions, or change it")
    s.add_argument("name", nargs="?", help='a companion, or "add"')
    s.add_argument("folder", nargs="?", help='with "add": folder of the new companion')
    add("demo", demo, "show every state, one after the other")
    s = add("status", status, "what is running, and which CLIs are connected")
    s.add_argument("--json", action="store_true")
    add("stats", stats, "how long your agents worked (kept on this computer only)")
    s = add("config", configure, "show or change a setting")
    s.add_argument("name", nargs="?")
    s.add_argument("value", nargs="?")
    add("doctor", doctor, "check that everything works")
    return p


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["_window"]:
        from .window import main as window
        return window()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    set_language(paths.load_config()["language"])
    p = parser()
    o = p.parse_args(argv)
    if not o.command:
        p.print_help()
        return 0
    try:
        return o.run(o) or 0
    except (Stop, agents.Refused) as e:
        print(e)
        return 1
    except KeyboardInterrupt:
        print()
        return 1
