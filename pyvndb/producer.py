"""Producer access for the VNDB ``/producer`` endpoint."""
from __future__ import annotations

from typing import Iterator, Optional

from pyvndb import _query
from pyvndb.models import NotFoundError, Producer, QueryResult

#: Default field selection for a rich :class:`Producer`.
DEFAULT_FIELDS = "id,name,original,aliases,lang,type,description"


def search(
    query: str,
    results: int = 10,
    page: int = 1,
    fields: str = DEFAULT_FIELDS,
    sort: str = "searchrank",
    reverse: bool = False,
    count: bool = False,
) -> QueryResult:
    """Search producers by free-text term.

    Returns a :class:`~pyvndb.models.QueryResult` of
    :class:`~pyvndb.models.Producer`.
    ``count=True`` asks VNDB for the total number of matches.
    """
    body = _query.build_body(
        filters=_query.search_filter(query), fields=fields,
        results=results, page=page, sort=sort, reverse=reverse,
        **({"count": True} if count else {}),
    )
    return _query.run("producer", body, Producer.from_api)


def query(
    filters: Optional[list] = None,
    results: int = 10,
    page: int = 1,
    fields: str = DEFAULT_FIELDS,
    sort: Optional[str] = None,
    reverse: bool = False,
    **extra,
) -> QueryResult:
    """Run an arbitrary ``/producer`` filter query."""
    body = _query.build_body(
        filters=filters, fields=fields, results=results,
        page=page, sort=sort, reverse=reverse, **extra,
    )
    return _query.run("producer", body, Producer.from_api)


def get_producer(prod_id: str, fields: str = DEFAULT_FIELDS) -> Producer:
    """Fetch a single producer by id (e.g. ``p42``).

    Raises:
        RuntimeError: when no producer matches the id.
    """
    result = query(filters=_query.id_filter(prod_id), fields=fields, results=1)
    if not result.results:
        raise NotFoundError(f"Producer not found: {prod_id!r}")
    return result.results[0]


def find_producer(prod_id: str, fields: str = DEFAULT_FIELDS) -> Optional[Producer]:
    """Like :func:`get_producer` but returns ``None`` instead of raising."""
    try:
        return get_producer(prod_id, fields=fields)
    except NotFoundError:
        return None


def iter_producers(
    filters: Optional[list] = None,
    fields: str = DEFAULT_FIELDS,
    per_page: int = _query.MAX_RESULTS,
    sort: Optional[str] = None,
    reverse: bool = False,
    max_items: int = 0,
) -> Iterator[Producer]:
    """Iterate over every producer matching *filters* across pages."""
    return _query.iterate(
        "producer", Producer.from_api, filters, fields,
        per_page=per_page, sort=sort, reverse=reverse, max_items=max_items,
    )
