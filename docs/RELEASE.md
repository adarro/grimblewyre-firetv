# Release runbook

Step-by-step instructions for publishing a release of `grimblewyre-firetv`.
Publishing uses PyPI trusted publishing (OIDC); there are no API tokens.

## Prerequisites (one-time)

1. Register a pending trusted publisher for **PyPI** at
   <https://pypi.org/manage/account/publishing/>: project name
   `grimblewyre-firetv`, owner `truthencode`, repository `grimblewyre-firetv`,
   workflow filename `release.yml`, environment `pypi_pub`.
2. Register the same pending publisher on **TestPyPI** at
   <https://test.pypi.org/manage/account/publishing/>: owner `truthencode`,
   repository `grimblewyre-firetv`, environment `testpypi_pub`.
3. In GitHub, create the `pypi_pub` and `testpypi_pub` environments under repository
   Settings → Environments, and add required reviewers to `pypi_pub` (leave
   `testpypi_pub` without reviewers so dry runs stay unattended).
4. Enable branch protection on `main` (require status checks) and a `v*`
   tag-protection rule.

## Cutting a release

1. Ensure `main` is green (all CI checks pass).
2. Bump the version in `src/firetv_client/__init__.py` (`__version__`).
3. Add the corresponding `[X.Y.Z]` section to `CHANGELOG.md`, moving any
   `[Unreleased]` entries into it.
4. Commit: `chore(release): X.Y.Z`.
5. Open a PR, get review, merge to `main`.
6. Create a signed, annotated tag and push it:

   ```shell
   git checkout main
   git pull --ff-only
   git tag -s -a vX.Y.Z -m "grimblewyre-firetv X.Y.Z"
   git push origin vX.Y.Z
   ```

7. CI builds the distributions, publishes to TestPyPI, and runs the
   validate-from-TestPyPI job automatically.
8. Approve the `pypi_pub` environment deployment to publish to PyPI.
9. Verify <https://pypi.org/project/grimblewyre-firetv/X.Y.Z/>: metadata,
   README rendering, files, and build attestations.
10. Create the GitHub Release (or let the workflow generate it) using the
    CHANGELOG section as notes.

## Post-release

- Bump the `firetv_client` submodule pin in the parent repository and update
  `Plan_Architecture.md`/ADR-07 references.
- When the Home Assistant integration exists, pin the exact version in its
  `manifest.json` `dependencies`.

## Rollback

PyPI does not allow re-uploading or re-using a version number. If a release is
broken, publish a new patch version. Yanking is a last resort and does not
remove the release from installs that recorded the hashes.

## Dry runs

To build the distributions without tagging or publishing, use the
`workflow_dispatch` path on `release.yml` — it builds the sdist/wheel, attests
provenance, and uploads the artifact, but does not publish to TestPyPI or PyPI
(so it never consumes a version number). The full TestPyPI publish path is
exercised only on a real `v*` tag; a durable `.dev`-version dry run is tracked
in issue #14.

Remember that TestPyPI is not durable storage: re-uploading the same version
fails, so never publish the same version twice.
