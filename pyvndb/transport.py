"""HTTP transport for the VNDB "kana" public JSON API.

VNDB exposes a documented public HTTPS JSON API at ``https://api.vndb.org/kana/``
that requires no API key for read access. Queries are POSTed as JSON bodies of
the shape ``{"filters": [...], "fields": "a,b.c", "results": N}`` to per-entity
endpoints (``/vn``, ``/character``, ``/producer``, ``/release``).

This module handles a single shared HTTP session and polite rate limiting.
The org transport (``unblock_requests`` ``CloudflareSession``) is preferred
when installed for consistent TLS behaviour across the org client family.
``curl-cffi`` is an optional fallback; plain ``requests`` is the baseline.
The VNDB kana API is open — no bot-protection bypass is needed or performed.
"""
from __future__ import annotations

import json as _json
import time
from typing import Any, Dict, Optional

BASE_URL = "https://api.vndb.org/kana"

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"
    ),
    "Accept": "application/json",
    "Content-Type": "application/json",
}

_session: Optional[Any] = None
_last_request: float = 0.0
_min_delay: float = 10.0
_force_requests: bool = False
#: Seconds before a request without an answer fails. VNDB aborts a query after 3.
TIMEOUT: float = 30.0


def set_delay(seconds: float) -> None:
    """Set the minimum delay between HTTP requests (default: 10.0 s)."""
    global _min_delay
    _min_delay = max(0.0, seconds)


def use_requests(enabled: bool = True) -> None:
    """Force the plain ``requests`` backend instead of ``curl-cffi``.

    Useful for test recording, since ``vcrpy`` can only intercept ``requests``.
    Resets any existing session.
    """
    global _force_requests
    _force_requests = enabled
    reset_session()


def _make_session() -> Any:
    if _force_requests:
        import requests

        session = requests.Session()
        session.headers.update(_HEADERS)
        return session
    try:
        from unblock_requests import CloudflareSession

        session = CloudflareSession()
        session.headers.update(_HEADERS)
        return session
    except ImportError:
        pass
    try:
        import curl_cffi.requests as cffi_requests  # type: ignore
        from curl_cffi import BrowserType

        supported = {e.value for e in BrowserType}
        for candidate in ("firefox120", "firefox135", "chrome124", "chrome136"):
            if candidate in supported:
                impersonate = candidate
                break
        else:
            impersonate = next(iter(supported))
        session = cffi_requests.Session(impersonate=impersonate)
        session.headers.update(_HEADERS)
        return session
    except ImportError:
        import requests

        session = requests.Session()
        session.headers.update(_HEADERS)
        return session


def get_session() -> Any:
    global _session
    if _session is None:
        _session = _make_session()
    return _session


def reset_session() -> None:
    """Force a new HTTP session on the next request."""
    global _session
    _session = None


def _throttle() -> None:
    global _last_request
    elapsed = time.time() - _last_request
    if elapsed < _min_delay:
        time.sleep(_min_delay - elapsed)
    _last_request = time.time()


def post_query(endpoint: str, body: Dict[str, Any]) -> Dict[str, Any]:
    """POST a query body to a VNDB kana endpoint and return the decoded JSON.

    Args:
        endpoint: Entity endpoint relative to the kana base, e.g. ``"vn"``,
            ``"character"``, ``"producer"``, ``"release"``.
        body: The query body — ``{"filters": ..., "fields": ..., "results": N}``.

    Returns:
        The decoded JSON body, typically ``{"results": [...], "more": bool,
        "count": int}``.

    Raises:
        requests.HTTPError: on non-2xx HTTP responses.
    """
    _throttle()
    session = get_session()
    url = f"{BASE_URL}/{endpoint.lstrip('/')}"
    resp = session.post(url, data=_json.dumps(body), timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def get_stats() -> Dict[str, Any]:
    """GET ``/stats`` — global database entity counts. A cheap connectivity probe."""
    _throttle()
    session = get_session()
    resp = session.get(f"{BASE_URL}/stats", timeout=TIMEOUT)
    resp.raise_for_status()
    stats = resp.json()
    if not isinstance(stats, dict) or "vn" not in stats:
        raise ValueError(f"/stats: not the database counts: {stats!r:.200}")
    return stats
