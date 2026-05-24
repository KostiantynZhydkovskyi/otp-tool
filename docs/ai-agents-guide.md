# AI Agents Guide

This file gives AI agents working on `otp-tool` the conventions, guardrails,
and quick commands they need to be productive without breaking anything.

## Coding conventions

- Python 3.11+ syntax. Use modern features (`match`, `|` union types,
  `dataclasses`).
- Type-annotate everything in `core/`. GUI code may type-annotate loosely.
- Keep `core/` **completely free of any Qt / PySide6 import**. The boundary
  is mechanical: a `grep -r "PySide" src/otp_tool/core/` must return zero
  matches.
- Prefer `pathlib.Path` over `os.path`.
- Raise specific custom exceptions from `core/`; never raise bare
  `Exception`.

## Where to make changes safely

| You want to... | Edit |
| --- | --- |
| Change how codes are computed | `src/otp_tool/core/totp.py` only |
| Change file layout / location | `src/otp_tool/core/storage.py` only |
| Tweak the main window UI | `src/otp_tool/gui/main_window.py` |
| Add a dialog | `src/otp_tool/gui/` (new file) |
| Add a CLI flag | Resist. v1 is GUI-only. Open a backlog item first. |

## Quick commands

```bash
pytest -x                  # fail fast
ruff check --fix . && ruff format .
python -m otp_tool         # manual smoke
```

Always run `ruff check .` and `pytest` before declaring a change complete.

## Diff/PR guidance

- Keep PRs small and focused; one sub-epic per PR is the norm.
- Do not bundle GUI and core changes unless the sub-epic explicitly requires
  it.
- Never commit a `secrets.json` or any base32 seed (even a test one that
  isn't a real account).
- Never commit a virtualenv, build artifacts, or IDE config.

## Guardrails

- **No network calls anywhere.** This app is offline-only by design.
- **No telemetry.** Do not add crash reporters, analytics, or "phone home"
  features.
- **No new heavy dependencies** without an explicit backlog item and
  approval. The dependency list is intentionally minimal (PySide6 + pyotp).
- **Do not change the on-disk format** of `secrets.json` without a migration
  step. Even though v1 has zero users, the discipline matters.
- **Do not bypass the file mode `0600` write.** It is the only thing
  standing between the user's secrets and a wide-open file.
