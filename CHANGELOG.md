# Changelog

All notable changes to `awiam` are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-08

### Added
- Stable v1.0.0 release of `awiam` — zero-dependency directory and session store where deactivation is immediate and a corrupt store is never treated as an empty one.
- `--version` CLI flag reporting the package version directly from `awiam.__version__`.
- Version-truth and CLI exit-code tests verifying `pyproject.toml` / `awiam.__version__` parity, `--version`, and exit code `2` on corrupt stores.

### Verified
- All unit tests pass across Python 3.10 and 3.12 on Linux and Windows.
- Wheel and sdist pass `scripts/check_moat_boundary.py` moat guard checks.

## [0.1.0] - 2026-11-24

### Added
- Initial standalone release of `awiam` with `Directory`, `Subject`, `DirectoryUnreadableError`, `Sessions`, `Resolution`, and the `awiam` CLI (`add`, `list`, `deactivate`, `issue`, `resolve`, `revoke`, `doctor`).
- Atomic JSON store writes, SHA-256 hashed session token storage, constant-time token comparison, immediate session drop on deactivation, and strict `DirectoryUnreadableError` on corrupt stores.
