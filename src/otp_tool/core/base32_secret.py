"""Shared base32 secret normalization and validation helpers."""

from __future__ import annotations

import base64
import binascii

from otp_tool.core.errors import InvalidSecretError


def normalize(raw: str) -> str:
    """Normalize a raw base32 secret for internal use."""
    return "".join(raw.split()).upper().rstrip("=")


def with_padding(normalized: str) -> str:
    """Return a normalized secret with RFC 4648 padding restored."""
    missing_padding = (-len(normalized)) % 8
    return normalized + ("=" * missing_padding)


def validate(raw: str) -> str:
    """Normalize and validate base32 secret input."""
    normalized = normalize(raw)
    if not normalized:
        msg = "Secret cannot be empty"
        raise InvalidSecretError(msg)

    try:
        base64.b32decode(with_padding(normalized), casefold=True)
    except (binascii.Error, ValueError) as exc:
        msg = "Secret must be valid base32"
        raise InvalidSecretError(msg) from exc

    return normalized
