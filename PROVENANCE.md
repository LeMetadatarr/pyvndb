# Provenance

## Source

VNDB — the Visual Novel Database (<https://vndb.org>) — accessed through its
public **kana** HTTPS JSON API at `https://api.vndb.org/kana/`. No API key is
required for read access. Three endpoints are used:

- `POST /vn` → `VisualNovel`
- `POST /character` → `Character`
- `POST /producer` → `Producer`

Queries are JSON bodies of the form `{"filters": [...], "fields": "...",
"results": N, "page": M}`. A `GET /stats` connectivity probe is also exposed.

## Field mapping

Field names and shapes are **verified live** against the API. Test fixtures
under `tests/fixtures/` are real, unmodified API responses:

- `vn_v2002.json` — STEINS;GATE
- `character_c6498.json` — Okabe Rintarou
- `producer_p42.json` — NITRO PLUS

Notable shape details captured from live responses:

- `character.sex` is a two-element `[apparent, real]` array (either element may
  be `null`); `Character.apparent_sex` / `real_sex` expose each side.
- `character.birthday` is `[month, day]`.
- `image` is an object `{ "url": ... }` or `null`.
- Descriptions use a small BBCode dialect; `_clean.strip_bbcode` removes the
  formatting tags and keeps `[url=...]label[/url]` labels.
- VN `length` (1–5) and `devstatus` (0–2) are enums; labels in `models`.

## Licensing

VNDB database content is released by the VNDB project under the **ODbL** /
Creative-Commons terms documented at <https://vndb.org/d17> (the API and dumps
pages). Image files remain under their respective rights holders; this client
stores **image URLs only**, never the media. Any redistribution of exported
datasets must carry the upstream attribution and share-alike terms.

## Bulk data

For whole-catalog work, VNDB publishes downloadable **database dumps** at
<https://vndb.org/d14> (a daily full PostgreSQL dump plus lighter per-entity
exports). See `docs/dataset.md`.
