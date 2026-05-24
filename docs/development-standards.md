# Development Standards

> **Authoritative document.** All contributors (human or AI) must comply
> with these standards before submitting code for review. Violations block
> merge.

## Table of contents

1. [Architecture Overview](#1-architecture-overview)
2. [Project Principles](#2-project-principles)
3. [Layer Responsibilities](#3-layer-responsibilities)
4. [Data Contracts](#4-data-contracts)
5. [Error Handling](#5-error-handling)
6. [Logging Standards](#6-logging-standards)
7. [Configuration Management](#7-configuration-management)
8. [Testing Standards](#8-testing-standards)
9. [Security & Compliance](#9-security--compliance)
10. [Directory Layout](#10-directory-layout)
11. [Design Principles](#11-design-principles)
12. [Failure Handling & Resilience](#12-failure-handling--resilience)

---

## 1. Architecture Overview

- **Pattern:** strict two-layer separation — UI-independent **Core** and
  PySide6 **GUI**.
- **Process model:** single process, single Qt event loop, single thread.
- **Stack:** Python 3.11+, PySide6 (Qt 6), `pyotp`, plain JSON storage.
- **Diagram:**

```
GUI layer  (src/otp_tool/gui/)   <-- Qt, widgets, timers
    |
Core layer (src/otp_tool/core/)  <-- pure Python, no Qt
    |
Filesystem (~/.config/otp-tool/secrets.json, mode 0600)
```

- Imports flow **downward only**. Core must never import from GUI.

## 2. Project Principles

- **KISS first.** Reject any abstraction that does not earn its keep against
  the actual v1 scope.
- **YAGNI.** No speculative interfaces, plugin systems, or config knobs.
- **Single responsibility per module.**
- **Determinism in core.** Time and randomness are injected as parameters
  for testability (e.g., `now: int | None = None`).
- **Performance:** the app must remain responsive at <50 ms per UI tick
  with up to 50 accounts.

## 3. Layer Responsibilities

### Core (`src/otp_tool/core/`)

- **Owns:** TOTP computation, account model, JSON persistence, validation,
  XDG path resolution, custom exceptions.
- **Prohibited:** any `PySide6`/`PyQt` import; any GUI concept (widgets,
  signals, clipboards, dialogs); any threading or `asyncio`; any network
  I/O.

### GUI (`src/otp_tool/gui/`)

- **Owns:** windows, dialogs, widgets, the `QTimer`, clipboard interaction,
  user-facing message text, theming.
- **Prohibited:** persistence logic (delegate to `core/storage`); TOTP math
  (delegate to `core/totp`); raising raw exceptions instead of presenting
  user-friendly errors.

### Communication

- GUI calls core functions directly. Core may raise exceptions; GUI
  translates them to `QMessageBox` warnings.

## 4. Data Contracts

- **On-disk format** (`~/.config/otp-tool/secrets.json`):

```
{
  "version": 1,
  "accounts": [
    { "name": "...", "issuer": "...", "secret": "BASE32..." }
  ]
}
```

- `version` is mandatory. Any future format change requires a migration
  routine in `core/storage`.
- `name` is required, non-empty, trimmed. `issuer` is optional. `secret` is
  a base32 string; whitespace and padding are normalized on input.
- **In-memory:** represented by `core.models.Account` dataclass (frozen).
- **Validation:** done at the core boundary on add/load, never trusted from
  outside.
- **No DTO versioning beyond the file `version` field.** There is no public
  API.

## 5. Error Handling

- Core exception hierarchy lives in `src/otp_tool/core/errors.py`:
  - `OtpToolError` (base)
  - `InvalidSecretError` — secret fails base32 decode
  - `StorageError` — read/write/permission failure
  - `DuplicateAccountError` — adding an existing name
- Core **raises**; it does not return error tuples or sentinel values.
- GUI catches `OtpToolError` subclasses and presents a friendly
  `QMessageBox.warning`. Unknown exceptions are logged and re-raised so
  Qt's default handler shows them — they indicate a bug.
- User-facing messages contain no stack traces, no file paths beyond the
  user's own config dir, and no secret values.

## 6. Logging Standards

- Use the stdlib `logging` module. One module-level logger per file:
  `logger = logging.getLogger(__name__)`.
- **Levels:**
  - `DEBUG` — verbose internals, off by default.
  - `INFO` — startup, account add/remove (by name only), save success.
  - `WARNING` — recoverable issues (clock drift, missing optional field).
  - `ERROR` — unrecoverable issues that abort an operation.
- **Never log:** the base32 secret, the generated TOTP code, the full
  contents of `secrets.json`.
- **Format:** default `logging.basicConfig` is acceptable for v1; output
  to stderr. No file logging.
- Always include enough context for a single log line to be diagnostic on
  its own (e.g., the operation name and account name where safe).

## 7. Configuration Management

- **Hierarchy:** there is none worth configuring. The only knob is the
  storage path, derived from `$XDG_CONFIG_HOME` or `~/.config`.
- **Naming:** no app-specific environment variables. Do not add any
  without an explicit backlog item.
- **Environment-specific configs:** not applicable.
- **Sensitive data:** the JSON file itself is the only sensitive artifact.
  Mode `0600` is mandatory on every write.
- **Required vs optional:** `secrets.json` is created on demand. Nothing
  is required from the user beyond running the app once.

## 8. Testing Standards

- **Pyramid:** ~90% unit tests on `core/`, ~10% smoke tests on `gui/`
  (manual or `pytest-qt`, when justified).
- **Coverage gate:** 100% line coverage on `src/otp_tool/core/`. GUI is
  not gated.
- **Naming:** `tests/<layer>/test_<module>.py`; test functions named
  `test_<behavior>_<condition>`.
- **Structure:** strict Arrange-Act-Assert. No multiple unrelated
  assertions per test.
- **Determinism:** inject `now` for TOTP tests; use RFC 6238 reference
  vectors. Never use the system clock implicitly.
- **Filesystem:** all storage tests use pytest's `tmp_path`. Touching the
  real config dir from a test is a CI-blocking error.
- **Mocking:** core has nothing worth mocking. Do not mock `pyotp`.
- **CI integration:** all tests must pass and ruff must report clean
  before merge.

## 9. Security & Compliance

- **AuthN/Z:** none (single-user, local app).
- **Secure coding:**
  - Reject malformed base32 input before it reaches `pyotp`.
  - Enforce file mode `0600` on every write of `secrets.json`, parent
    directory `0700` on creation.
  - Never log or display secrets.
- **Data protection:** secrets are stored **unencrypted by explicit user
  choice in v1**. This is documented in `docs/risks.md` and tracked as a
  backlog item.
- **Compliance:** none applicable (personal-use desktop tool).
- **Dependency hygiene:**
  - Keep the runtime dependency list to two packages (`PySide6`,
    `pyotp`). Adding a third requires a backlog discussion.
  - Run `pip list --outdated` periodically; update on a deliberate
    cadence, not automatically.

## 10. Directory Layout

```
otp-tool/
├── src/
│   └── otp_tool/
│       ├── __init__.py
│       ├── __main__.py        # python -m otp_tool entry
│       ├── core/
│       │   ├── __init__.py
│       │   ├── models.py      # Account dataclass
│       │   ├── totp.py        # TOTP computation
│       │   ├── storage.py     # JSON load/save, XDG paths
│       │   └── errors.py      # exception hierarchy
│       └── gui/
│           ├── __init__.py
│           ├── app.py         # QApplication + main()
│           ├── main_window.py # single-screen list
│           └── add_dialog.py  # add account dialog
├── tests/
│   └── core/
│       ├── test_totp.py
│       ├── test_storage.py
│       └── test_models.py
├── docs/
├── pyproject.toml
├── README.md
└── .gitignore
```

- **File naming:** snake_case for modules; PascalCase for classes;
  snake_case for functions and variables.
- **Module placement:** new core capability → `core/<name>.py`; new
  dialog/window → `gui/<name>.py`. No deeper nesting until pressure
  justifies it.

## 11. Design Principles

- **Style guide:** PEP 8, enforced by `ruff format` (Black-compatible
  defaults).
- **Naming:**
  - Classes: `PascalCase` (`Account`, `MainWindow`, `InvalidSecretError`).
  - Functions/methods: `snake_case` (`load_accounts`, `current_code`).
  - Constants: `UPPER_SNAKE_CASE` (`STORAGE_FILENAME`, `PERIOD_SECONDS`).
  - Private helpers: leading underscore.
- **Comments:** default to none. Only add when the **why** is non-obvious
  (a workaround, a security invariant, a subtle constraint). Do not
  describe what the code does.
- **Docstrings:** required on public functions/classes in `core/`. One
  line minimum. GUI docstrings optional.
- **Review checklist (before requesting review):**
  - [ ] `ruff check .` clean
  - [ ] `ruff format --check .` clean
  - [ ] `pytest` green
  - [ ] No new runtime dependency unless approved
  - [ ] No Qt imports in `core/`
  - [ ] No secret values in logs, exceptions, or tests
  - [ ] Acceptance criteria from the sub-epic are demonstrably met
- **Refactoring:** allowed only inside the scope of an existing sub-epic
  or as its own dedicated sub-epic. Do not bundle drive-by refactors with
  feature work.

### Validation commands before review

| Step | Command |
| --- | --- |
| Build (editable install) | `pip install -e ".[dev]"` |
| Lint + auto-fix | `ruff check --fix .` |
| Format | `ruff format .` |
| Type check (optional) | `mypy src/otp_tool/core` |
| Test | `pytest` |

All four (excluding optional mypy) must succeed before requesting review.

## 12. Failure Handling & Resilience

- **Retries:** not applicable; no network or external dependency to
  retry.
- **Circuit breakers:** not applicable.
- **Timeouts:** not applicable.
- **Graceful degradation:**
  - If `secrets.json` is missing → start with an empty list (do not
    crash).
  - If `secrets.json` is malformed → refuse to overwrite; show an error
    dialog instructing the user where the file is. Never silently reset.
  - If file permissions cannot be set to `0600` → abort the save and
    surface `StorageError` to the GUI.
- **Health checks:** not applicable for a desktop GUI.
- **Monitoring:** stderr logs only.
