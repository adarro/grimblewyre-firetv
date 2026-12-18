# PyPI Release Flow Plan

## Status

Implemented on `issue-2-pypi-release-flow` for the `grimblewyre-firetv`
standalone client (issue
[#2](https://github.com/adarro/grimblewyre-firetv/issues/2)). Packaging,
versioning, local/container validation, and the CI/release workflows are in
place. The remaining steps are one-time human configuration on PyPI/GitHub and
the first `0.1.0` tag.

## Goal

Prepare and execute a trustworthy PyPI release flow: correct packaging
metadata, a single source of truth for the version, automated quality gates in
CI, and publication via trusted publishing from a signed tag — with no
long-lived tokens.

## Decisions

- **D1 — Python floor:** `requires-python = ">=3.14"`, matching Home Assistant
  core (the primary consumer). CI matrix is 3.14 and 3.15 on `ubuntu-latest`.
- **D2 — Version source of truth:** `[project] dynamic = ["version"]` with
  `[tool.setuptools.dynamic] version = {attr = "firetv_client.__version__"}`;
  `src/firetv_client/__init__.py` is authoritative and `scripts/check_release.py`
  enforces tag == version == CHANGELOG heading.
- **D3 — First published version:** `0.1.0` (a `.dev*` release would be
  invisible to unpinned `pip install`).
- **D4 — Trigger:** signed annotated `vX.Y.Z` tag on `main`; PyPI publish is
  additionally gated by a `pypi_pub` environment with required reviewers.
- **D5 — Lint:** Trunk (`actionlint`, `bandit`, `black`, `checkov`,
  `git-diff-check`, `isort`, `markdownlint`, `pinact`, `prettier`, `ruff`,
  `taplo`, `trufflehog`, `yamllint`), mirroring the parent repository.
- **D6 — Tests:** a session-scoped `tests/conftest.py` starts the mock Fire TV,
  so `python -m pytest` is self-contained.
- **D7 — Provenance:** build attestations via `actions/attest-build-provenance`.

## Plan

### 1. Packaging and repository hygiene

- [x] Raise the Python floor to 3.14 and tighten `aiohttp>=3.14,<4`.
- [x] Remove the stale `[tool.poetry]` table (the backend is setuptools).
- [x] Add classifiers, keywords, authors, and project URLs (no `License ::`
      classifier — PEP 639 forbids it alongside `license = "MIT"`).
- [x] Add `src/firetv_client/py.typed` and explicit package data.
- [x] Add `[tool.pytest.ini_options]` (strict asyncio, function loop scope).
- [x] Move `tests/simple_test.py` to a real `tests/test_import.py`.
- [x] Use the shared `API_KEY` constant in `client.py`.
- [x] Add a deterministic `MANIFEST.in`.
- [x] Regenerate `pylock.toml` and `containers/requirements-*.txt` for 3.14.
- [x] Update the container base images (`python:3.14-slim`,
      `mambaorg/micromamba:2.10.0-ubuntu24.04`) and simplify the test runner.

### 2. Versioning

- [x] Single source of truth (dynamic `attr:` version).
- [x] `CHANGELOG.md` (Keep a Changelog) with a `0.1.0` entry.
- [x] `scripts/check_release.py` consistency gate.
- [ ] Create the `0.1.0 — first PyPI release` milestone.
- [ ] Open the sub-issues for remaining work (see issue #2).

### 3. CI and quality gates

- [x] `ci.yml`: lint, type check, test matrix (3.14/3.15), lock drift,
      coverage, package build, and artifact smoke tests.
- [x] `release.yml`: build → TestPyPI → validate → PyPI (gated) → attest →
      GitHub Release.
- [x] Trunk configuration (`.trunk/`) mirroring the parent repository.

### 4. One-time human configuration

- [x] Add a pending trusted publisher at pypi.org (owner `truthencode`, repo
      `grimblewyre-firetv`, workflow `release.yml`, environment `pypi_pub`).
- [x] Add a pending trusted publisher at test.pypi.org (owner `truthencode`,
      environment `testpypi_pub`).
- [x] Create the `pypi_pub` and `testpypi_pub` GitHub environments; add required
      reviewers to `pypi_pub` (and remove them from `testpypi_pub`).
- [ ] Require branch protection on `main` (require-PR rule done; status checks,
      approvals, and a `v*` tag-protection rule pending — issue #4).

### 5. First release run

- [ ] Bump/confirm `0.1.0`, tag `v0.1.0` (signed), push, approve `pypi_pub`.
- [ ] Verify the package on PyPI and post results to issue #2.
- [ ] Bump the parent `firetv_client` submodule pin and update parent docs.

## Completion criteria

- `pip install grimblewyre-firetv==0.1.0` works in a clean venv on 3.14/3.15.
- Publishing happens only from a signed `v*` tag via OIDC, with no stored tokens.
- `twine check --strict` and the wheel audit pass on every PR.
- Version, tag, and CHANGELOG are enforced to agree by CI.
- Branch protection requires all quality gates.
