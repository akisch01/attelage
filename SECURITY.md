# Security

Attelage runs on your computer with your rights, and adds commands to the hooks of your AI CLIs. That deserves care.

- It opens no port to the network: the companion listens on `127.0.0.1` only, and ignores messages without the random token created at each start.
- Your prompts, commands, code and session identifiers are never sent to the companion, only fingerprints of them. The project folder's name is, so that notifications can show it.
- Nothing leaves your computer. There is no telemetry and no automatic update.
- No settings file is written without a visible diff, your agreement and a backup.

## Reporting a vulnerability

Please do not open a public issue. Use **Security > Report a vulnerability** on the GitHub repository.
