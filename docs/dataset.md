# Export
<!-- agent-hint
covers: JSONL and CSV export and identifier dictionaries
source: pyvndb/dataset.py, pyvndb/ids.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: index.md
-->

This page writes entries to a file, one row for each entry. The example uses a [synthetic response](fixtures/README.md).

## Example

```python
import pyvndb

vns = list(pyvndb.iter_vns(max_items=5))
print(pyvndb.export_csv(vns, "vn.csv", "vn"))
with open("vn.csv", encoding="utf-8") as rows:
    print(rows.read().splitlines()[1])

print(pyvndb.vn_to_extra(vns[0])["vndb_developers"])
print(pyvndb.id_from_url("https://vndb.org/v900001#main"), pyvndb.id_kind("c900001"))
```

```text
1
v900001,Example Story,,ja,2001-04-28,2001,Finished,Long,,81.5,,en|ja,win,Example Soft,Example Tag,,https://vndb.org/v900001
["Example Soft"]
v900001 character
```

## Export

`export_jsonl(items, path, config)` and `export_csv(items, path, config)` return the number of rows. They replace the file. `config` is `vn`, `characters` or `producers`, and another value raises `ValueError`. `to_row(entry, config)` gives one row.

Lists are joined with `|`. The rows hold no `description`, and `tags` and `traits` include spoilers.

| Config | Columns |
| :--- | :--- |
| `vn` | `id`, `title`, `alttitle`, `olang`, `released`, `year`, `devstatus`, `length`, `length_minutes`, `rating`, `votecount`, `languages`, `platforms`, `developers`, `tags`, `image_url`, `url` |
| `characters` | `id`, `name`, `original`, `apparent_sex`, `real_sex`, `blood_type`, `height`, `weight`, `bust`, `waist`, `hips`, `cup`, `age`, `aliases`, `vns`, `traits`, `image_url`, `url` |
| `producers` | `id`, `name`, `original`, `lang`, `type`, `type_label`, `aliases`, `url` |

For the whole catalogue, VNDB publishes [database dumps](https://vndb.org/d14). pyvndb does not read them.

## Identifiers

`vn_to_extra`, `character_to_extra` and `producer_to_extra` give a flat dictionary of strings. Each has `vndb_id` and `vndb_url`, and the other keys start with `vndb_`. Empty values are left out, and lists are JSON arrays in a string. A visual novel keeps at most 20 developers and 30 tags, and a character at most 30 traits.

`id_from_url` reads an identifier from a `vndb.org` address. `id_kind` names the type of an identifier: `vn`, `character`, `producer`, `release` or `staff`.

---
[← Filters and pages](filters.md) · [Home](index.md)
