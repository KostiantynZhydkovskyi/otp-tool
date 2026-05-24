"""Tests for deterministic TOTP helpers."""

import pytest

from otp_tool.core.errors import InvalidSecretError
from otp_tool.core.totp import current_code
from otp_tool.core.totp import seconds_remaining


RFC_SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"


@pytest.mark.parametrize(
    ("timestamp", "expected_6_digit"),
    [
        (59, "287082"),
        (1111111109, "081804"),
        (1111111111, "050471"),
        (1234567890, "005924"),
        (2000000000, "279037"),
        (20000000000, "353130"),
    ],
)
def test_current_code_matches_rfc_6238_vectors(
    timestamp: int,
    expected_6_digit: str,
) -> None:
    assert current_code(RFC_SECRET, now=timestamp) == expected_6_digit


def test_seconds_remaining_boundary_conditions() -> None:
    assert seconds_remaining(now=60) == 30
    assert seconds_remaining(now=89) == 1


def test_current_code_raises_invalid_secret_error_for_invalid_base32() -> None:
    with pytest.raises(InvalidSecretError):
        current_code("not!base32", now=59)


def test_current_code_uses_system_time_when_now_is_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("otp_tool.core.totp.time.time", lambda: 59)

    assert current_code(RFC_SECRET) == "287082"


def test_seconds_remaining_uses_system_time_when_now_is_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("otp_tool.core.totp.time.time", lambda: 89)

    assert seconds_remaining() == 1


def test_current_code_raises_invalid_secret_error_for_empty_secret() -> None:
    with pytest.raises(InvalidSecretError):
        current_code("   ", now=59)
