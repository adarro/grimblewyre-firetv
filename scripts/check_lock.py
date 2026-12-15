#!/usr/bin/env python3
"""Compare two pylock.toml files by parsed content, ignoring formatting.

Formatter tooling (e.g. taplo) may rewrite the layout of the generated lockfile
without changing its dependency set. Parsing both files and comparing the
resulting TOML structures catches real dependency drift while remaining
formatter-agnostic.

Usage: check_lock.py FRESH.toml COMMITTED.toml
"""

import sys
import tomllib
from pathlib import Path


def load(path: str) -> dict:
    """Parse a TOML lockfile into a plain data structure."""
    with Path(path).open("rb") as fh:
        return tomllib.load(fh)


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: check_lock.py FRESH.toml COMMITTED.toml", file=sys.stderr)
        return 2

    fresh = load(sys.argv[1])
    committed = load(sys.argv[2])
    if fresh != committed:
        print(
            "error: pylock.toml is out of date; regenerate it with the (README) command",
            file=sys.stderr,
        )
        return 1

    print("pylock.toml is current")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())