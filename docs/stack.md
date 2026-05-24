# Stack

## Languages and versions

- Python **3.11+** (source of truth: `pyproject.toml` once created)

## Frameworks and libraries

- **GUI:** PySide6 (Qt 6 bindings, LGPL)
- **TOTP:** `pyotp` (RFC 6238 implementation)
- **Standard library:** `json`, `pathlib`, `base64`, `os`

## Build tools and package managers

- `pip` / `pipx` for installation
- `pyproject.toml` (PEP 621) as the single project descriptor
- Build backend: `setuptools` or `hatchling` (to be chosen in Phase 1)

## Linters and formatters

- `ruff` for linting and formatting (single tool, fast, replaces flake8/black)
- Optional: `mypy` for type checking (target: strict on `core/`, lenient on `gui/`)

## Testing

- `pytest` for unit tests
- `pytest-qt` only if needed for GUI smoke tests (deferred to backlog if not needed)

## Datastores

- Local JSON file: `~/.config/otp-tool/secrets.json`
- No database, no broker, no external service

## Infrastructure / deployment

- Not applicable. Local install via `pipx install .` or system package later.

## Observability

- Not applicable for v1. Logging via `logging` stdlib to stderr only.
