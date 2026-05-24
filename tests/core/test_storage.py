"""Tests for JSON storage and filesystem safety guarantees."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from otp_tool.core.errors import StorageError
from otp_tool.core.models import Account
from otp_tool.core.storage import default_storage_path
from otp_tool.core.storage import load_accounts
from otp_tool.core.storage import save_accounts


def _accounts_fixture() -> list[Account]:
    return [
        Account.from_user_input(
            name="GitHub",
            secret="JBSWY3DPEHPK3PXP",
            issuer="Acme",
        ),
        Account.from_user_input(
            name="Müller",
            secret="JBSWY3DPEHPK3PXP",
            issuer=None,
        ),
    ]


def test_save_and_load_round_trip_preserves_accounts(tmp_path: Path) -> None:
    storage_path = tmp_path / "data" / "secrets.json"
    accounts = _accounts_fixture()

    save_accounts(accounts, storage_path)

    assert load_accounts(storage_path) == accounts


def test_load_accounts_missing_file_returns_empty_list(tmp_path: Path) -> None:
    assert load_accounts(tmp_path / "missing.json") == []


def test_load_accounts_malformed_json_raises_storage_error(tmp_path: Path) -> None:
    storage_path = tmp_path / "secrets.json"
    storage_path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(StorageError):
        load_accounts(storage_path)


def test_load_accounts_unknown_version_raises_storage_error_and_keeps_file(
    tmp_path: Path,
) -> None:
    storage_path = tmp_path / "secrets.json"
    content = {"version": 999, "accounts": []}
    storage_path.write_text(json.dumps(content), encoding="utf-8")
    original_text = storage_path.read_text(encoding="utf-8")

    with pytest.raises(StorageError):
        load_accounts(storage_path)

    assert storage_path.read_text(encoding="utf-8") == original_text


def test_load_accounts_missing_version_raises_storage_error(tmp_path: Path) -> None:
    storage_path = tmp_path / "secrets.json"
    storage_path.write_text(json.dumps({"accounts": []}), encoding="utf-8")

    with pytest.raises(StorageError):
        load_accounts(storage_path)


def test_load_accounts_non_object_payload_raises_storage_error(tmp_path: Path) -> None:
    storage_path = tmp_path / "secrets.json"
    storage_path.write_text(json.dumps(["not", "object"]), encoding="utf-8")

    with pytest.raises(StorageError):
        load_accounts(storage_path)


def test_load_accounts_non_list_accounts_raises_storage_error(tmp_path: Path) -> None:
    storage_path = tmp_path / "secrets.json"
    storage_path.write_text(
        json.dumps({"version": 1, "accounts": {"name": "x"}}),
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        load_accounts(storage_path)


def test_load_accounts_non_dict_entry_raises_storage_error(tmp_path: Path) -> None:
    storage_path = tmp_path / "secrets.json"
    storage_path.write_text(
        json.dumps({"version": 1, "accounts": ["bad"]}),
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        load_accounts(storage_path)


def test_load_accounts_invalid_account_payload_raises_storage_error(
    tmp_path: Path,
) -> None:
    storage_path = tmp_path / "secrets.json"
    storage_path.write_text(
        json.dumps(
            {
                "version": 1,
                "accounts": [
                    {"name": "ok", "secret": "not!base32", "issuer": None},
                ],
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(StorageError):
        load_accounts(storage_path)


def test_save_accounts_enforces_file_mode_0600(tmp_path: Path) -> None:
    storage_path = tmp_path / "cfg" / "secrets.json"

    save_accounts(_accounts_fixture(), storage_path)

    assert os.stat(storage_path).st_mode & 0o777 == 0o600


def test_save_accounts_enforces_directory_mode_0700(tmp_path: Path) -> None:
    storage_path = tmp_path / "cfg" / "secrets.json"

    save_accounts(_accounts_fixture(), storage_path)

    assert os.stat(storage_path.parent).st_mode & 0o777 == 0o700


def test_save_accounts_is_atomic_when_replace_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    storage_path = tmp_path / "cfg" / "secrets.json"
    original_payload = {
        "version": 1,
        "accounts": [
            {"name": "Original", "secret": "JBSWY3DPEHPK3PXP", "issuer": None},
        ],
    }
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    storage_path.write_text(json.dumps(original_payload), encoding="utf-8")
    original_text = storage_path.read_text(encoding="utf-8")

    def fail_replace(_: Path, __: Path) -> None:
        raise OSError("replace failed")

    monkeypatch.setattr("otp_tool.core.storage.os.replace", fail_replace)

    with pytest.raises(StorageError):
        save_accounts(_accounts_fixture(), storage_path)

    assert storage_path.read_text(encoding="utf-8") == original_text


def test_default_storage_path_honors_xdg_config_home(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", "/tmp/custom-xdg")

    assert default_storage_path() == Path("/tmp/custom-xdg/otp-tool/secrets.json")


def test_default_storage_path_falls_back_to_home_config(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setenv("HOME", "/tmp/example-home")

    assert default_storage_path() == Path(
        "/tmp/example-home/.config/otp-tool/secrets.json"
    )


def test_default_storage_path_treats_blank_xdg_as_unset(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", "   ")
    monkeypatch.setenv("HOME", "/tmp/example-home-2")

    assert default_storage_path() == Path(
        "/tmp/example-home-2/.config/otp-tool/secrets.json"
    )


def test_save_accounts_handles_missing_temp_file_during_cleanup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage_path = tmp_path / "cfg" / "secrets.json"

    def fail_replace_and_remove_temp(src: Path, _: Path) -> None:
        Path(src).unlink()
        raise OSError("replace failed")

    monkeypatch.setattr(
        "otp_tool.core.storage.os.replace", fail_replace_and_remove_temp
    )

    with pytest.raises(StorageError):
        save_accounts(_accounts_fixture(), storage_path)
