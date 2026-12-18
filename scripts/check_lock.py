#!/usr/bin/env python3
"""Compare a freshly compiled pylock.toml against the committed one.

Run after ``uv pip compile ... -o pylock.toml.fresh pyproject.toml`` (see the
`lock-drift` job in `.github/workflows/ci.yml`). Both files are parsed and the
resulting TOML structures compared, so formatting differences (e.g. applied by
taplo) do not count as drift.
"""

import sys
import tomllib
from pathlib import Path

FRESH_LOCK = Path("pylock.toml.fresh")
COMMITTED_LOCK = Path("pylock.toml")


def load(path: Path) -> dict:
    """Parse a TOML lockfile into a plain data structure."""
    with path.open("rb") as fh:
        return tomllib.load(fh)


def main() -> int:
    fresh = load(FRESH_LOCK)
    committed = load(COMMITTED_LOCK)
    if fresh != committed:
        print(
            "error: pylock.toml is out of date; regenerate it with the README command",
            file=sys.stderr,
        )
        return 1

    print("pylock.toml is current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
