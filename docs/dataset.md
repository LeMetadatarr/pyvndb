# Dataset

VNDB is a heavily-curated visual-novel catalog whose stable prefixed ids make it a natural join key for a Hugging Face publishable VN catalog.
`pyvndb.dataset` flattens parsed records into one row each and writes JSONL / CSV.

**Metadata only**: no media files are fetched or stored. Rows carry text fields and image URLs.

## Three configs

The dataset mirrors the three entities, one config each:

| Config | Source | Row builder |
| --- | --- | --- |
| `vn` | `iter_vns` | `vn_to_row` |
| `characters` | `iter_characters` / `characters_of_vn` | `character_to_row` |
| `producers` | `iter_producers` | `producer_to_row` |

```python
import pyvndb

vns = list(pyvndb.iter_vns(filters=["lang", "=", "en"], max_items=1000))
pyvndb.export_jsonl(vns, "vn.jsonl", "vn")
pyvndb.export_csv(vns, "vn.csv", "vn")

chars = list(pyvndb.iter_characters(filters=["role", "=", "main"], max_items=1000))
pyvndb.export_jsonl(chars, "characters.jsonl", "characters")

prods = list(pyvndb.iter_producers(filters=["type", "=", "co"], max_items=1000))
pyvndb.export_jsonl(prods, "producers.jsonl", "producers")
```

`export_jsonl(items, path, config)` and `export_csv(items, path, config)` both return the row count.
List fields are `|`-joined so CSV stays flat.
JSONL keeps the same string form, so the two outputs are row-identical.

## Columns

- **vn**: `id`, `title`, `alttitle`, `olang`, `released`, `year`, `devstatus`,
  `length`, `length_minutes`, `rating`, `votecount`, `languages`, `platforms`,
  `developers`, `tags`, `image_url`, `url`.
- **characters**: `id`, `name`, `original`, `apparent_sex`, `real_sex`,
  `blood_type`, `height`, `weight`, `bust`, `waist`, `hips`, `cup`, `age`,
  `aliases`, `vns`, `traits`, `image_url`, `url`.
- **producers**: `id`, `name`, `original`, `lang`, `type`, `type_label`,
  `aliases`, `url`.

## Bulk alternative: database dumps

The live API is rate-limited (about 200 requests per 5 minutes).
For a full mirror, VNDB publishes **database dumps** instead: a daily full PostgreSQL dump and lighter per-entity exports (votes, tags, traits) at [vndb.org/d14](https://vndb.org/d14).

Load a dump into Postgres for bulk ingestion, then reuse this module's row builders (`vn_to_row`, `character_to_row`, `producer_to_row`) to reshape records into the same JSONL/CSV layout.
The API client is the right tool for incremental updates and targeted lookups.
The dumps are the right tool for whole-catalog exports.

---
[← External IDs](external_ids.md) · [Home](README.md)
