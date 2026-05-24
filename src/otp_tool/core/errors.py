"""Domain exceptions for otp-tool core."""


class OtpToolError(Exception):
    """Base exception for all otp-tool domain errors."""


class InvalidSecretError(OtpToolError):
    """Raised when an OTP secret is not valid base32."""


class InvalidAccountError(OtpToolError):
    """Raised when account field validation fails."""


class StorageError(OtpToolError):
    """Raised when persistence operations fail."""


class DuplicateAccountError(OtpToolError):
    """Raised when adding an account with an existing name."""
