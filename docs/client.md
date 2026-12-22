# Read entries
<!-- agent-hint
covers: the calls for visual novels, characters and producers, their fields, errors and the delay
source: pyvndb/vn.py, pyvndb/character.py, pyvndb/producer.py, pyvndb/models.py, pyvndb/transport.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: filters.md
-->

This page reads entries from `https://api.vndb.org/kana`. The examples use [synthetic responses](fixtures/README.md). The second request of a block starts 10 seconds after the first.

## Example

```python
import pyvndb

for character in pyvndb.search_character("example"):
    print(character.name, character.apparent_sex, character.trait_names)
    print([(ref.title, ref.role) for ref in character.vns])

producer = pyvndb.get_producer("p900001")
print(producer.name, producer.lang, producer.type_label)
```

```text
Example Hero f ['Calm', 'Secret Heir']
[('Example Story', 'main')]
Example Soft ja Company
```

## Calls

| Call | Returns |
| :--- | :--- |
| `search_vn(query, results=10, page=1, count=False)` | `QueryResult` of `VisualNovel`, best match first |
| `search_character(query, ...)` | `QueryResult` of `Character` |
| `search_producer(query, ...)` | `QueryResult` of `Producer` |
| `get_vn(id)`, `get_character(id)`, `get_producer(id)` | One object. Raises `pyvndb.NotFoundError` when there is no entry |
| `find_vn(id)`, `find_character(id)`, `find_producer(id)` | One object, or `None` when there is no entry |
| `characters_of_vn(id)` | Each character of one visual novel |
| `get_stats()` | The entry counts of the database, as a dictionary |

A page holds at most 100 entries. `QueryResult` has `results`, `more`, `count` and `as_dict`, and you can iterate it. `count` is `None` unless the call asks for it, so check it before you compare it. See [Total count](filters.md#total-count).

Each call for an entry takes `fields`, a comma-separated field list of the API. A field that you leave out is empty in the object. The default list of each entry type is `DEFAULT_FIELDS` in `pyvndb.vn`, `pyvndb.character` and `pyvndb.producer`.

## Fields

Each object has `id`, `url` and `as_dict`.

| Object | Fields |
| :--- | :--- |
| `VisualNovel` | `title`, `alttitle`, `titles` (`lang`, `title`, `official`), `aliases`, `olang`, `released`, `year`, `devstatus`, `devstatus_label`, `languages`, `platforms`, `length` (1 to 5), `length_label`, `length_minutes`, `rating` (10 to 100), `votecount`, `description`, `image_url`, `tags` (`id`, `name`, `rating`, `spoiler`), `tag_names`, `developers`, `developer_names` |
| `Character` | `name`, `original`, `aliases`, `description`, `sex` (apparent and real), `apparent_sex`, `real_sex`, `blood_type`, `height`, `weight`, `bust`, `waist`, `hips`, `cup`, `age`, `birthday` (month, day), `image_url`, `vns` (`id`, `title`, `role`), `traits` (`id`, `name`, `spoiler`), `trait_names` |
| `Producer` | `name`, `original`, `aliases`, `lang`, `type` (`co`, `in`, `ng`), `type_label`, `description` |

`trait_names` and `tag_names` include spoilers. To leave them out, read the `spoiler` level of each trait or tag. `description` also keeps the text of spoiler tags, without the tags.

`released` can be a full date, a year and month, a year or `TBA`. `year` is `None` when it does not start with a year.

## No entry and errors

An empty result means that the API found no match. An empty page that reports more entries raises `ValueError`. A server error raises an exception, also from the `find_*` calls. An identifier of another type, such as `find_vn("c1")`, raises `requests.HTTPError` with status 400. A blank search query is not empty: it matches every entry.

```python
import pyvndb

print(pyvndb.find_vn("v900009"))
```

```text
None
```

| Error | Cause |
| :--- | :--- |
| `pyvndb.NotFoundError` | `get_*` found no entry. It is a subclass of `RuntimeError` |
| `RuntimeError` | `get_stats` got a bot challenge page |
| `requests.HTTPError` | HTTP status 400 or higher: 400 for a bad query or a bad identifier, 429 for too many requests |
| `requests.ConnectionError`, `requests.Timeout` | Network failure, or no answer in time. With `curl-cffi` installed, the classes come from `curl_cffi.requests.exceptions` and are not subclasses of these |
| `ValueError` | An answer that is not JSON, or does not have the form of a result |

pyvndb does not retry. The time limit of a request is 30 seconds, in `pyvndb.transport.TIMEOUT`.

## Delay and session

The default time between requests is 10 seconds. `set_delay(seconds)` changes it. `reset_session()` starts a new session, and `use_requests()` uses a plain `requests.Session`, for tests. There is no call to pass your own session.

The session sends the `User-Agent` of a Firefox browser. It is an `unblock_requests` session. The `stealth` extra installs `curl-cffi`, and the session then sends requests with it: `uv pip install --prerelease=allow ".[stealth]"`.

---
[Home](index.md) · [Next →](filters.md)
