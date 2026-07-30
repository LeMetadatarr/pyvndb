# Entities

All three top-level models are typed dataclasses built with `from_api(dict)` and serialized with the `as_dict` property.
The `fields` argument controls field selection per call.
Each module ships a rich `DEFAULT_FIELDS`.

## VisualNovel (`/vn`)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | str | canonical, `v`-prefixed |
| `title` | str | main display title |
| `alttitle` | str? | alternative (usually romanized) title |
| `titles` | list[Title] | per-language titles (`lang`, `title`, `official`) |
| `aliases` | list[str] | de-duplicated |
| `olang` | str | original language code |
| `released` | str? | `YYYY-MM-DD`. `.year` derives the year. |
| `devstatus` | int? | 0 finished, 1 in development, 2 cancelled. `.devstatus_label` |
| `languages`, `platforms` | list[str] | |
| `length` | int? | 1 to 5 bucket. `.length_label` (Very short to Very long) |
| `length_minutes` | int? | vote-averaged play time |
| `rating` | float? | 10 to 100 VNDB score |
| `votecount` | int? | |
| `description` | str | BBCode stripped (link labels kept) |
| `image_url` | str | cover image |
| `tags` | list[Tag] | `id`, `name`, `rating`, `spoiler`. `.tag_names` |
| `developers` | list[ProducerRef] | `id`, `name`. `.developer_names` |

## Character (`/character`)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | str | canonical, `c`-prefixed |
| `name` | str | romaji name |
| `original` | str? | native-script name |
| `aliases` | list[str] | |
| `description` | str | BBCode stripped |
| `sex` | list | VNDB `[apparent, real]` pair. `.apparent_sex`, `.real_sex` |
| `blood_type`, `cup` | str? | |
| `height`, `weight`, `bust`, `waist`, `hips`, `age` | int? | |
| `birthday` | list[int]? | `[month, day]` |
| `image_url` | str | |
| `vns` | list[VNRef] | `id`, `title`, `role` (main/primary/side/appears) |
| `traits` | list[Trait] | `id`, `name`, `spoiler`. `.trait_names` |

## Producer (`/producer`)

| Field | Type | Notes |
| --- | --- | --- |
| `id` | str | canonical, `p`-prefixed |
| `name` | str | |
| `original` | str? | native-script name |
| `aliases` | list[str] | |
| `lang` | str | primary language |
| `type` | str | `co` company, `in` individual, `ng` amateur group. `.type_label` |
| `description` | str | BBCode stripped |

---
[← Quickstart](quickstart.md) · [Home](README.md) · [Filters →](filters.md)
