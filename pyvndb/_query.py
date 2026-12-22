"""Shared query plumbing for the VNDB kana endpoints.

VNDB filters are nested JSON arrays. A simple predicate is
``[field, op, value]`` (e.g. ``["search", "=", "Steins;Gate"]``); compound
filters use ``["and", f1, f2, ...]`` / ``["or", ...]``. This module builds the
query body, paginates, and parses the result envelope into models.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Iterator, List, Optional

from pyvndb import transport
from pyvndb.models import QueryResult

#: Maximum ``results`` per page accepted by the kana API.
MAX_RESULTS = 100


def build_body(
    filters: Optional[list] = None,
    fields: str = "id",
    results: int = 10,
    page: int = 1,
    sort: Optional[str] = None,
    reverse: bool = False,
    **extra: Any,
) -> Dict[str, Any]:
    """Assemble a kana query body.

    Args:
        filters: A VNDB filter expression (nested list), or ``None``.
        fields: Comma-separated field selection (dotted for nested fields).
        results: Page size (1..100).
        page: 1-based page number.
        sort: Sort field (endpoint-specific, e.g. ``rating``).
        reverse: Descending sort when ``True``.
        **extra: Any further body keys (e.g. ``count``).
    """
    body: Dict[str, Any] = {
        "fields": fields,
        "results": min(max(int(results), 1), MAX_RESULTS),
        "page": max(int(page), 1),
    }
    if filters is not None:
        body["filters"] = filters
    if sort:
        body["sort"] = sort
    if reverse:
        body["reverse"] = True
    body.update(extra)
    return body


def run(endpoint: str, body: Dict[str, Any], parse: Callable[[dict], Any]) -> QueryResult:
    """POST *body* to *endpoint* and parse the envelope into a QueryResult.

    Raises:
        ValueError: when the answer is not the kana envelope, so that an error
            page or a changed API is never read as "no result".
    """
    raw = transport.post_query(endpoint, body)
    records = raw.get("results") if isinstance(raw, dict) else None
    if (not isinstance(records, list) or not isinstance(raw.get("more"), bool)
            or not all(isinstance(r, dict) and r.get("id") for r in records)
            or (body.get("count") and not isinstance(raw.get("count"), int))):
        raise ValueError(f"/{endpoint}: not a kana result: {raw!r:.200}")
    return QueryResult(
        results=[parse(r) for r in records],
        more=raw["more"],
        count=raw.get("count"),
    )


def iterate(
    endpoint: str,
    parse: Callable[[dict], Any],
    filters: Optional[list],
    fields: str,
    per_page: int = MAX_RESULTS,
    sort: Optional[str] = None,
    reverse: bool = False,
    max_items: int = 0,
) -> Iterator[Any]:
    """Yield every record across pages, following the ``more`` flag.

    Args:
        max_items: Stop after yielding this many records (``0`` = no limit).
    """
    page = 1
    yielded = 0
    while True:
        body = build_body(
            filters=filters, fields=fields, results=per_page,
            page=page, sort=sort, reverse=reverse,
        )
        result = run(endpoint, body, parse)
        if not result.results:
            break
        for item in result.results:
            yield item
            yielded += 1
            if max_items and yielded >= max_items:
                return
        if not result.more:
            break
        page += 1


def search_filter(term: str) -> List[Any]:
    """Build a ``["search", "=", term]`` predicate."""
    return ["search", "=", term]


def id_filter(entity_id: str) -> List[Any]:
    """Build an ``["id", "=", entity_id]`` predicate."""
    return ["id", "=", entity_id]
