# GrimbleWyre Fire TV Client

An asynchronous Python client for the community-documented local Fire TV remote API. This package is framework-agnostic and does not depend on Home Assistant.

> **Development status:** `0.1.0.dev1`. This is an early development package; pairing, discovery, and the complete library contract are not implemented. It has not been released to PyPI.

## Features

- Send navigation and media commands.
- Launch apps and send text input.
- Wake a device using DIAL.
- Use an existing pairing token; pairing itself is not implemented yet.

The protocol is community-documented and may change with device firmware. Volume behavior, sleep, and wake can vary by device and network. The client verifies TLS by default; configure a narrowly scoped SSL context if a device requires a self-signed certificate. Do not disable TLS verification globally.

## Development environments

The package requires Python 3.8 or newer. The examples below use Python 3.12. Each workflow installs the project and its test dependencies into an isolated environment.

### `venv` and pip

From the repository root:

```shell
python3.12 -m venv .venv
source .venv/bin/activate
# Windows PowerShell: py -3.12 -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
```

### uv

The checked-in [`pylock.toml`](pylock.toml) pins runtime and test dependencies for a reproducible install.

```shell
uv venv --python 3.12
source .venv/bin/activate
uv pip sync --preview-features pylock pylock.toml
uv pip install --no-deps -e .
```

Regenerate the universal lock after changing dependencies with:

```shell
uv pip compile --universal --python-version 3.8 --extra test --generate-hashes --no-header --format pylock.toml -o pylock.toml pyproject.toml
```

### Poetry

```shell
poetry env use 3.12
poetry install --extras test
```

### Conda or Mamba

```shell
conda create --name grimblewyre-firetv python=3.12 pip
conda activate grimblewyre-firetv
python -m pip install -e ".[test]"
```

Use `mamba` in place of `conda` for environment creation if preferred.

### Containerized manager checks with Podman

Podman lets you try each manager without installing it on the host. From the repository root, build the selected manager image:

```shell
podman build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
podman build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
podman build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
podman build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .
```

Run one image at a time; it copies the checkout into the container, creates the manager's environment, installs the package and test extra, starts the local mock device, and runs pytest:

```shell
podman run --rm --volume "$PWD:/workspace:ro,Z" grimblewyre-firetv-test:uv
```

Replace `uv` with `pip`, `poetry`, or `conda` to select another image. Omit `,Z` if SELinux relabeling is not needed on your platform. See [containers/README.md](containers/README.md) for details.

## Usage

```python
async def send_home():
    from firetv_client import FireTV

    tv = FireTV({"ip": "192.168.1.50", "token": "paired-token"})
    await tv.key("home")
```

`FireTV` expects a hostname or IP address and an existing token for authenticated commands. See the [GrimbleWyre architecture plan](https://github.com/adarro/grimblewyre/blob/main/docs/Plan_Architecture.md) for the wider project design and limitations.

## Tests

For a manually managed environment, start the local mock device in one terminal:

```shell
python tests/mock_firetv_simple.py
```

Then, from the repository root in another terminal using the same environment, run:

```shell
python -m pytest
```

The current integration-style tests use the mock HTTPS endpoint on `127.0.0.1:18080` and mock DIAL endpoint on `127.0.0.1:8009`.

## License and provenance

Licensed under the MIT License; see [LICENSE](LICENSE). The client is a separate asynchronous implementation and does not copy the `firetv-remote` proof-of-concept. The Fire TV protocol is community-documented; see [ADR-05](https://github.com/adarro/grimblewyre/blob/main/docs/ADR_05_provenance.md) for protocol and prior-art references.

## Project

- [GrimbleWyre parent repository](https://github.com/adarro/grimblewyre)
- [Issues](https://github.com/adarro/grimblewyre-firetv/issues)
