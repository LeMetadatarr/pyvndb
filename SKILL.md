---
name: pyvndb
description: Look up visual novels, their characters and their developers in VNDB with the pyvndb library.
---
# pyvndb

## Install

Install from a clone, with Python 3.11 or later. The project `pyvndb` on PyPI is a package of another author.

```bash
git clone https://github.com/LeMetadatarr/pyvndb
cd pyvndb
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Calls

| Question | Call |
| :--- | :--- |
| Find a visual novel by title | `search_vn(title)` |
| Read one entry | `get_vn(id)`, `get_character(id)`, `get_producer(id)` |
| Who is in it | `characters_of_vn(id)` |
| Who is this person or studio | `search_character(name)`, `search_producer(name)` |

The pages [Read entries](docs/client.md) and [Filters and pages](docs/filters.md) give the fields and the filters. Keep the default delay of 10 seconds. The API permits 200 requests in 5 minutes.

## Report the results

- Name VNDB as the source and give the `url` of the entry.
- Do not tell a spoiler unless the user asks: check the `spoiler` level of each tag and trait, and treat `description` as text that can hold spoilers.
- `rating` is on a scale of 10 to 100.
- An empty result means no match. `get_*` raises `NotFoundError` for no entry. Another exception means that the request failed.
