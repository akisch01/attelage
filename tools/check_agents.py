"""Plays several agents at once against the running companion, checks its counter, and takes a screenshot.

Used by the automatic tests on real Windows, macOS and Linux machines:  python tools/check_agents.py screenshot.png
"""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from attelage import badge, cli, paths  # noqa: E402


def hook(agent, event, session, project, env=None, **more):
    d = dict(more, hook_event_name=event, session_id=session, cwd="/work/" + project)
    subprocess.run([paths.python(), "-I", "-S", paths.HOOK, agent], input=json.dumps(d).encode(), check=True, timeout=30,
                   stdout=subprocess.DEVNULL, env=dict(os.environ, **(env or {})))


def screenshot(target):
    if paths.WIN:
        cmd = ["powershell", "-NoProfile", "-Command",
               "Add-Type -A System.Windows.Forms,System.Drawing; $s=[Windows.Forms.SystemInformation]::VirtualScreen;"
               "$b=New-Object Drawing.Bitmap $s.Width,$s.Height;"
               "[Drawing.Graphics]::FromImage($b).CopyFromScreen($s.Location,[Drawing.Point]::Empty,$s.Size); $b.Save('%s')" % os.path.abspath(target)]
    elif paths.MAC:
        cmd = ["screencapture", "-x", target]
    else:
        cmd = ["import", "-window", "root", target]
    try:
        subprocess.run(cmd, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        print("no screenshot:", e)


def tags(image):
    """How many pixels have the color of each tag. A little off is fine: macOS adapts colors to the screen."""
    import tkinter
    root = tkinter.Tk()
    root.withdraw()
    picture = tkinter.PhotoImage(master=root, file=image)
    seen = {}
    for x in range(picture.width()):
        for y in range(picture.height()):
            color = picture.get(x, y)
            seen[color] = seen.get(color, 0) + 1
    root.destroy()
    out = {}
    for state, code in badge.COLORS.items():
        want = [int(code[i:i + 2], 16) for i in (1, 3, 5)]
        out[state] = sum(n for c, n in seen.items() if max(abs(a - b) for a, b in zip(c, want)) < 24)
    return out


def expect(count, state):
    s = cli.running()
    print(json.dumps(s))
    assert s and s["count"] == count and s["state"] == state, "expected %d agents, %s" % (count, state)


hook("claude", "UserPromptSubmit", "a", "site")
time.sleep(0.5)
expect(1, "working")
time.sleep(0.5)
screenshot("before.png")
hook("claude", "UserPromptSubmit", "b", "site")
hook("codex", "UserPromptSubmit", "c", "api")
for agent in ("claude", "cortex"):  # Cortex Code runs both hooks: it must count once
    hook(agent, "UserPromptSubmit", "d", "data", {"CORTEX_SESSION_ID": "d"})
time.sleep(0.5)
expect(4, "working")
hook("codex", "PermissionRequest", "c", "api", tool_name="Bash")
time.sleep(1)
expect(4, "waiting")
screenshot(sys.argv[1])
if os.path.exists(sys.argv[1]):
    before, after = tags("before.png"), tags(sys.argv[1])
    print("tag pixels:", before, "->", after)
    assert all(after[s] - before[s] > 100 for s in ("waiting", "working")), "the counter is not on the screen"
for agent, session in (("claude", "a"), ("claude", "b"), ("codex", "c"), ("cortex", "d")):
    hook(agent, "SessionEnd", session, "")
time.sleep(0.5)
expect(0, "idle")
