#!/usr/bin/env python3
"""Release consistency checks for the grimblewyre-firetv package.

Run on a tag push to verify that the tag, the package version, and the
CHANGELOG agree before a distribution is published. Exits 0 when HEAD is not
an exact tag (normal for pull requests and `main` pushes).
"""

import ast
import re
import subprocess
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INIT_FILE = REPO_ROOT / "src" / "firetv_client" / "__init__.py"
PYPROJECT_FILE = REPO_ROOT / "pyproject.toml"
CHANGELOG_FILE = REPO_ROOT / "CHANGELOG.md"

TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


def get_git_tag() -> str | None:
    """Return the exact tag name when HEAD points at one, else None."""
    result = subprocess.run(
        ["git", "describe", "--tags", "--exact-match"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    tag = result.stdout.strip()
    return tag or None


def package_version() -> str:
    """Read ``__version__`` from the package init without importing it."""
    tree = ast.parse(INIT_FILE.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "__version__":
                    return ast.literal_eval(node.value)
    raise SystemExit(
        f"No __version__ assignment found in {INIT_FILE.relative_to(REPO_ROOT)}"
    )


def fail(message: str) -> int:
    print(f"release-check: FAIL: {message}", file=sys.stderr)
    return 1


def main() -> int:
    tag = get_git_tag()
    if tag is None:
        print("release-check: SKIP (HEAD is not an exact tag)")
        return 0

    match = TAG_RE.match(tag)
    if match is None:
        return fail(f"tag {tag!r} does not match vMAJOR.MINOR.PATCH")

    version = package_version()
    expected = f"{int(match.group(1))}.{int(match.group(2))}.{int(match.group(3))}"
    if version != expected:
        return fail(f"tag {tag} does not match package version {version}")

    project = tomllib.loads(PYPROJECT_FILE.read_text(encoding="utf-8")).get(
        "project", {}
    )
    if "version" in project:
        return fail(
            "pyproject.toml must use dynamic versioning (no static [project] version)"
        )

    changelog = CHANGELOG_FILE.read_text(encoding="utf-8")
    if f"## [{expected}]" not in changelog:
        return fail(f"CHANGELOG.md has no heading for [{expected}]")

    print(f"release-check: OK (tag={tag}, version={version})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
