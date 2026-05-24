# otp-tool

## What It Is

`otp-tool` is a single-screen TOTP viewer for Linux desktop systems. It lets you store account secrets locally and view current 6-digit RFC 6238 codes with a live countdown and click-to-copy behavior.

## Status

Pre-release. v1 is in active development.

## Install

End users:

```bash
pipx install .
```

Developers:

```bash
pip install -e ".[dev]"
```

For full environment setup details, see [docs/setup.md](docs/setup.md).

## Run

```bash
otp-tool
# or
python -m otp_tool
```

## Adding An Account

1. Click `Add`.
2. Enter account `Name` and base32 `Secret` (required).
3. Optionally enter `Issuer`.

The app validates input against TOTP/base32 rules. Reference: [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238).

## Where My Data Lives

Account data is stored at:

- `~/.config/otp-tool/secrets.json`

The file is written with mode `0600` and the parent directory with mode `0700`.

Important: storage is currently **unencrypted** by design in v1. See [docs/risks.md](docs/risks.md).

## Backup

Copy `~/.config/otp-tool/secrets.json` to your backup location.

## Limitations (v1)

- No QR import
- No encryption/keyring integration
- No sync/import/export workflows

See [docs/risks.md](docs/risks.md) for details and deferred items.

## Development

- [docs/development-standards.md](docs/development-standards.md)
- [docs/ai-agents-guide.md](docs/ai-agents-guide.md)
- [docs/README.md](docs/README.md)

## License - TBD

License has not been finalized yet.
