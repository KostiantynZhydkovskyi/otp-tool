# Risks

## Known risks and gaps

- **Unencrypted secret storage.** Secrets sit in plain JSON. Anyone with read
  access to the user's home directory (a backup, a stolen laptop, a malicious
  process under the same UID) can exfiltrate every TOTP seed. Accepted as a
  deliberate v1 trade-off. Mitigations: file mode `0600`, parent directory
  `0700`. Tracked as a backlog item for v2 (master-password / keyring).
- **No code signing or distribution channel.** Users install from source. No
  attempt to verify integrity beyond what `pip`/`pipx` provide.
- **No backup/sync.** A wiped home directory loses all seeds. The user is
  responsible for backing up `secrets.json`.

## Security and secrets handling notes

- Never log the secret value. Log only account names where useful.
- Never include secrets in error messages shown to the user.
- File mode `0600` is enforced on every write, not just creation.
- No network code paths exist in v1; do not introduce any without a security
  review.

## Fragile areas

- **PySide6 platform plugin loading** can fail in unusual environments
  (Wayland-only systems without xcb fallback, missing system libs). Document
  the `QT_QPA_PLATFORM` workaround in `operations.md`.
- **System clock drift** invalidates codes silently — users may blame the
  app. Consider a warning if `time.time()` differs notably from an expected
  monotonic baseline (deferred).

## Unknowns and open questions

- Packaging beyond `pipx`: AppImage, Flatpak, distro packages? Not decided.
- Auto-start on login? Not in v1.
- Multi-monitor / DPI behavior? Not yet tested.
