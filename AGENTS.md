# AGENTS — pyvndb

Python client for the VNDB kana JSON API (Visual Novel Database). A JSON-API
client, not an HTML scraper.

## Layout

- `pyvndb/transport.py` — HTTP session (`unblock_requests` → `curl-cffi` →
  `requests`), throttling, `post_query` (POST JSON body) and `get_stats`.
- `pyvndb/_clean.py` — `clean_str`, `clean_or_none`, `strip_bbcode` (VNDB
  BBCode dialect), `to_int`, `to_float`, `dedupe`.
- `pyvndb/_query.py` — shared query plumbing: `build_body`, `run`, `iterate`,
  and the `search_filter` / `id_filter` predicate builders.
- `pyvndb/models.py` — `VisualNovel`, `Character`, `Producer`, the `QueryResult`
  envelope, and sub-models `Title`, `Tag`, `Trait`, `VNRef`, `ProducerRef`.
- `pyvndb/vn.py`, `character.py`, `producer.py` — per-endpoint access
  (`search`, `query`, `get_*`, `find_*`, `iter_*`; plus `characters_of_vn`).
- `pyvndb/ids.py` — `ExternalIds.extra` converters (`vn_to_extra`,
  `character_to_extra`, `producer_to_extra`) and `id_from_url` / `id_kind`.
- `pyvndb/dataset.py` — three configs (`vn`, `characters`, `producers`),
  `export_jsonl` / `export_csv` / `to_row`.

## The kana API

- Endpoints: `POST /vn`, `/character`, `/producer` (also `/release`, `/staff`).
- Body: `{"filters": [...], "fields": "a,b.c", "results": N, "page": M}`.
  Filters are nested lists: `[field, op, value]`, compounded with `["and", ...]`
  / `["or", ...]`; cross-entity refs nest a filter as the value.
- Response envelope: `{"results": [...], "more": bool, "count": int}`.
- No API key for read access. Rate limit ~200 req / 5 min — keep `set_delay`.

## Canonical ids

`vndb_id` is the canonical anchor for **all three** entity kinds; the id prefix
(`v`/`c`/`p`) is self-describing (`id_kind`). Always emit `vndb_id` when known.

## Conventions

- Commit identity: `JarbasAi <jarbasai@mailfence.com>`.
- Branches: `dev` (default) and `master`. Never `main`.
- Never edit `version.py`; versions bump from conventional-commit prefixes.
- Metadata only — never download or store media; rows carry image URLs.
- Field mappings are **verified live**; fixtures are real API responses.

## Tests

```bash
pytest          # offline, fixture-backed
pytest -m live  # single live smoke test
```
