"""Persistence helpers for otp-tool account storage."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from otp_tool.core.errors import InvalidSecretError
from otp_tool.core.errors import StorageError
from otp_tool.core.models import Account

STORAGE_FILENAME = "secrets.json"
STORAGE_VERSION = 1


def default_storage_path() -> Path:
    """Return the default account storage path under XDG config."""
    xdg_config_home = os.getenv("XDG_CONFIG_HOME", "").strip()
    config_root = (
        Path(xdg_config_home).expanduser()
        if xdg_config_home
        else Path.home() / ".config"
    )
    return config_root / "otp-tool" / STORAGE_FILENAME


def load_accounts(path: Path | None = None) -> list[Account]:
    """Load accounts from storage, returning an empty list if missing."""
    storage_path = path or default_storage_path()
    if not storage_path.exists():
        return []

    try:
        raw_data = json.loads(storage_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        msg = "Failed to read storage file"
        raise StorageError(msg) from exc

    if not isinstance(raw_data, dict):
        msg = "Storage file must contain a JSON object"
        raise StorageError(msg)

    version = raw_data.get("version")
    if version != STORAGE_VERSION:
        msg = "Unsupported storage version"
        raise StorageError(msg)

    raw_accounts = raw_data.get("accounts")
    if not isinstance(raw_accounts, list):
        msg = "Storage accounts payload must be a list"
        raise StorageError(msg)

    accounts: list[Account] = []
    for raw_account in raw_accounts:
        if not isinstance(raw_account, dict):
            msg = "Account entries must be JSON objects"
            raise StorageError(msg)

        try:
            account = Account.from_user_input(
                name=str(raw_account.get("name", "")),
                secret=str(raw_account.get("secret", "")),
                issuer=_optional_text(raw_account.get("issuer")),
            )
        except (TypeError, ValueError, InvalidSecretError) as exc:
            msg = "Storage file contains invalid account data"
            raise StorageError(msg) from exc

        accounts.append(account)

    return accounts


def save_accounts(accounts: list[Account], path: Path | None = None) -> None:
    """Persist accounts to storage using an atomic replace."""
    storage_path = path or default_storage_path()
    storage_dir = storage_path.parent

    temp_path: Path | None = None
    try:
        storage_dir.mkdir(parents=True, exist_ok=True)
        os.chmod(storage_dir, 0o700)

        payload = {
            "version": STORAGE_VERSION,
            "accounts": [_account_to_dict(account) for account in accounts],
        }

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=storage_dir,
            delete=False,
        ) as temp_file:
            json.dump(payload, temp_file, ensure_ascii=False)
            temp_file.write("\n")
            temp_file.flush()
            os.fsync(temp_file.fileno())
            temp_path = Path(temp_file.name)

        os.chmod(temp_path, 0o600)
        os.replace(temp_path, storage_path)
        os.chmod(storage_path, 0o600)
    except OSError as exc:
        if temp_path is not None:
            _safe_unlink(temp_path)
        msg = "Failed to save storage file"
        raise StorageError(msg) from exc


def _account_to_dict(account: Account) -> dict[str, str | None]:
    return {
        "name": account.name,
        "secret": account.secret,
        "issuer": account.issuer,
    }


def _optional_text(value: object) -> str | None:
    if value is None:
        return None
    return str(value)


def _safe_unlink(path: Path) -> None:
    try:
        path.unlink()
    except FileNotFoundError:
        return
