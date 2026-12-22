# Filters and pages
<!-- agent-hint
covers: filter expressions, sorting, paging and the total count
source: pyvndb/_query.py, pyvndb/vn.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

The API takes a filter as nested lists. pyvndb sends them as you write them. The [API reference](https://api.vndb.org/kana) lists the filters and sort fields of each entry type.

## Example

A predicate is `[field, operator, value]`. `and` and `or` join predicates.

```python
import pyvndb

filters = ["and", ["lang", "=", "en"], ["released", ">=", "2000-01-01"]]
for vn in pyvndb.iter_vns(filters=filters, sort="rating", reverse=True, max_items=5):
    print(vn.id, vn.title)
```

```text
v900001 Example Story
```

The output comes from a [synthetic response](fixtures/README.md).

A filter can hold another filter, to match a related entry: `["developer", "=", ["id", "=", "p1"]]`.

## Calls with filters

| Call | Use |
| :--- | :--- |
| `pyvndb.vn.query`, `pyvndb.character.query`, `pyvndb.producer.query` | One page. They take `filters`, `results`, `page`, `fields`, `sort`, `reverse` |
| `iter_vns`, `iter_characters`, `iter_producers` | Each match, page after page |

`iter_*` reads 100 entries for each request (`per_page`) while the API reports more. `max_items=0` sets no limit.

## Total count

The API sends the total only on request. Pass `count=True` to a `query` call, then read `count`. The `search_*` calls cannot ask for it, and their `count` is 0 also when there are results ([issue 11](https://github.com/LeMetadatarr/pyvndb/issues/11)). Use `len(result)` and `result.more` there.

---
[← Read entries](client.md) · [Home](index.md) · [Next →](dataset.md)
