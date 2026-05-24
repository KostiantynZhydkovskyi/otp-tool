# Overview

## Purpose and scope

`otp-tool` generates RFC 6238 TOTP (Time-based One-Time Password) codes for
user-managed accounts. It is a personal, single-user desktop utility — not a
multi-user service, not a password manager, not synced.

## High-level capabilities (v1)

- Add an account by entering a display name and a base32 secret
- Display all accounts and their current 6-digit TOTP codes on one screen
- Auto-refresh codes when the 30-second TOTP period rolls over
- Visual countdown indicator for the current period
- Click a code to copy it to the system clipboard
- Remove an account

## Primary entry points

- GUI launcher: `otp-tool` console script (defined in `pyproject.toml`)
- Module entry: `python -m otp_tool`

No HTTP server, no CLI subcommands beyond launching the GUI, no background
daemon.

## Project shape

Single-package Python monolith. One process, one window, one local JSON
file. No multi-service split is justified at this scale.

## Key directories (planned)

- `src/otp_tool/` — application package
- `src/otp_tool/gui/` — PySide6 widgets and windows
- `src/otp_tool/core/` — TOTP engine and storage (UI-independent)
- `tests/` — pytest tests
- `docs/` — this documentation set
