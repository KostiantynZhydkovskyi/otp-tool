"""Deterministic TOTP helpers for the GUI layer."""

from __future__ import annotations

import time

import pyotp

from otp_tool.core.base32_secret import validate as validate_base32_secret
from otp_tool.core.errors import InvalidSecretError

PERIOD_SECONDS: int = 30
DIGITS: int = 6


def current_code(secret: str, *, now: int | None = None) -> str:
    """Return the current 6-digit TOTP code for a secret."""
    try:
        normalized_secret = validate_base32_secret(secret)
        timestamp = _resolve_now(now)
        return pyotp.TOTP(
            normalized_secret,
            digits=DIGITS,
            interval=PERIOD_SECONDS,
        ).at(timestamp)
    except (InvalidSecretError, TypeError, ValueError) as exc:
        msg = "Secret must be valid base32"
        raise InvalidSecretError(msg) from exc


def seconds_remaining(*, now: int | None = None) -> int:
    """Return seconds remaining until the next TOTP rollover."""
    timestamp = _resolve_now(now)
    return PERIOD_SECONDS - (timestamp % PERIOD_SECONDS)


def _resolve_now(now: int | None) -> int:
    if now is None:
        return int(time.time())
    return int(now)
