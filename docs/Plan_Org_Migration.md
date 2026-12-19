# Organization Migration Plan

## Status

Complete. The migration to `truthencode`, reference rewrite, branch/tag
protection, Pages re-deploy, PyPI trusted publishers, and the first release
(`v0.1.1`) are all done. Remaining follow-ups: the parent `firetv_client`
submodule pin bump (`### 9`) and the optional Trunk GitHub App install; the
durable `.dev` dry-run improvement is tracked in issue #14.

## Goal

Move both `grimblewyre-firetv` and its parent `grimblewyre` from the personal
account `adarro` to the GitHub organization `truthencode`, so Trunk Platform
(Merge Queue / Flaky Tests) and SonarQube Cloud — both bound to `truthencode` —
can cover the repositories, then publish `grimblewyre-firetv` to PyPI.

## Ground truth (verified)

| Item               | Value                                                                                |
| ------------------ | ------------------------------------------------------------------------------------ |
| Child repo         | `adarro/grimblewyre-firetv`, public, id **1495522089**, `main`, 0 forks              |
| Parent repo        | `adarro/grimblewyre`, public, id **1494271581**, `main`, Apache-2.0                  |
| Target collision   | `truthencode/grimblewyre` and `truthencode/grimblewyre-firetv` both **404**          |
| Account rights     | `adarro` is an active **admin** of `truthencode`                                     |
| PyPI / TestPyPI    | `grimblewyre-firetv` → **404** on both (nothing published)                           |
| Tags               | none (local and remote)                                                              |
| Parent Pages       | enabled, workflow-built, no CNAME → `https://adarro.github.io/grimblewyre/`          |
| Parent discussions | enabled                                                                              |
| Parent submodules  | 4, all `adarro/*`; `firetv_client` pinned at stale `ce53c5a`                         |
| Child environments | `pypi_pub` (branch policy only), `testpypi_pub` (reviewers + branch policy)          |
| Child rulesets     | one active "Default Main" (`~DEFAULT_BRANCH`: block deletion/force-push, require PR) |
| Child secrets      | none                                                                                 |

## Decisions

- **D1 — Scope:** transfer `grimblewyre-firetv` and `grimblewyre`. The parent's
  other three submodules (`ubiquitous-octo-invention`, `hass_core`, `firetv-remote`)
  stay under `adarro`; only the `firetv_client` submodule URL is repointed.
- **D2 — Preserve provenance:** `docs/ADR_05_provenance.md` records that
  `firetv-remote` was forked _by `adarro`_; those historical lines are not rewritten.
- **D3 — Pages is not redirected:** re-deploy at
  `https://truthencode.github.io/grimblewyre/` and update the URLs that point at it.
- **D4 — PyPI trusted publishing:** pending publishers use owner `truthencode`.
- **D5 — Never recreate `adarro/grimblewyre*`:** GitHub permanently deletes all
  redirects the moment an old path is reused, which would break the parent's
  submodule URLs for existing clones.
- **D6 — Trunk:** `pinact` is pinned to `4.0.0` with plugin ref `v1.11.0` on CLI
  `1.29.0`. The prior `pinact@5.0.2` + `v1.11.0` combination was broken (v5 needs
  `--format`, the v1.11.0 driver passed `-format`). The parent has the same latent
  bug and needs the same fix.

## Plan

### 0. Land PR #9 green (pre-migration)

- [x] Port the parent's `.trunk/configs/` (`.markdownlint.yaml`,
      `.yamllint.yaml`, `.isort.cfg`) and add `.bandit`.
