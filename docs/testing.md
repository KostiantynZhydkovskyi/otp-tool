# Testing

## Frameworks

- **`pytest`** — unit and integration tests
- **`pytest-qt`** — only if/when GUI behavior needs automated testing
  (currently planned to remain manual in v1)

## Layout

- All tests live under `tests/`, mirroring the `src/otp_tool/` package
  structure:
  - `tests/core/test_totp.py`
  - `tests/core/test_storage.py`
  - `tests/gui/...` (added only if needed)

## How to run

```bash
pytest                          # full suite
pytest tests/core               # core layer only
pytest -k totp                  # match by name
pytest --cov=otp_tool           # with coverage (requires pytest-cov)
```

## Coverage / quality gates

- v1 target: **100% coverage on `core/`** (it is pure, deterministic, and
  easy to test). GUI coverage is not gated.
- All tests must pass before any merge.

## Test data and fixtures

- Use RFC 6238 reference test vectors for TOTP verification.
- For storage tests, use `tmp_path` fixture — never touch the real config
  directory.

## E2E notes

Manual smoke test: launch the app, add a known account, confirm the code
matches another authenticator app on the same clock.
