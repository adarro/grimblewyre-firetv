# AGENTS.md

Guidance for AI coding agents and human contributors working in this repository.

## Scope

This repository is the standalone `grimblewyre-firetv` Python client. It is
framework-agnostic and has no Home Assistant dependency.

## Rules for agents

- Make small, focused, reviewable changes and run `python -m pytest` before finishing.
- Do not create or push `v*` tags. Release tags are created only by maintainers,
  signed, and pushed from `main`; they trigger the PyPI publish workflow.
- Do not approve deployments to the `pypi` GitHub environment; publishing is human-gated
  via required reviewers.
- Never commit secrets, credentials, or API tokens. Publishing uses PyPI trusted
  publishing (OpenID Connect); no long-lived tokens exist in this repository.
- Keep generated lockfiles (`pylock.toml`, `containers/requirements-*.txt`) in sync
  when dependencies change, using the commands in the README.
- Follow PEP 8 and the lint rules in `pyproject.toml` (ruff: B, D3, E, F; E501 is
  delegated to the formatter).

## Release flow

See [docs/Plan_PyPI_Release_Flow.md](docs/Plan_PyPI_Release_Flow.md) and
[docs/RELEASE.md](docs/RELEASE.md) for the full publishing workflow.

## Repository migration

See [docs/Plan_Org_Migration.md](docs/Plan_Org_Migration.md) for the plan to move
`grimblewyre-firetv` and its parent `grimblewyre` to the `truthencode` GitHub
organization before the first PyPI publish. The actual transfers are not part of
this repository's PR flow; they are gated on PR #9 landing green first.
