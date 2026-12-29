<p align="center"><img src="assets/hero.gif" alt="Eight pixel-art companions at work: donkey, cat, robot, dragon, rocket, penguin, owl and frog" width="860"></p>

<p align="center"><b>Animated desktop companions for AI coding CLIs.</b><br>
Launch a prompt, go do something else: your companion works when your AI works, looks at you when it needs you, and celebrates when it is done.</p>

<p align="center"><a href="README.fr.md">Français</a> · <a href="docs/how-it-works.md">How it works</a> · <a href="docs/creating-a-companion.md">Create a companion</a> · <a href="CONTRIBUTING.md">Contribute</a></p>

## See it work

<p align="center"><img src="assets/demo-en.gif" alt="Two Claude Code sessions at work: the cat types, stops and looks at you when one needs an approval, then celebrates when both are done" width="860"></p>

<p align="center"><sub>The real Attelage next to the real Claude Code, with a sample task, sped up.</sub></p>

One glance tells you where your AI stands:

<p align="center"><img src="assets/states-en.gif" alt="The five states of the donkey: working, waiting for you, done, error, idle" width="860"></p>

## Why

Agents take minutes. You switch to something else, and come back to find that yours has been waiting for a "yes" for a quarter of an hour. Attelage keeps a small animated character in the corner of your screen, above everything else, connected to the official hooks of your CLIs. One glance is enough.

- **One companion for every CLI and every session.** The most urgent state wins: waiting, then error, then done, then working.
- **Notifications that say what matters**: which tool, which project, how long it took. Short tasks stay silent.
- **Out of the way.** Transparent, draggable, never takes the keyboard, and clicks go through its empty pixels.
- **Private.** The companion never goes online: no model is called, no telemetry. Your prompts and your code are neither stored nor passed on.
- **Careful with your settings.** You see the diff before any change, every file is backed up, and uninstalling gives the originals back.
- **No dependency.** Python's standard library, and that's it.

## Install

You need Python 3.8+. On macOS, also Apple's command line tools (`xcode-select --install`); on Linux, Tkinter (`sudo apt install python3-tk`).

### Let your AI do it

Paste this into Claude Code, Codex, Gemini, or any other agent:

> Install https://github.com/akisch01/attelage for me: read its AGENTS.md and follow it.

It detects your CLIs, shows you what would change, and starts the companion once you agree.

### By hand

```bash
git clone https://github.com/akisch01/attelage
cd attelage
python3 run.py install      # Windows: py run.py install
```

The installer makes its own copy: you can delete the folder afterwards. With pipx: `pipx install git+https://github.com/akisch01/attelage`, then `attelage install`.

### As a Claude Code plugin

```
/plugin marketplace add akisch01/attelage
/plugin install attelage@attelage
/attelage:setup
```

## Companions

<table>
<tr><td align="center"><img src="assets/donkey.gif" width="200" alt=""><br><code>donkey</code></td><td align="center"><img src="assets/cat.gif" width="200" alt=""><br><code>cat</code></td><td align="center"><img src="assets/robot.gif" width="200" alt=""><br><code>robot</code></td><td align="center"><img src="assets/dragon.gif" width="200" alt=""><br><code>dragon</code></td></tr>
<tr><td align="center"><img src="assets/rocket.gif" width="200" alt=""><br><code>rocket</code></td><td align="center"><img src="assets/penguin.gif" width="200" alt=""><br><code>penguin</code></td><td align="center"><img src="assets/owl.gif" width="200" alt=""><br><code>owl</code></td><td align="center"><img src="assets/frog.gif" width="200" alt=""><br><code>frog</code></td></tr>
</table>

Change yours from the right-click menu, or with `attelage companion cat`. You can also [draw your own](docs/creating-a-companion.md).

## Several agents at once

<p align="center"><img src="assets/agents-en.png" alt="Two sessions: one waits for an approval, the other works. Above the cat, a yellow tag ?1 and a blue tag ▶1" width="860"></p>

The companion plays the most urgent state: **waiting for you, then error, then done, then working**. From two busy agents up, tags count them above it:

| Tag | Meaning |
|---|---|
| Yellow `?` | agents that wait for you |
| Red `!` | agents stopped by an error |
| Green `✓` | agents that have just finished |
| Blue `▶` | agents at work |

An agent at rest does not count. Right-click to see each one, with its project and its time:

<p align="center"><img src="assets/menu-en.png" alt="The right-click menu lists both sessions, then the settings" width="420"></p>

To hide the tags: `attelage config counter off`.

## Versions

CLIs change fast, and a new version can break a connection. `attelage versions` tells where each one stands, and `attelage update` fixes what needs it, asking before each step.

<p align="center"><img src="assets/versions-en.png" alt="attelage versions: installed and latest version of each CLI, all ok" width="620"></p>

While it is open, the companion also watches the installed versions and warns you.

## Commands

| Command | What it does |
|---|---|
| `attelage start` / `stop` | Opens or closes the companion. While it is closed, the hooks do nothing. |
| `attelage companion [name]` | Lists the companions, or changes yours. |
| `attelage demo` | Shows the five states. |
| `attelage status` | Sessions in progress and connected CLIs (`--json` for scripts). |
| `attelage stats` | How long your agents worked, by tool and by project. |
| `attelage versions` | Installed and latest version of each CLI, and whether Attelage works with it (`--offline` to skip the lookup). |
| `attelage update` | Updates Attelage, the CLIs you agree to, and their connections. |
| `attelage config [name] [value]` | Settings: `notifications`, `notify_after` (seconds), `sound`, `counter`, `zoom`, `language`, `history`, `autostart`. |
| `attelage doctor` | Checks that everything works. |
| `attelage uninstall` | Removes everything and restores your files. |

If `attelage` alone is not found, use the full command that the installer prints at the end.

## Supported CLIs

| CLI | Working | Waiting for you | Done | Error | Checked with the real CLI |
|---|:-:|:-:|:-:|:-:|---|
| Claude Code | ✓ | ✓ | ✓ | ✓ | 2.1.358 |
| Codex CLI | ✓ | ✓ | ✓ | no | 0.180.0, except approvals |
| Gemini CLI | ✓ | ✓ | ✓ | tools only | 0.74.1 |
| GitHub Copilot CLI | ✓ | ✓ | ✓ | ✓ | 1.0.129 |
| OpenCode | ✓ | ✓ | ✓ | ✓ | 1.19.6; 2.6.7 on Windows |
| Snowflake Cortex Code | ✓ | ✓ | ✓ | some tools | in daily use on Windows |
| Antigravity | ✓ | no | ✓ | ✓ | not yet, from its documentation |

Unless noted, these checks were made on Linux. Details and limits: [how it works](docs/how-it-works.md). Your favorite CLI is missing? [Tell us](https://github.com/akisch01/attelage/issues).

## License

Code: [MIT](LICENSE). Drawings: [CC BY 4.0](LICENSE-ART.md), credit "Kokou Akpo, Attelage".

Attelage is an independent project, not affiliated with the makers of the CLIs it supports. *Attelage* is French for a team of animals harnessed together: it all started with a donkey.
