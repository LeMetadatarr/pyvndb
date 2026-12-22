# pyvndb

Python client for the kana JSON API of VNDB.

## Map

| Path | Holds |
| :--- | :--- |
| `pyvndb/transport.py` | Session, delay, POST and `/stats` |
| `pyvndb/_query.py` | Query body, result envelope, paging |
| `pyvndb/models.py` | `VisualNovel`, `Character`, `Producer`, `QueryResult` |
| `pyvndb/vn.py`, `character.py`, `producer.py` | Calls for each entry type |
| `pyvndb/ids.py`, `dataset.py` | Identifier dictionaries and export |
| `tests/` | Offline tests on recorded API responses, and a test marked `live` |
| `docs/fixtures/` | Synthetic responses for the examples of the docs |

## Commands

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow -e ".[test]"
pytest -q -m "not live"
git clone https://github.com/LeMetadatarr/.github ../.github  # once
python ../.github/scripts/check_examples.py
```

CI checks the examples with `.github/workflows/docs.yml`, which calls the checker of [LeMetadatarr/.github](https://github.com/LeMetadatarr/.github).

## Rules

- The API permits 200 requests in 5 minutes. Keep the default delay.
- Tests and docs checks send no request to the service.
- A change of a model field changes the tables in `docs/`.
- Never edit `pyvndb/version.py` or `CHANGELOG.md`. The release workflows write them.
