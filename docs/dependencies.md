# Dependencies

## First-party packages

Single package: `otp_tool` (this repository).

## Runtime third-party dependencies

| Package | Purpose | License | Notes |
| --- | --- | --- | --- |
| `PySide6` | Qt 6 GUI bindings | LGPL-3.0 | Heavy but pip-installable; ships its own Qt libs |
| `pyotp` | TOTP/HOTP implementation per RFC 6238 / 4226 | MIT | Tiny, no transitive deps |

That's it. No HTTP client, no database driver, no crypto library beyond
what `pyotp` and stdlib provide.

## Development dependencies

| Package | Purpose |
| --- | --- |
| `pytest` | Test runner |
| `ruff` | Linter + formatter |
| `build` | PEP 517 wheel builder (optional) |

Future / conditional:

- `pytest-qt` — only if GUI tests are added
- `mypy` — if type checking is enforced in CI

## Critical runtime dependencies

- **Operating system:** Linux with a working Qt 6 platform plugin (xcb or
  wayland)
- **System clock:** must be reasonably accurate (TOTP tolerates ±1 period)

## External services

None.
