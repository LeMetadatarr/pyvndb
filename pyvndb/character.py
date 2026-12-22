"""Character access for the VNDB ``/character`` endpoint."""
from __future__ import annotations

from typing import Iterator, Optional

from pyvndb import _query
from pyvndb.models import NotFoundError, Character, QueryResult

#: Default field selection for a rich :class:`Character`.
DEFAULT_FIELDS = (
    "id,name,original,aliases,description,sex,blood_type,height,weight,bust,"
    "waist,hips,cup,age,birthday,image.url,vns.id,vns.title,vns.role,"
    "traits.id,traits.name,traits.spoiler"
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
    """Search characters by free-text term.

    Returns a :class:`~pyvndb.models.QueryResult` of
    :class:`~pyvndb.models.Character`.
    ``count=True`` asks VNDB for the total number of matches.
    """
    body = _query.build_body(
        filters=_query.search_filter(query), fields=fields,
        results=results, page=page, sort=sort, reverse=reverse,
        **({"count": True} if count else {}),
    )
    return _query.run("character", body, Character.from_api)


def query(
    filters: Optional[list] = None,
    results: int = 10,
    page: int = 1,
    fields: str = DEFAULT_FIELDS,
    sort: Optional[str] = None,
    reverse: bool = False,
    **extra,
) -> QueryResult:
    """Run an arbitrary ``/character`` filter query."""
    body = _query.build_body(
        filters=filters, fields=fields, results=results,
        page=page, sort=sort, reverse=reverse, **extra,
    )
    return _query.run("character", body, Character.from_api)


def get_character(char_id: str, fields: str = DEFAULT_FIELDS) -> Character:
    """Fetch a single character by id (e.g. ``c597``).

    Raises:
        RuntimeError: when no character matches the id.
    """
    result = query(filters=_query.id_filter(char_id), fields=fields, results=1)
    if not result.results:
        raise NotFoundError(f"Character not found: {char_id!r}")
    return result.results[0]


def find_character(char_id: str, fields: str = DEFAULT_FIELDS) -> Optional[Character]:
    """Like :func:`get_character` but returns ``None`` instead of raising."""
    try:
        return get_character(char_id, fields=fields)
    except NotFoundError:
        return None


def characters_of_vn(
    vn_id: str,
    fields: str = DEFAULT_FIELDS,
    per_page: int = _query.MAX_RESULTS,
    max_items: int = 0,
) -> Iterator[Character]:
    """Iterate every character that appears in a given visual novel."""
    filters = ["vn", "=", ["id", "=", vn_id]]
    return _query.iterate(
        "character", Character.from_api, filters, fields,
        per_page=per_page, max_items=max_items,
    )


def iter_characters(
    filters: Optional[list] = None,
    fields: str = DEFAULT_FIELDS,
    per_page: int = _query.MAX_RESULTS,
    sort: Optional[str] = None,
    reverse: bool = False,
    max_items: int = 0,
) -> Iterator[Character]:
    """Iterate over every character matching *filters* across pages."""
    return _query.iterate(
        "character", Character.from_api, filters, fields,
        per_page=per_page, sort=sort, reverse=reverse, max_items=max_items,
    )
