---
name: pyvndb
description: Query VNDB (Visual Novel Database) for visual novels, characters, and producers on behalf of users who cannot navigate vndb.org, providing voice-first accessible access to VN metadata.
---
# pyvndb — VNDB for agents

## When to use

Use this skill when a user asks about visual novels, VN characters, or VN developers/publishers and cannot (or prefers not to) browse vndb.org directly — for example blind users, voice-only interfaces, or automated pipelines. pyvndb fetches structured metadata from the official VNDB API and returns typed objects your agent can read aloud or summarise.

## Install

```bash
pip install pyvndb
```

## Core operations

### `search_vn(query, results=10, page=1) -> QueryResult`

Search visual novels by title or free-text term. Returns a `QueryResult` whose `.results` is a list of `VisualNovel` objects.

```python
import pyvndb
result = pyvndb.search_vn("Clannad")
vn = result.results[0]
print(vn.title, vn.released, vn.rating, vn.length_label)
# Clannad  2004-04-28  86.06  Long
```

Key fields on `VisualNovel`: `id`, `title`, `alttitle`, `released`, `rating`, `votecount`, `length_label`, `languages`, `platforms`, `description`, `developer_names`, `tag_names`, `image_url`, `url`.

---

### `get_vn(vn_id, fields=DEFAULT_FIELDS) -> VisualNovel`

Fetch a single VN by its VNDB id (e.g. `"v4"`). Raises `RuntimeError` if not found.

```python
vn = pyvndb.get_vn("v4")
print(vn.title, vn.developer_names)
# Clannad  ['Key']
```

---

### `search_character(query, results=10, page=1) -> QueryResult`

Search characters by name across all VNs. Returns `Character` objects with fields: `id`, `name`, `original`, `apparent_sex`, `description`, `trait_names`, `image_url`, `url`.

```python
result = pyvndb.search_character("Nagisa")
char = result.results[0]
print(char.name, char.apparent_sex, char.trait_names[:3])
```

---

### `get_character(char_id) -> Character`

Fetch a single character by id (e.g. `"c3"`).

```python
char = pyvndb.get_character("c3")
```

---

### `characters_of_vn(vn_id) -> Iterator[Character]`

Iterate all characters that appear in a given VN. Useful for "who are the characters in X?"

```python
for char in pyvndb.characters_of_vn("v4"):
    print(char.name, char.apparent_sex)
```

---

### `search_producer(query, results=10, page=1) -> QueryResult`

Search VN developers/publishers by name. Returns `Producer` objects with fields: `id`, `name`, `original`, `lang`, `type`, `description`, `url`.

```python
result = pyvndb.search_producer("Key")
prod = result.results[0]
print(prod.name, prod.lang, prod.type)
# Key  ja  Company
```

---

### `get_producer(prod_id) -> Producer`

Fetch a single producer by id (e.g. `"p32"`).

```python
prod = pyvndb.get_producer("p32")
```

---

### `id_kind(entity_id) -> str | None`

Identify what kind of entity a VNDB id refers to.

```python
pyvndb.id_kind("v2002")   # "vn"
pyvndb.id_kind("c597")    # "character"
pyvndb.id_kind("p42")     # "producer"
```

---

### `id_from_url(url) -> str | None`

Extract a VNDB entity id from any `vndb.org` URL.

```python
pyvndb.id_from_url("https://vndb.org/v2002#main")  # "v2002"
```

## Access notes

The official VNDB Kana JSON API (`https://api.vndb.org/kana/`) requires no API key for read access. It is rate-limited to roughly 200 requests per 5 minutes. For bulk data retrieval, use the official VNDB database dumps rather than the API. pyvndb uses `unblock_requests` as its HTTP transport for resilience.

## Speaking the results (accessibility)

- Summarise a VN in one sentence: "{title} — released {released}, rated {rating}/100, play time {length_label}, developed by {developer_names[0]}."
- Offer to read the description: "I have a synopsis. Would you like me to read it?"
- List developers and top tags on request: "Developers: {developer_names}. Top tags: {tag_names[:5]}."
- For "tell me about [title]" queries: call `search_vn(title)`, take `results[0]`, and speak the one-sentence summary; follow up with description and cast (`characters_of_vn`) as the user asks.
