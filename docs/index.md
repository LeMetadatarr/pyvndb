# pyvndb documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

pyvndb gets VNDB entries as Python objects, anchored on the VNDB identifier. To install it, see the [quickstart](../README.md#quickstart).

## Pages

| Page | What you get there |
| :--- | :--- |
| [Read entries](client.md) | Calls, fields, errors, delay |
| [Filters and pages](filters.md) | Filters, sorting, paging |
| [Export](dataset.md) | JSONL, CSV and identifier dictionaries |
