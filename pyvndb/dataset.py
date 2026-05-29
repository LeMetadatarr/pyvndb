"""Dataset export helpers for VNDB.

VNDB is a clean, heavily-curated visual-novel catalog whose stable prefixed ids
(``v``/``c``/``p``) make it a natural join key for a Hugging Face publishable VN
catalog. This module flattens :class:`VisualNovel`, :class:`Character`, and
:class:`Producer` records into one row each and writes JSONL / CSV suitable for
upload.

Three configs mirror the three entities:

- ``vn``         — one row per visual novel
- ``characters`` — one row per character
- ``producers``  — one row per producer

No media is fetched or stored — rows carry metadata and image URLs only.

For a full local mirror, the live API is rate-limited; VNDB also publishes
**database dumps** (a daily ``vndb-db-*.tar.zst`` PostgreSQL dump and lighter
per-entity TSV exports at <https://vndb.org/d14>). Use those for bulk ingestion
and this module's exporters to reshape the parsed records.
"""
from __future__ import annotations

import csv
import json
from typing import Any, Callable, Dict, Iterable, List

from pyvndb.models import Character, Producer, VisualNovel

# ---------------------------------------------------------------------------
# Column orders (one per config)
# ---------------------------------------------------------------------------

VN_COLUMNS: List[str] = [
    "id", "title", "alttitle", "olang", "released", "year", "devstatus",
    "length", "length_minutes", "rating", "votecount", "languages",
    "platforms", "developers", "tags", "image_url", "url",
]

CHARACTER_COLUMNS: List[str] = [
    "id", "name", "original", "apparent_sex", "real_sex", "blood_type",
    "height", "weight", "bust", "waist", "hips", "cup", "age", "aliases",
    "vns", "traits", "image_url", "url",
]

PRODUCER_COLUMNS: List[str] = [
    "id", "name", "original", "lang", "type", "type_label", "aliases", "url",
]


# ---------------------------------------------------------------------------
# Row flatteners
# ---------------------------------------------------------------------------

def vn_to_row(vn: VisualNovel) -> Dict[str, Any]:
    """Flatten a :class:`~pyvndb.models.VisualNovel` into one dataset row.

    List fields are ``|``-joined so the row stays flat for CSV; JSONL keeps the
    same string form so the two outputs are row-identical.
    """
    return {
        "id": vn.id,
        "title": vn.title,
        "alttitle": vn.alttitle or "",
        "olang": vn.olang,
        "released": vn.released or "",
        "year": vn.year if vn.year is not None else "",
        "devstatus": vn.devstatus_label,
        "length": vn.length_label,
        "length_minutes": vn.length_minutes if vn.length_minutes is not None else "",
        "rating": vn.rating if vn.rating is not None else "",
        "votecount": vn.votecount if vn.votecount is not None else "",
        "languages": "|".join(vn.languages),
        "platforms": "|".join(vn.platforms),
        "developers": "|".join(vn.developer_names),
        "tags": "|".join(vn.tag_names),
        "image_url": vn.image_url,
        "url": vn.url,
    }


def character_to_row(character: Character) -> Dict[str, Any]:
    """Flatten a :class:`~pyvndb.models.Character` into one dataset row."""
    return {
        "id": character.id,
        "name": character.name,
        "original": character.original or "",
        "apparent_sex": character.apparent_sex or "",
        "real_sex": character.real_sex or "",
        "blood_type": character.blood_type or "",
        "height": character.height if character.height is not None else "",
        "weight": character.weight if character.weight is not None else "",
        "bust": character.bust if character.bust is not None else "",
        "waist": character.waist if character.waist is not None else "",
        "hips": character.hips if character.hips is not None else "",
        "cup": character.cup or "",
        "age": character.age if character.age is not None else "",
        "aliases": "|".join(character.aliases),
        "vns": "|".join(v.id for v in character.vns if v.id),
        "traits": "|".join(character.trait_names),
        "image_url": character.image_url,
        "url": character.url,
    }


def producer_to_row(producer: Producer) -> Dict[str, Any]:
    """Flatten a :class:`~pyvndb.models.Producer` into one dataset row."""
    return {
        "id": producer.id,
        "name": producer.name,
        "original": producer.original or "",
        "lang": producer.lang,
        "type": producer.type,
        "type_label": producer.type_label,
        "aliases": "|".join(producer.aliases),
        "url": producer.url,
    }


#: Registry mapping a config name to its (row-flattener, column-order).
CONFIGS: Dict[str, tuple] = {
    "vn": (vn_to_row, VN_COLUMNS),
    "characters": (character_to_row, CHARACTER_COLUMNS),
    "producers": (producer_to_row, PRODUCER_COLUMNS),
}


def _row_fn(config: str) -> Callable[[Any], Dict[str, Any]]:
    if config not in CONFIGS:
        raise ValueError(f"Unknown config {config!r}; pick from {sorted(CONFIGS)}")
    return CONFIGS[config][0]


def to_row(obj: Any, config: str) -> Dict[str, Any]:
    """Flatten *obj* into a row for the named *config*."""
    return _row_fn(config)(obj)


def export_jsonl(items: Iterable[Any], path: str, config: str) -> int:
    """Write *items* as one JSON object per line. Returns the row count."""
    fn = _row_fn(config)
    n = 0
    with open(path, "w", encoding="utf-8") as fh:
        for item in items:
            fh.write(json.dumps(fn(item), ensure_ascii=False) + "\n")
            n += 1
    return n


def export_csv(items: Iterable[Any], path: str, config: str) -> int:
    """Write *items* as a CSV with the config's column order. Returns row count."""
    if config not in CONFIGS:
        raise ValueError(f"Unknown config {config!r}; pick from {sorted(CONFIGS)}")
    fn, columns = CONFIGS[config]
    n = 0
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns)
        writer.writeheader()
        for item in items:
            writer.writerow(fn(item))
            n += 1
    return n
