"""Visual-novel access for the VNDB ``/vn`` endpoint."""
from __future__ import annotations

from typing import Iterator, Optional

from pyvndb import _query
from pyvndb.models import NotFoundError, QueryResult, VisualNovel

#: Default field selection for a rich :class:`VisualNovel`.
DEFAULT_FIELDS = (
    "id,title,alttitle,titles.lang,titles.title,titles.official,aliases,olang,"
    "released,devstatus,languages,platforms,length,length_minutes,rating,"
    "votecount,description,image.url,tags.id,tags.name,tags.rating,tags.spoiler,"
    "developers.id,developers.name"
)


def search(
    query: str,
    results: int = 10,
    page: int = 1,
    fields: str = DEFAULT_FIELDS,
    sort: str = "searchrank",
    reverse: bool = False,
    count: bool = False,
) -> QueryResult:
    """Search visual novels by free-text term.

    Returns a :class:`~pyvndb.models.QueryResult` of
    :class:`~pyvndb.models.VisualNovel`.
    ``count=True`` asks VNDB for the total number of matches.
    """
    body = _query.build_body(
        filters=_query.search_filter(query), fields=fields,
        results=results, page=page, sort=sort, reverse=reverse,
        **({"count": True} if count else {}),
    )
    return _query.run("vn", body, VisualNovel.from_api)


def query(
    filters: Optional[list] = None,
    results: int = 10,
    page: int = 1,
    fields: str = DEFAULT_FIELDS,
    sort: Optional[str] = None,
    reverse: bool = False,
    **extra,
) -> QueryResult:
    """Run an arbitrary ``/vn`` filter query."""
    body = _query.build_body(
        filters=filters, fields=fields, results=results,
        page=page, sort=sort, reverse=reverse, **extra,
    )
    return _query.run("vn", body, VisualNovel.from_api)


def get_vn(vn_id: str, fields: str = DEFAULT_FIELDS) -> VisualNovel:
    """Fetch a single visual novel by id (e.g. ``v2002``).

    Raises:
        RuntimeError: when no VN matches the id.
    """
    result = query(filters=_query.id_filter(vn_id), fields=fields, results=1)
    if not result.results:
        raise NotFoundError(f"Visual novel not found: {vn_id!r}")
    return result.results[0]


def find_vn(vn_id: str, fields: str = DEFAULT_FIELDS) -> Optional[VisualNovel]:
    """Like :func:`get_vn` but returns ``None`` instead of raising."""
    try:
        return get_vn(vn_id, fields=fields)
    except NotFoundError:
        return None


def iter_vns(
    filters: Optional[list] = None,
    fields: str = DEFAULT_FIELDS,
    per_page: int = _query.MAX_RESULTS,
    sort: Optional[str] = None,
    reverse: bool = False,
    max_items: int = 0,
) -> Iterator[VisualNovel]:
    """Iterate over every visual novel matching *filters* across pages."""
    return _query.iterate(
        "vn", VisualNovel.from_api, filters, fields,
        per_page=per_page, sort=sort, reverse=reverse, max_items=max_items,
    )
