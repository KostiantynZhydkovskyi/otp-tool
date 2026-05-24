"""Core data models."""

from __future__ import annotations

from dataclasses import dataclass

from otp_tool.core.base32_secret import validate as validate_base32_secret
from otp_tool.core.errors import InvalidAccountError


@dataclass(frozen=True, slots=True)
class Account:
    """In-memory account model for a single TOTP secret."""

    name: str
    secret: str
    issuer: str | None = None

    @classmethod
    def from_user_input(
        cls,
        *,
        name: str,
        secret: str,
        issuer: str | None = None,
    ) -> Account:
        """Build a validated account from raw user-provided values."""
        normalized_name = _normalize_name(name)
        normalized_secret = validate_base32_secret(secret)
        normalized_issuer = _normalize_issuer(issuer)
        return cls(
            name=normalized_name,
            secret=normalized_secret,
            issuer=normalized_issuer,
        )


def _normalize_name(name: str) -> str:
    normalized_name = name.strip()
    if not normalized_name:
        msg = "Account name cannot be empty"
        raise InvalidAccountError(msg)
    return normalized_name


def _normalize_issuer(issuer: str | None) -> str | None:
    if issuer is None:
        return None
    normalized_issuer = issuer.strip()
    return normalized_issuer or None
