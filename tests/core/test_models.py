"""Tests for core account model parsing and normalization."""

import pytest

from otp_tool.core.errors import InvalidAccountError
from otp_tool.core.errors import InvalidSecretError
from otp_tool.core.models import Account


VALID_SECRET = "JBSWY3DPEHPK3PXP"


def test_from_user_input_builds_hashable_frozen_account() -> None:
    account = Account.from_user_input(
        name="  GitHub  ",
        secret=VALID_SECRET,
        issuer="  Acme  ",
    )

    assert account.name == "GitHub"
    assert account.secret == VALID_SECRET
    assert account.issuer == "Acme"
    assert hash(account)


def test_from_user_input_normalizes_secret_case_whitespace_and_padding() -> None:
    account = Account.from_user_input(
        name="Example",
        secret="  jbsw y3dp ehpk3pxp==  ",
        issuer="   ",
    )

    assert account.secret == VALID_SECRET
    assert account.issuer is None


def test_from_user_input_rejects_empty_name() -> None:
    with pytest.raises(InvalidAccountError):
        Account.from_user_input(name="   ", secret=VALID_SECRET)


def test_from_user_input_rejects_invalid_base32_secret() -> None:
    with pytest.raises(InvalidSecretError):
        Account.from_user_input(name="Example", secret="not!base32")


def test_from_user_input_rejects_empty_secret_after_normalization() -> None:
    with pytest.raises(InvalidSecretError):
        Account.from_user_input(name="Example", secret="  ==  ")


def test_from_user_input_accepts_none_issuer() -> None:
    account = Account.from_user_input(name="Example", secret=VALID_SECRET)

    assert account.issuer is None
