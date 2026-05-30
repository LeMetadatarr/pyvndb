# Quickstart

pyvndb is a Python client for the VNDB (Visual Novel Database) **kana** public
JSON API at `https://api.vndb.org/kana/`. No API key is needed for read access.

## Install

```bash
pip install -e .            # editable, from a checkout
pip install -e .[stealth]   # add curl-cffi for consistent TLS fingerprinting
```

Dependencies: `requests` and `unblock_requests` (the org HTTP transport). The
transport uses `CloudflareSession` when available for consistent TLS behaviour
across the org client family; otherwise falls back to `curl-cffi`, then plain
`requests`. The VNDB kana API is open and requires no special bypass.

## First queries

```python
import pyvndb

pyvndb.set_delay(1.0)   # be polite; min seconds between requests

# Search
result = pyvndb.search_vn("Steins;Gate", results=5)
for vn in result:
    print(vn.id, vn.title, vn.year, vn.rating)

# Fetch by id
vn = pyvndb.get_vn("v2002")
character = pyvndb.get_character("c6498")
producer = pyvndb.get_producer("p42")
```

## The result envelope

Every query returns a `QueryResult` wrapping the kana
`{"results": [...], "more": bool, "count": int}` envelope:

```python
result = pyvndb.search_vn("fate", results=10)
len(result)        # number of records on this page
result.more        # True if further pages exist
result.count       # total matches (when requested with count=True)
for vn in result:  # iterate the parsed VisualNovel records
    ...
```

`find_vn` / `find_character` / `find_producer` return `None` instead of raising
when an id has no match; `get_*` raise `RuntimeError`.

## Three entities, three endpoints

| Entity | Endpoint | Module | id prefix |
| --- | --- | --- | --- |
| `VisualNovel` | `/vn` | `pyvndb.vn` | `v` |
| `Character` | `/character` | `pyvndb.character` | `c` |
| `Producer` | `/producer` | `pyvndb.producer` | `p` |
