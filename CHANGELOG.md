# Changelog

This project follows [Semantic Versioning](https://semver.org).

## 1.1.0

- Several agents at once: a counter above the companion, one tag per state, from two agents up. The menu lists each one, and numbers those that share a CLI and a project.
- `attelage versions` shows the installed and latest version of each CLI, and whether Attelage works with it.
- `attelage update` updates Attelage, then the connected CLIs you agree to, then their connections.
- While it is open, the companion notices within a minute that a connected CLI changed version, and tells you if something is to be done.
- An unsupported version is explained, with an offer to update it, instead of failing silently.
- Cortex Code is no longer counted twice when Claude Code is connected too: it also runs Claude Code's hooks.
- T3 Code: permissions that it answers by itself no longer show as "waiting for you".
- OpenCode 2.x: the plugin now supports its new plugin format, alongside OpenCode 1.x (1.18.29 or newer).

## 1.0.0

First public release.

- Eight animated companions, each with five states: working, waiting for you, done, error, idle.
- Seven CLIs: Claude Code, Codex CLI, Gemini CLI, Antigravity, GitHub Copilot CLI, Snowflake Cortex Code, OpenCode.
- Windows, macOS and Linux.
- Automatic detection, a visible diff before any change, backups, and an uninstaller that restores the original files.
- Native notifications with the project and the duration, optional sounds, local statistics, start at login.
- Claude Code plugin, and instructions that let any AI agent install it for you.
- Interface in English and French.
