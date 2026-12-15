"""Pytest fixtures that run the mock Fire TV server for the test suite.

The mock server (``mock_firetv_simple.py``) serves the HTTPS remote API on
``127.0.0.1:18080`` and the DIAL wake endpoint on ``127.0.0.1:8009``. It runs
as a subprocess so its event loop is fully independent from the per-test
asyncio loops used by pytest-asyncio.
"""

import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

MOCK_SCRIPT = Path(__file__).parent / "mock_firetv_simple.py"
PORTS = (18080, 8009)


def _wait_for_ports(timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            for port in PORTS:
                with socket.create_connection(("127.0.0.1", port), timeout=1):
                    pass
            return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError("Mock Fire TV server did not become ready in time")


@pytest.fixture(scope="session", autouse=True)
def mock_firetv_server():
    """Start the mock Fire TV server as a subprocess for the whole session."""
    proc = subprocess.Popen(
        [sys.executable, str(MOCK_SCRIPT)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_for_ports()
        yield
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
