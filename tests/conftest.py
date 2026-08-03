"""Shared fixtures for pyvndb tests — loaded from saved real VNDB responses."""
from __future__ import annotations

import json
import os

import pytest

_FIX = os.path.join(os.path.dirname(__file__), "fixtures")


def _load(name: str) -> dict:
    with open(os.path.join(_FIX, name), encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture
def vn_record() -> dict:
    """Real ``/vn`` result dict for ``v2002`` (STEINS;GATE)."""
    return _load("vn_v2002.json")["results"][0]


@pytest.fixture
def vn_envelope() -> dict:
    """Real ``/vn`` response envelope for ``v2002``."""
    return _load("vn_v2002.json")


@pytest.fixture
def character_record() -> dict:
    """Real ``/character`` result dict for ``c6498`` (Okabe Rintarou)."""
    return _load("character_c6498.json")["results"][0]


@pytest.fixture
def producer_record() -> dict:
    """Real ``/producer`` result dict for ``p42`` (NITRO PLUS)."""
    return _load("producer_p42.json")["results"][0]


@pytest.fixture
def character_envelope() -> dict:
    """Real ``/character`` response envelope for ``c6498``."""
    return _load("character_c6498.json")


@pytest.fixture
def producer_envelope() -> dict:
    """Real ``/producer`` response envelope for ``p42``."""
    return _load("producer_p42.json")
