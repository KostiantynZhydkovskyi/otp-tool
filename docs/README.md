# otp-tool — Documentation Index

**otp-tool** is a minimal Linux desktop application that displays TOTP one-time
passwords on a single screen. The user adds accounts (name + base32 secret)
through a settings dialog, and the main window continuously displays the
current 6-digit codes for all accounts, refreshing every 30 seconds.

## Repository quick facts

| | |
| --- | --- |
| Language | Python 3.11+ |
| GUI framework | PySide6 (Qt 6) |
| TOTP library | `pyotp` |
| Storage | Plain JSON file under `~/.config/otp-tool/secrets.json` (mode `0600`) |
| Packaging | `pyproject.toml`, installable via `pipx` |
| Test framework | `pytest` |
| Project shape | Single-package monolith (no services, no network I/O) |
| Deployment | Local install only |

## Table of contents

- [Overview](overview.md) — what the project does and its main capabilities
- [Stack](stack.md) — languages, frameworks, and tooling
- [Architecture](architecture.md) — system shape and module boundaries
- [Code map](code-map.md) — directory layout and entry points
- [Setup](setup.md) — install, run, and environment
- [Operations](operations.md) — common tasks and troubleshooting
- [Testing](testing.md) — frameworks and how to run tests
- [Dependencies](dependencies.md) — third-party packages and runtime deps
- [Risks](risks.md) — known risks and open questions
- [AI agents guide](ai-agents-guide.md) — conventions for AI-assisted work
- [Development standards](development-standards.md) — mandatory standards

## Status

Pre-implementation. Master Plan approved for v1; Phase 1 epics being
created. No source code committed yet.
