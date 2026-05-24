"""Tests for shared base32 secret helpers."""

import pytest

from otp_tool.core.base32_secret import normalize
from otp_tool.core.base32_secret import validate
from otp_tool.core.base32_secret import with_padding
from otp_tool.core.errors import InvalidSecretError


def test_normalize_strips_whitespace_uppercases_and_removes_padding() -> None:
    assert normalize("  jbsw y3dp ehpk3pxp==  ") == "JBSWY3DPEHPK3PXP"


def test_with_padding_restores_required_padding() -> None:
    assert with_padding("JBSWY3DPEHPK3PX") == "JBSWY3DPEHPK3PX="


def test_validate_returns_normalized_secret_for_valid_input() -> None:
    assert validate("jbsw y3dp ehpk3pxp") == "JBSWY3DPEHPK3PXP"


def test_validate_rejects_invalid_input() -> None:
    with pytest.raises(InvalidSecretError):
        validate("not!base32")


def test_validate_rejects_empty_input_after_normalization() -> None:
    with pytest.raises(InvalidSecretError):
        validate("   ==   ")


def test_validate_and_with_padding_round_trip_is_decodable() -> None:
    normalized = validate("jbsw y3dp ehpk3pxp")

    assert validate(with_padding(normalized)) == normalized
