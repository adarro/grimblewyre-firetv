# GrimbleWyre Fire TV Client

An asynchronous Python client for the community-documented local Fire TV remote API. This package is framework-agnostic and does not depend on Home Assistant.

> **Development status:** `0.1.0.dev1`. This is an early development package; pairing, discovery, and the complete library contract are not implemented. It has not been released to PyPI.

## Features

- Send navigation and media commands.
- Launch apps and send text input.
- Wake a device using DIAL.
- Use an existing pairing token; pairing itself is not implemented yet.

The protocol is community-documented and may change with device firmware. Volume behavior, sleep, and wake can vary by device and network. The client verifies TLS by default; configure a narrowly scoped SSL context if a device requires a self-signed certificate. Do not disable TLS verification globally.

## Install for development

From a checkout of this repository:

```shell
python -m pip install -e ".[test]"
```

The package requires Python 3.8 or newer.

## Usage

```python
async def send_home():
    from firetv_client import FireTV

    tv = FireTV({"ip": "192.168.1.50", "token": "paired-token"})
    await tv.key("home")
```

`FireTV` expects a hostname or IP address and an existing token for authenticated commands. See the [GrimbleWyre architecture plan](https://github.com/adarro/grimblewyre/blob/main/docs/Plan_Architecture.md) for the wider project design and limitations.

## Tests

In one terminal, start the local mock device:

```shell
python tests/mock_firetv_simple.py
```

Then, from the repository root in another terminal, run:

```shell
python -m pytest --rootdir=tests --import-mode=importlib tests
```

The current integration-style tests use the mock HTTPS endpoint on `127.0.0.1:18080` and mock DIAL endpoint on `127.0.0.1:8009`.

## License and provenance

Licensed under the MIT License; see [LICENSE](LICENSE). The client is a separate asynchronous implementation and does not copy the `firetv-remote` proof-of-concept. The Fire TV protocol is community-documented; see [ADR-05](https://github.com/adarro/grimblewyre/blob/main/docs/ADR_05_provenance.md) for protocol and prior-art references.

## Project

- [GrimbleWyre parent repository](https://github.com/adarro/grimblewyre)
- [Issues](https://github.com/adarro/grimblewyre-firetv/issues)
