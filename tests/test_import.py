"""Smoke tests for the public package surface."""

import firetv_client
from firetv_client import FireTV


def test_import_firetv():
    assert FireTV is not None
    assert callable(FireTV)


def test_version_present():
    assert isinstance(firetv_client.__version__, str)
    assert firetv_client.__version__
