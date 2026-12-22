# pyvndb
<!-- agent-hint
covers: what pyvndb is, how to install it and one first request
source: pyvndb/__init__.py, pyvndb/transport.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pyvndb is a Python client for the [kana API](https://api.vndb.org/kana) of VNDB, the Visual Novel Database. It reads visual novels, characters and producers, returns Python objects and writes them to JSONL or CSV files. It needs no API key.

pyvndb does not log in, so it does not read or change user lists. It has no calls for releases or staff, it does not read the database dumps, and it downloads no images.

You are responsible for the terms of [VNDB](https://vndb.org/d17).

The API permits up to 200 requests in 5 minutes and 1 second of execution time in each minute, and it aborts a request that takes more than 3 seconds. pyvndb waits 10 seconds between requests.

## Install

You need Python 3.11 or later. Install from a clone. The project `pyvndb` on PyPI is a package of another author, so `pip install pyvndb` does not install this library.

```bash
git clone https://github.com/LeMetadatarr/pyvndb
cd pyvndb
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

## Quickstart

The output comes from [synthetic responses](docs/fixtures/README.md).

```python
import pyvndb

vn = pyvndb.get_vn("v900001")
print(vn.title, vn.year, vn.rating, vn.length_label)
print(vn.developer_names, vn.url)
```

```text
Example Story 2001 81.5 Long
['Example Soft'] https://vndb.org/v900001
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Read entries](docs/client.md) | Calls, fields, errors, delay |
| [Filters and pages](docs/filters.md) | Filters, sorting, paging |
| [Export](docs/dataset.md) | JSONL, CSV and identifier dictionaries |

The scripts in [examples/](examples/) reach the live service.

## License

The code is Apache-2.0.
