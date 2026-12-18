# GrimbleWyre Fire TV Client

[![CI](https://github.com/truthencode/grimblewyre-firetv/actions/workflows/ci.yml/badge.svg)](https://github.com/truthencode/grimblewyre-firetv/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/grimblewyre-firetv.svg)](https://pypi.org/project/grimblewyre-firetv/)
[![Python versions](https://img.shields.io/pypi/pyversions/grimblewyre-firetv.svg)](https://pypi.org/project/grimblewyre-firetv/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/truthencode/grimblewyre-firetv/blob/main/LICENSE)

An asynchronous Python client for the community-documented local Fire TV remote API. This package is framework-agnostic and does not depend on Home Assistant.

> **Development status:** `0.1.0`. Early development: pairing, discovery, and the complete library contract are not implemented yet.

## Installation

Install from [PyPI](https://pypi.org/project/grimblewyre-firetv/):

```shell
pip install grimblewyre-firetv
```

The distribution is named `grimblewyre-firetv`; its Python import is `firetv_client`:

```python
from firetv_client import FireTV
```

## Features

- Send navigation and media commands.
- Launch apps and send text input.
- Wake a device using DIAL.
- Use an existing pairing token; pairing itself is not implemented yet.

The protocol is community-documented and may change with device firmware. Volume behavior, sleep, and wake can vary by device and network. The client verifies TLS by default; configure a narrowly scoped SSL context if a device requires a self-signed certificate. Do not disable TLS verification globally.

## Development environments

The package requires Python 3.14 or newer. Each workflow installs the project and its test dependencies into an isolated environment.

### `venv` and pip

From the repository root:

```shell
python3.14 -m venv .venv
source .venv/bin/activate
# Windows PowerShell: py -3.14 -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

### uv

The checked-in [`pylock.toml`](https://github.com/truthencode/grimblewyre-firetv/blob/main/pylock.toml) pins runtime and test dependencies for a reproducible install.

```shell
uv venv --python 3.14
source .venv/bin/activate
uv pip sync --preview-features pylock pylock.toml
uv pip install --no-deps -e .
```

Regenerate the universal lock after changing dependencies with:

```shell
uv pip compile --upgrade --universal --python-version 3.14 --extra test --generate-hashes --no-header --format pylock.toml -o pylock.toml pyproject.toml
```

`--upgrade` forces a full re-resolution; without it, `uv pip compile` preserves the
versions already pinned in an existing `pylock.toml`, so newly released transitive
dependencies (such as `multidict`) would not be picked up.

`pylock.toml` pins dependencies with sha256 hashes and they all resolve to prebuilt wheels, so
`uv pip sync` installs no third-party source distribution; the editable `-e .` step builds only
this package's own declarative configuration. The containerized check marks SonarQube's security
hotspot on the `uv pip sync` line as reviewed for these reasons (see
[`containers/run-manager-tests.sh`](https://github.com/truthencode/grimblewyre-firetv/blob/main/containers/run-manager-tests.sh)).

### Poetry

```shell
poetry env use 3.14
poetry install --extras test
```

`poetry install` builds this package from source using its `setuptools.build_meta` backend
(see `[build-system]` in [`pyproject.toml`](https://github.com/truthencode/grimblewyre-firetv/blob/main/pyproject.toml)). The build is fully declarative —
there is no `setup.py` — so no custom setup scripts run, and the only code executed is this
repository's own build configuration. Runtime and test dependencies (aiohttp, pytest, and
friends) all publish prebuilt wheels, so no third-party setup scripts are executed either.
The containerized check marks SonarQube's security hotspot on the `poetry install` line as
reviewed for these reasons (see [`containers/run-manager-tests.sh`](https://github.com/truthencode/grimblewyre-firetv/blob/main/containers/run-manager-tests.sh)).

### Conda or Mamba

```shell
conda create --name grimblewyre-firetv python=3.14 pip
conda activate grimblewyre-firetv
python -m pip install -e ".[test]"
```

Use `mamba` in place of `conda` for environment creation if preferred.

### Containerized manager checks with Podman or Docker

Both engines can try each manager without installing it on the host, using the same [`containers/Containerfile`](https://github.com/truthencode/grimblewyre-firetv/blob/main/containers/Containerfile) and the same flags. From the repository root, build the selected manager image:

```shell
# Podman
podman build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
podman build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
podman build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
podman build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .

# Docker
docker build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
docker build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
docker build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
docker build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .
```

Run one image at a time; it copies the checkout into the container, creates the manager's environment, installs the package and test extra, and runs pytest (a session fixture starts the mock Fire TV automatically). Each image runs as a non-root user, so the read-only bind mount only needs to be world-readable:

```shell
# Podman
podman run --rm --volume "$PWD:/workspace:ro,Z" grimblewyre-firetv-test:uv

# Docker
docker run --rm --volume "$PWD:/workspace:ro,Z" grimblewyre-firetv-test:uv
```

Replace `uv` with `pip`, `poetry`, or `conda` to select another image. Omit `,Z` if SELinux relabeling is not needed on your platform (both engines accept it). A few Docker-specific notes:

- Docker needs a running daemon; on Linux your user must be in the `docker` group or prefix the commands with `sudo`.
- The `-f containers/Containerfile` argument is required because the build file is not named `Dockerfile`.
- Docker's default builder (BuildKit) builds only the stages your `--target` depends on. The legacy builder (`DOCKER_BUILDKIT=0`) builds every preceding stage, so `--target conda` would also build `pip`, `uv`, and `poetry`.
- On Docker Desktop, bind mounts attach to the daemon's VM, so the repository path must be shared under Settings → Resources → File Sharing. On Windows PowerShell use `--volume "${PWD}:/workspace:ro"`, and in `cmd` use `%cd%`.
- A root [`.dockerignore`](https://github.com/truthencode/grimblewyre-firetv/blob/main/.dockerignore) keeps the Docker build context small; Podman honors it as well.

See [`containers/README.md`](https://github.com/truthencode/grimblewyre-firetv/blob/main/containers/README.md) for details.

## Usage

```python
async def send_home():
    from firetv_client import FireTV

    tv = FireTV({"ip": "192.168.1.50", "token": "paired-token"})
    await tv.key("home")
```

`FireTV` expects a hostname or IP address and an existing token for authenticated commands. See the [GrimbleWyre architecture plan](https://github.com/truthencode/grimblewyre/blob/main/docs/Plan_Architecture.md) for the wider project design and limitations.

## Tests

Run the suite from the repository root in the project environment:

```shell
python -m pytest
```

A session fixture in [`tests/conftest.py`](https://github.com/truthencode/grimblewyre-firetv/blob/main/tests/conftest.py) starts the mock Fire TV automatically, so no separate process is needed. The integration-style tests use the mock HTTPS endpoint on `127.0.0.1:18080` and the mock DIAL endpoint on `127.0.0.1:8009`.

## Versioning and releases

This project follows [SemVer](https://semver.org/) with pre-1.0 conventions documented in [`CHANGELOG.md`](https://github.com/truthencode/grimblewyre-firetv/blob/main/CHANGELOG.md). Releases are published to PyPI from signed `v*` tags on `main`; see [`docs/Plan_PyPI_Release_Flow.md`](https://github.com/truthencode/grimblewyre-firetv/blob/main/docs/Plan_PyPI_Release_Flow.md) and [`docs/RELEASE.md`](https://github.com/truthencode/grimblewyre-firetv/blob/main/docs/RELEASE.md) for the full workflow.

## License and provenance

Licensed under the MIT License; see [LICENSE](https://github.com/truthencode/grimblewyre-firetv/blob/main/LICENSE). The client is a separate asynchronous implementation and does not copy the `firetv-remote` proof-of-concept. The Fire TV protocol is community-documented; see [ADR-05](https://github.com/truthencode/grimblewyre/blob/main/docs/ADR_05_provenance.md) for protocol and prior-art references.

## Project

- [GrimbleWyre parent repository](https://github.com/truthencode/grimblewyre)
- [Issues](https://github.com/truthencode/grimblewyre-firetv/issues)
