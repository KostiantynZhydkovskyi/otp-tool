# Architecture

## System shape

Single-process desktop application. Layered structure with a strict
separation between UI-independent core logic and PySide6 GUI code.

```
+----------------------------+
|        GUI layer           |  PySide6 widgets, signals, QTimer
|   (src/otp_tool/gui/)      |
+-------------+--------------+
              |
              v
+----------------------------+
|        Core layer          |  TOTP engine, storage, models
|   (src/otp_tool/core/)     |  Pure Python, no Qt imports
+-------------+--------------+
              |
              v
+----------------------------+
|   Filesystem (JSON file)   |  ~/.config/otp-tool/secrets.json
+----------------------------+
```

## Main modules and responsibilities

- **`core/models.py`** — dataclasses for `Account` (name, secret, issuer).
- **`core/totp.py`** — generates current TOTP code and remaining-seconds value
  for a given secret. Wraps `pyotp`.
- **`core/storage.py`** — loads/saves the account list from/to the JSON file;
  ensures file mode `0600` and creates parent directory on first write.
- **`gui/main_window.py`** — `QMainWindow` listing accounts and codes; owns a
  single `QTimer` that ticks every second to refresh codes/countdown.
- **`gui/add_dialog.py`** — modal dialog for adding an account; validates the
  base32 secret before returning.
- **`gui/app.py`** — `QApplication` bootstrap and entry function.

## Data flow

1. On launch, `core/storage` reads the JSON file into a list of `Account`.
2. `gui/main_window` builds one row per account and starts a 1-second timer.
3. Each tick, `core/totp` recomputes the current code and seconds-left; the
   row is updated.
4. Add/remove operations mutate the in-memory list, then call
   `core/storage.save()` synchronously.
5. Clicking a code calls `QApplication.clipboard().setText(...)`.

## External integrations

None.

## Cross-cutting concerns

- **Configuration:** XDG path resolution (`$XDG_CONFIG_HOME`, fallback
  `~/.config`). No env vars, no config file beyond `secrets.json`.
- **Errors:** core layer raises domain-specific exceptions (`InvalidSecret`,
  `StorageError`); GUI converts them to `QMessageBox` warnings.
- **Concurrency:** none. Single thread, Qt event loop only.

## Deployment topology

Local install on the user's Linux machine. No containers, no cloud.