- [x] Fix the `pinact` version/comment mismatch and add full-version action comments.
- [x] Grant `checks: write` on the `lint` job so Trunk can post annotations.
- [x] Demote the duplicate H1 in `.clinerules/rules/*.md`.
- [x] `python -m pytest` (3.14/3.15) and `trunk check --all` green; pip/uv/conda
      container tests green (poetry is a pre-existing dynamic-versioning
      exception, tracked in issue #13).

### 1. Preflight

- [x] Snapshot both repos' rulesets/environments/pages for post-transfer diffing.
- [x] Bare-clone backups of both repos to `/tmp`.
- [x] Record the numeric repo ids (proving transfer, not recreate).

### 2. Transfer (child first)

- [x] `gh api -X POST repos/adarro/grimblewyre-firetv/transfer -f new_owner=truthencode`
- [x] `gh api -X POST repos/adarro/grimblewyre/transfer -f new_owner=truthencode`

### 3. Local + GitHub hygiene

- [x] Repoint local remotes (HTTPS; org SSO blocks SSH until the key is authorized).
- [x] Verify repo ids unchanged; ruleset/environments survived.
- [x] Confirm org Actions policy allows third-party actions (CI runs green at truthencode).
- [x] Re-check child issue assignees intact (all `adarro` assignments retained).

### 4. Restore Pages

- [x] Pages re-deployed on the `main` push (auto-triggered by `pages.yml`).
- [x] Verify `https://truthencode.github.io/grimblewyre/` renders (HTTP 200).

### 5. Rewrite references

- [x] Child: rewrite all **28** `adarro` references across 5 files.
- [x] Parent: rewrite **13** of **19**; preserve 6 (see matrix below).
- [x] `git submodule sync --recursive` in the parent.

### 6. Trunk Platform + SonarQube Cloud

- [ ] Install the Trunk GitHub App on `truthencode` (optional Merge Queue after publish).
- [x] SonarQube Cloud auto-provisioned at `truthencode_grimblewyre-firetv` (verifying
      on PR #9); `.vscode/settings.json` updated.

### 7. PyPI publishers, environments, protection

- [x] Fix pre-existing gap: required reviewers added to `pypi_pub`, removed from
      `testpypi_pub`.
- [x] Add pending publishers at pypi.org and test.pypi.org (owner `truthencode`).
- [x] Add required status checks + approvals to `main`, and a `v*` tag rule
      (issue #4).

### 8. Dry run, then first publish

- [x] `workflow_dispatch` on `release.yml` (TestPyPI publish + validate succeeded).
- [x] Tag `v0.1.1` (signed), approve `pypi_pub`, verify on PyPI.

### 9. Parent follow-ups

- [x] Bump the stale `firetv_client` submodule pin to `v0.1.1`.
- [x] Update parent docs (`Plan_Architecture.md`, ADR-07, extraction plan).

## Rewrite matrix

- **Child** — 28 `adarro` occurrences across 5 files, all rewritten to
  `truthencode`: `README.md` (19), `pyproject.toml` (5, incl. `Homepage`),
  `docs/Plan_PyPI_Release_Flow.md` (2), `docs/RELEASE.md` (1),
  `.vscode/settings.json` (1).
- **Parent** — 19 occurrences across 7 files; **13 rewritten, 6 preserved**:

| File                                    | Occ | Action                                                                 |
| --------------------------------------- | --- | ---------------------------------------------------------------------- |
| `README.md`                             | 4   | rewrite 3 (Pages URL ×2, firetv link); keep 1 (`adarro/firetv-remote`) |
| `site/index.html`                       | 3   | rewrite all 3                                                          |
| `.gitmodules`                           | 4   | rewrite 1 (`firetv_client`); keep 3 submodules                         |
| `docs/Plan_Architecture.md`             | 2   | rewrite both                                                           |
| `docs/Plan_FireTV_Client_Extraction.md` | 2   | rewrite both                                                           |
| `docs/ADR_07_library_contract.md`       | 1   | rewrite                                                                |
| `docs/ADR_05_provenance.md`             | 3   | rewrite 1 (LICENSE link); **keep 2** (provenance prose)                |

## Completion criteria

- Both repo ids unchanged; remotes point at `truthencode`; no `adarro` hits remain
  except the six intentional parent exceptions and the two ADR-05 provenance lines.
- Pages live at `truthencode.github.io/grimblewyre/`.
- `pip install grimblewyre-firetv==0.1.1` works on 3.14 and 3.15 from
  `truthencode`-built metadata.
- Publishing happens only from a signed `v*` tag via OIDC, gated by `pypi_pub`
  reviewers.
