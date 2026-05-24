# Setup

## Prerequisites

- Linux (tested target; other Unix-likes may work)
- Python **3.11 or newer**
- `pip` (and optionally `pipx`)
- System Qt 6 runtime libraries — most modern Linux distros already ship
  these; PySide6 bundles the rest via pip wheels.

## Install (development)

```bash
git clone <repo-url> otp-tool
cd otp-tool
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Install (end user)

```bash
pipx install .
```

This creates the `otp-tool` console script on `$PATH`.

## Environment variables

- `XDG_CONFIG_HOME` — optional. If set, secrets are stored at
  `$XDG_CONFIG_HOME/otp-tool/secrets.json`. Otherwise defaults to
  `~/.config/otp-tool/secrets.json`.

No other environment variables are read. No secrets are sourced from the
environment.

## Run

```bash
otp-tool
# or
python -m otp_tool
```

## Run tests and linters

```bash
pytest
ruff check .
ruff format --check .
```
