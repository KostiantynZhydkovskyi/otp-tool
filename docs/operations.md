# Operations

## Common tasks

| Task | Command |
| --- | --- |
| Run the app | `otp-tool` |
| Run tests | `pytest` |
| Lint | `ruff check .` |
| Auto-fix lint | `ruff check --fix .` |
| Format | `ruff format .` |
| Build wheel | `python -m build` |

## Maintenance routines

- **Back up secrets:** copy `~/.config/otp-tool/secrets.json` to a safe
  location. The file is plain text — handle accordingly.
- **Reset state:** delete `~/.config/otp-tool/secrets.json`. The app
  recreates an empty file on next launch.
- **Migrate to a new machine:** copy the secrets file over.

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `ImportError: PySide6` | PySide6 not installed in the active env | `pip install PySide6` |
| Codes show but never refresh | System clock drift | Sync via `timedatectl` / NTP |
| Codes wrong on remote service | Clock drift on either side, or wrong secret | Verify secret; check `date` and remote clock |
| "Invalid secret" on add | Secret not valid base32 (spaces are stripped automatically; pad is optional) | Re-copy from source |
| App fails to start on Wayland | Qt platform plugin issue | Try `QT_QPA_PLATFORM=xcb otp-tool` |

## Logs and metrics

- Logging goes to **stderr** at `INFO` level by default. Run from a terminal
  to see logs.
- No metrics, no remote telemetry, no crash reporting.
