# TODO

- **CI**: no `.github/workflows/` yet — wire up the `gh-automations` reusable
  workflows (referenced at `@dev`) for alpha (`dev`) and stable (`master`)
  releases once the repo is set up org-side.
- Add `/release` and `/staff` endpoint support (models + access modules) when a
  consumer needs releases (per-platform editions) or staff/voice-actor links.
- Optional `count=True` helper on `search_*` for total-match reporting.
- Database-dump ingestion path (`docs/dataset.md`): a loader that reads the
  VNDB Postgres dump / per-entity exports and feeds the existing row builders,
  for whole-catalog HF exports without hitting the rate-limited API.
- Tag/trait spoiler-level filtering helpers (the API exposes spoiler flags).
