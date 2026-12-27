# How it works

```
your CLI  --hook-->  hook.py  --one UDP packet on 127.0.0.1-->  companion window
```

1. `attelage install` adds a command to the official hooks of each CLI it finds.
2. On each event, the CLI runs `hook.py`. It reads the event, sends one packet to the companion and exits with code 0. If the companion is closed, it does nothing.
3. The companion keeps one state per session and shows the most urgent one.

A packet holds the CLI, the event, the project folder's name, the time, and fingerprints (SHA-256, shortened) of the session and of the tool call. Prompts, commands, code and results are never sent.

## The five states

| State | When | Until |
|---|---|---|
| Working | A prompt was sent, a tool finished | The end of the turn, or 15 minutes without news |
| Waiting | An approval or an answer is needed | A tool finishes, or the turn ends |
| Done | The turn ended | 10 seconds |
| Error | The turn failed | Your next prompt, or 30 minutes. It takes priority for 10 seconds only, so that it never hides sessions at work |
| Error, briefly | A tool failed, but the assistant carries on | 4 seconds |
| Idle | Nothing in progress | |

No CLI says when you approve a request, so the companion keeps looking at you until the approved tool finishes.

## Each CLI

| CLI | File | Notes |
|---|---|---|
| Claude Code | `~/.claude/settings.json` | Hooks run in the background, so it never waits for them, except for the Esc key, whose hook cannot be asynchronous. Version 2.1.139 or newer; 2.1.335 or newer for the Esc key. |
| Codex CLI | `~/.codex/hooks.json` | At its next start, Codex asks you to review the new hooks; they are skipped until you trust them. It sends no event when the model provider fails: the companion keeps working until your next prompt. |
| Gemini CLI | `~/.gemini/settings.json` | Gemini waits for the hook. |
| Antigravity | `~/.gemini/config/hooks.json` | No "waiting" state: the only event that could tell also decides permissions, and Attelage must not answer in your place. |
| Copilot CLI | `~/.copilot/hooks/attelage.json` | A file of its own. |
| Cortex Code | `~/.snowflake/cortex/hooks.json` | No event for failures or interruptions. The CLI may also read `~/.claude/settings.json`. |
| OpenCode | `~/.config/opencode/plugins/attelage.js` | A small plugin, a file of its own. |

`CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `COPILOT_HOME` and `XDG_CONFIG_HOME` are respected. A CLI running inside WSL cannot reach a companion installed on Windows: install Attelage inside WSL too.

Cursor's CLI is not supported yet: its users report hooks that do not run, or that block actions on Windows.

## The window

- **Windows**: Tkinter, with a transparent key color.
- **Linux**: Tkinter, cut along the pixels of the drawing with the X11 Shape extension. On Wayland, it needs XWayland.
- **macOS**: a small native Cocoa program, `window_mac.m`, compiled on your computer during the installation.

## Files

Everything is in `%LOCALAPPDATA%\Attelage` on Windows and `~/.local/share/attelage` elsewhere. `history.jsonl` holds the statistics: date, CLI, project name, duration, result. Turn it off with `attelage config history off`. Backups of your settings are in an `attelage-backups` folder next to each file.
