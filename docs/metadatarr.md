# metadatarr integration

VNDB is the **canonical visual-novel id source** for the metadatarr resolution
graph. Every entity carries a stable prefixed id; `pyvndb.ids` converts models
into flat `ExternalIds.extra` dicts whose canonical anchor key is `vndb_id`.

```python
import pyvndb

vn = pyvndb.get_vn("v2002")
extra = pyvndb.vn_to_extra(vn)
# {'vndb_id': 'v2002', 'vndb_url': 'https://vndb.org/v2002',
#  'vndb_title': 'STEINS;GATE', 'vndb_rating': '90.2',
#  'vndb_developers': '["NITRO PLUS", ...]', 'vndb_tags': '[...]', ...}
```

## Canonical anchor

`vndb_id` is the canonical anchor for **all three** entity kinds — the id is
self-describing via its prefix (`v`/`c`/`p`), so a single key namespaces cleanly.
`pyvndb.id_kind("c6498") == "character"` recovers the kind, and
`pyvndb.id_from_url("https://vndb.org/v2002")` recovers the id from any page URL.

## Converters

| Function | Anchor | Extra keys |
| --- | --- | --- |
| `vn_to_extra` | `vndb_id` | title, alttitle, olang, released, rating, votecount, length, languages, platforms, developers, tags, image |
| `character_to_extra` | `vndb_id` | name, original, sex, traits, image |
| `producer_to_extra` | `vndb_id` | name, original, lang, type |

List-valued keys (`vndb_developers`, `vndb_tags`, `vndb_traits`,
`vndb_languages`, `vndb_platforms`) are JSON-encoded strings so the `extra` dict
stays flat `str → str`. Numeric values are stringified. Keys are emitted only
when populated, except the always-present `vndb_id` / `vndb_url`.
