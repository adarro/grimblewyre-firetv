# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

For pre-1.0 releases the SemVer contract is: MINOR versions may contain
breaking changes; PATCH versions contain backward-compatible fixes only.

## [Unreleased]

## [0.1.1] - 2026-12-18

### Added

- Async `FireTV` client for the community-documented local Fire TV remote API.
- Navigation, media, app-launch, and text-input commands, plus DIAL wake.
- Typed exception hierarchy (`TVError`, `ConnectionError`, `AuthenticationError`, `ValidationError`, `DeviceError`, `NotFoundError`).
- `py.typed` marker (PEP 561) and Python 3.14+ support with `aiohttp>=3.14,<4`.
- Self-contained mock-server pytest fixture, so `python -m pytest` needs no external services.
- Release metadata: classifiers, keywords, authors, and project URLs.

### Changed

- The package version is now derived from `firetv_client.__version__` (single source of truth).
- Hard-coded `X-Api-Key` value moved to the shared `API_KEY` constant.
