"""Tests for core error hierarchy."""

from otp_tool.core.errors import DuplicateAccountError
from otp_tool.core.errors import InvalidAccountError
from otp_tool.core.errors import InvalidSecretError
from otp_tool.core.errors import OtpToolError
from otp_tool.core.errors import StorageError


def test_error_hierarchy() -> None:
    assert issubclass(InvalidSecretError, OtpToolError)
    assert issubclass(InvalidAccountError, OtpToolError)
    assert issubclass(StorageError, OtpToolError)
    assert issubclass(DuplicateAccountError, OtpToolError)
