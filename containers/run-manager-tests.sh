#!/bin/sh
set -eu

WORKTREE=/tmp/grimblewyre-firetv
ENV_PREFIX=/tmp/grimblewyre-firetv-env

mkdir -p "$WORKTREE"
cp -a /workspace/pyproject.toml /workspace/pylock.toml /workspace/README.md /workspace/LICENSE "$WORKTREE/"
cp -a /workspace/src /workspace/tests "$WORKTREE/"
cd "$WORKTREE"

case "$ENV_MANAGER" in
    venv)
        python -m venv "$ENV_PREFIX"
        PYTHON="$ENV_PREFIX/bin/python"
        "$PYTHON" -m pip install -e ".[test]" # NOSONAR: builds only this repo's own source; deps install from wheels
        ;;
    uv)
        uv venv "$ENV_PREFIX" --python 3.12
        PYTHON="$ENV_PREFIX/bin/python"
        uv pip sync --preview-features pylock --python "$PYTHON" pylock.toml # NOSONAR: hash-pinned deps resolve to wheels; no source builds
        uv pip install --python "$PYTHON" --no-deps -e . # NOSONAR: builds only this repo's own source; deps install from wheels
        ;;
    poetry)
        export POETRY_VIRTUALENVS_PATH=/tmp/poetry-venvs
        poetry env use "$(command -v python)"
        poetry install --extras test --no-interaction --no-ansi # NOSONAR: builds only this repo's own source; deps install from wheels
        PYTHON="$(poetry env info --executable)"
        ;;
    conda)
        micromamba create --yes --prefix "$ENV_PREFIX" python=3.12 pip openssl
        export PATH="$ENV_PREFIX/bin:$PATH"
        PYTHON="$ENV_PREFIX/bin/python"
        "$PYTHON" -m pip install -e ".[test]" # NOSONAR: builds only this repo's own source; deps install from wheels
        ;;
    *)
        printf 'Unsupported environment manager: %s\n' "$ENV_MANAGER" >&2
        exit 2
        ;;
esac

"$PYTHON" -c '
from pathlib import Path
import firetv_client

expected = Path.cwd() / "src" / "firetv_client"
actual = Path(firetv_client.__file__).resolve().parent
if actual != expected.resolve():
    raise SystemExit(f"Imported package from {actual}, expected {expected}")
print(f"Imported firetv_client from {actual}")
'

"$PYTHON" tests/mock_firetv_simple.py >/tmp/grimblewyre-firetv-mock.log 2>&1 &
MOCK_PID=$!
trap 'kill "$MOCK_PID" 2>/dev/null || true' EXIT

"$PYTHON" -c '
import socket
import time

ports = (18080, 8009)
for _ in range(30):
    try:
        for port in ports:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                pass
        break
    except OSError:
        time.sleep(1)
else:
    from pathlib import Path

    print(Path("/tmp/grimblewyre-firetv-mock.log").read_text(encoding="utf-8"))
    raise SystemExit("Mock Fire TV did not start")
'

"$PYTHON" -m pytest
