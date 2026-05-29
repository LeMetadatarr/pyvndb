# Pagination

The kana API paginates with `results` (page size, max 100) and `page` (1-based),
and reports whether further pages exist via the `more` flag in the response.

## Manual paging

```python
page = 1
while True:
    res = pyvndb.vn.query(filters=["search", "=", "fate"], results=100, page=page)
    for vn in res:
        ...
    if not res.more:
        break
    page += 1
```

## Automatic paging

`iter_vns`, `iter_characters`, and `iter_producers` (plus `characters_of_vn`)
walk the pages for you, following `more` until exhausted:

```python
for vn in pyvndb.iter_vns(filters=["developer", "=", ["id", "=", "p42"]],
                          per_page=100, max_items=500):
    ...
```

- `per_page` — page size per request (clamped to 100).
- `max_items` — stop after this many records (`0` = no limit).
- `sort` / `reverse` — forwarded to each page request.

## Counts

Pass `count=True` (forwarded as an extra body key) to populate `QueryResult.count`
with the total match count. It is more expensive, so request it only when needed:

```python
res = pyvndb.vn.query(filters=["lang", "=", "en"], results=1, count=True)
print(res.count)   # total English VNs
```

## Throttling

`pyvndb.set_delay(seconds)` sets the minimum gap between HTTP requests (default
0.5s). VNDB asks clients to stay under roughly 200 requests / 5 minutes; a delay
of 1s keeps long `iter_*` runs comfortably within that.
