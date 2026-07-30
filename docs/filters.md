# Filters

The kana API expresses queries as nested-list filter expressions in the POST body.
pyvndb passes these through verbatim with the `filters` argument of each module's `query` / `iter_*` function.

## Predicates

A simple predicate is `[field, operator, value]`:

```python
["search", "=", "Steins;Gate"]      # free-text search
["id", "=", "v2002"]                 # exact id
["released", ">=", "2015-01-01"]     # date comparison
["rating", ">=", "80"]               # numeric, as string
["lang", "=", "en"]                  # has an English release
```

`pyvndb` ships two convenience builders, used internally and re-usable: `pyvndb._query.search_filter(term)` and `pyvndb._query.id_filter(id)`.

## Compound filters

Combine predicates with `and` / `or` as the first element:

```python
filters = [
    "and",
    ["lang", "=", "en"],
    ["released", ">=", "2015-01-01"],
    ["rating", ">=", "80"],
]
result = pyvndb.vn.query(filters=filters, sort="rating", reverse=True)
```

## Cross-entity references

Some filters take a *nested filter* as their value, to match a related entity:

```python
# VNs developed by producer p42
["developer", "=", ["id", "=", "p42"]]

# Characters appearing in VN v2002
["vn", "=", ["id", "=", "v2002"]]   # used by characters_of_vn()
```

## Sorting

Pass `sort=` (an endpoint-specific field, for example `searchrank`, `rating`, `released`, `title`) and `reverse=True` for descending order.
The default `searchrank` orders by relevance for `search_*`.

See the upstream filter reference at [api.vndb.org/kana](https://api.vndb.org/kana) for the full per-endpoint field and operator lists.

---
[← Entities](entities.md) · [Home](README.md) · [Pagination →](pagination.md)
