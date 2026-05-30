"""Converter functions from pyvndb models to external-id dicts.

VNDB is the **canonical visual-novel id source**. Every VNDB entity carries a
stable prefixed id (``v``/``c``/``p`` for visual novels, characters, producers);
the ``vndb_id`` key is the canonical anchor other VN sources cross-link against.
These converters serialise pyvndb models into a flat ``str -> str`` dict of
namespaced external IDs suitable for cross-referencing entities across data
sources.

Key namespaces (``vndb_id`` is always the canonical anchor key)
-----------------------------------------------------------------
VisualNovel:
    ``vndb_id``              — VNDB vn id (e.g. ``v2002``) — canonical
    ``vndb_url``
    ``vndb_title``
    ``vndb_alttitle``
    ``vndb_olang``           — original language
    ``vndb_released``
    ``vndb_rating``          — 10-100 VNDB score
    ``vndb_votecount``
    ``vndb_length``          — play-time bucket label
    ``vndb_languages``       — JSON array
    ``vndb_platforms``       — JSON array
    ``vndb_developers``      — JSON array of developer names
    ``vndb_tags``            — JSON array of tag names
    ``vndb_image``

Character:
    ``vndb_id``              — VNDB character id (e.g. ``c597``) — canonical
    ``vndb_url``
    ``vndb_name``
    ``vndb_original``        — native-script name
    ``vndb_sex``             — apparent sex
    ``vndb_traits``          — JSON array of trait names
    ``vndb_image``

Producer:
    ``vndb_id``              — VNDB producer id (e.g. ``p42``) — canonical
    ``vndb_url``
    ``vndb_name``
    ``vndb_original``
    ``vndb_lang``
    ``vndb_type``
"""
from __future__ import annotations

import json
import re
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from pyvndb.models import Character, Producer, VisualNovel


# ---------------------------------------------------------------------------
# Id-parsing helpers
# ---------------------------------------------------------------------------

#: Recognised VNDB id kinds keyed by their prefix letter.
ID_KINDS = {"v": "vn", "c": "character", "p": "producer", "r": "release", "s": "staff"}


def id_from_url(url: str) -> Optional[str]:
    """Extract a VNDB entity id from any ``vndb.org`` URL.

    Handles ``https://vndb.org/v2002``, ``vndb.org/c597``, ``/p42``, etc.,
    including trailing path/query segments.
    """
    m = re.search(r"vndb\.org/([vcprs]\d+)", url or "", re.I)
    return m.group(1).lower() if m else None


def id_kind(entity_id: str) -> Optional[str]:
    """Return the entity kind of a VNDB id (``v2002`` → ``vn``)."""
    if not entity_id:
        return None
    return ID_KINDS.get(entity_id[0].lower())


# ---------------------------------------------------------------------------
# Model → extra converters
# ---------------------------------------------------------------------------

def vn_to_extra(vn: "VisualNovel") -> dict:
    """Convert a :class:`~pyvndb.models.VisualNovel` to an ``extra`` dict.

    The canonical anchor (``vndb_id``) is always present when known;
    descriptive fields are included only when populated.
    """
    extra: dict = {}
    if vn.id:
        extra["vndb_id"] = vn.id
        extra["vndb_url"] = vn.url
    if vn.title:
        extra["vndb_title"] = vn.title
    if vn.alttitle:
        extra["vndb_alttitle"] = vn.alttitle
    if vn.olang:
        extra["vndb_olang"] = vn.olang
    if vn.released:
        extra["vndb_released"] = vn.released
    if vn.rating is not None:
        extra["vndb_rating"] = str(vn.rating)
    if vn.votecount is not None:
        extra["vndb_votecount"] = str(vn.votecount)
    if vn.length_label:
        extra["vndb_length"] = vn.length_label
    if vn.languages:
        extra["vndb_languages"] = json.dumps(vn.languages, ensure_ascii=False)
    if vn.platforms:
        extra["vndb_platforms"] = json.dumps(vn.platforms, ensure_ascii=False)
    if vn.developer_names:
        extra["vndb_developers"] = json.dumps(vn.developer_names[:20], ensure_ascii=False)
    if vn.tag_names:
        extra["vndb_tags"] = json.dumps(vn.tag_names[:30], ensure_ascii=False)
    if vn.image_url:
        extra["vndb_image"] = vn.image_url
    return extra


def character_to_extra(character: "Character") -> dict:
    """Convert a :class:`~pyvndb.models.Character` to an ``extra`` dict."""
    extra: dict = {}
    if character.id:
        extra["vndb_id"] = character.id
        extra["vndb_url"] = character.url
    if character.name:
        extra["vndb_name"] = character.name
    if character.original:
        extra["vndb_original"] = character.original
    if character.apparent_sex:
        extra["vndb_sex"] = character.apparent_sex
    if character.trait_names:
        extra["vndb_traits"] = json.dumps(character.trait_names[:30], ensure_ascii=False)
    if character.image_url:
        extra["vndb_image"] = character.image_url
    return extra


def producer_to_extra(producer: "Producer") -> dict:
    """Convert a :class:`~pyvndb.models.Producer` to an ``extra`` dict."""
    extra: dict = {}
    if producer.id:
        extra["vndb_id"] = producer.id
        extra["vndb_url"] = producer.url
    if producer.name:
        extra["vndb_name"] = producer.name
    if producer.original:
        extra["vndb_original"] = producer.original
    if producer.lang:
        extra["vndb_lang"] = producer.lang
    if producer.type:
        extra["vndb_type"] = producer.type
    return extra
