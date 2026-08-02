# pyvndb

pyvndb is a Python client for the VNDB (Visual Novel Database) **kana** public JSON API at `https://api.vndb.org/kana/`.
Read access needs no API key.
It covers the three core entities (visual novels, characters, and producers) and returns typed dataclasses, external-id converters, and Hugging Face dataset exporters.

## Install

```bash
pip install -e .            # editable, from a checkout
pip install -e .[stealth]   # add curl-cffi for consistent TLS fingerprinting
```

Dependencies: `requests` and `unblock_requests`.
The transport uses the org `CloudflareSession` when available, for consistent TLS behavior across the client family.
It falls back to `curl-cffi`, then to plain `requests`.
The VNDB kana API is open and needs no special bypass, but the transport stack stays the same across all org clients for uniformity.

## Usage

```python
import pyvndb

pyvndb.set_delay(1.0)  # min seconds between requests

# Search
for vn in pyvndb.search_vn("Steins;Gate", results=5):
    print(vn.id, vn.title, vn.year, vn.rating)

# Fetch by id
vn = pyvndb.get_vn("v2002")
character = pyvndb.get_character("c6498")
producer = pyvndb.get_producer("p42")

# Raw filter query (nested-list filter language)
hits = pyvndb.vn.query(
    filters=["and", ["lang", "=", "en"], ["rating", ">=", "80"]],
    sort="rating", reverse=True,
)

# Paginate automatically
for c in pyvndb.characters_of_vn("v2002", max_items=50):
    print(c.id, c.name)

# External ids (canonical vndb_id anchor)
extra = pyvndb.vn_to_extra(vn)

# Dataset export (configs: vn / characters / producers)
pyvndb.export_jsonl(list(pyvndb.iter_vns(filters=["lang", "=", "en"])), "vn.jsonl", "vn")
```

## Entities

| Entity | Endpoint | Module | id prefix |
| --- | --- | --- | --- |
| `VisualNovel` | `/vn` | `pyvndb.vn` | `v` |
| `Character` | `/character` | `pyvndb.character` | `c` |
| `Producer` | `/producer` | `pyvndb.producer` | `p` |

## Docs

See [`docs/`](docs/README.md) for the quickstart, entity field maps, filters, pagination, external ids, and dataset export.
Runnable scripts are in [`examples/`](examples).

## Bulk data

The live API is rate-limited.
For whole-catalog work, VNDB publishes downloadable database dumps at [vndb.org/d14](https://vndb.org/d14).
See [`docs/dataset.md`](docs/dataset.md).

## Tests

```bash
pytest                 # offline, fixture-backed
pytest -m live         # one live smoke test against the API
```

## Related projects

- [unblock_requests](https://github.com/LeMetadatarr/unblock_requests) — the `CloudflareSession` transport pyvndb prefers.
- [anon_requests](https://github.com/LeMetadatarr/anon_requests) — IP-rotating transport, optional `anon` extra.

## License

Apache-2.0.
Database content stays under VNDB's own [ODbL/CC terms](https://vndb.org/d17); this client stores only metadata and image URLs.
See [`PROVENANCE.md`](PROVENANCE.md).
