# Code map

## Planned directory layout

| Path | Purpose |
| --- | --- |
| `src/otp_tool/` | Application package root |
| `src/otp_tool/__main__.py` | Enables `python -m otp_tool` |
| `src/otp_tool/core/` | UI-independent logic (TOTP, storage, models) |
| `src/otp_tool/gui/` | PySide6 windows, dialogs, widgets |
| `tests/` | pytest unit tests, mirroring `src/otp_tool/` layout |
| `docs/` | Documentation set (this folder) |
| `pyproject.toml` | Project metadata, dependencies, console scripts |
| `README.md` | User-facing install/run instructions |
| `.gitignore` | Standard Python ignores |

## Application entry points

- Console script `otp-tool` → `otp_tool.gui.app:main` (declared in
  `pyproject.toml`)
- Module form: `python -m otp_tool` → `otp_tool/__main__.py` → same `main()`

## Important configuration files

- `pyproject.toml` — dependencies, project metadata, ruff/pytest config
- `~/.config/otp-tool/secrets.json` — runtime user data (NOT in repo)

## Notable scripts / Make targets

Not applicable in v1. Commands live in `pyproject.toml` and are invoked
directly via `ruff`, `pytest`, etc.

## Generated code or build outputs

- `dist/`, `build/`, `*.egg-info/` — produced by `python -m build` or
  `pip install -e .`; excluded by `.gitignore`.

## Ignored paths and rationale

- `.venv/`, `venv/` — local virtualenvs, never inspected.
- `__pycache__/`, `*.pyc` — Python bytecode cache.
- `.pytest_cache/` — pytest internal state.
- `.ruff_cache/` — linter cache.
