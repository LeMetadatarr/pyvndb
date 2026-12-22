"""pyvndb — Python client for the VNDB "kana" public JSON API.

VNDB (the Visual Novel Database) exposes a documented HTTPS JSON API at
``https://api.vndb.org/kana/`` requiring no API key for read access. This client
covers the three core entities — visual novels, characters, and producers —
returning typed dataclasses, external-id converters, and Hugging Face dataset
exporters.
"""
from __future__ import annotations

from pyvndb.version import __version__
from pyvndb import transport
from pyvndb.transport import set_delay, reset_session, post_query, get_stats, use_requests
from pyvndb.models import (
    VisualNovel,
    Character,
    Producer,
    QueryResult,
    NotFoundError,
    Title,
    Tag,
    Trait,
    VNRef,
    ProducerRef,
    LENGTH_LABELS,
    DEVSTATUS_LABELS,
)
from pyvndb import vn as _vn
from pyvndb import character as _character
from pyvndb import producer as _producer
from pyvndb.vn import get_vn, find_vn, iter_vns
from pyvndb.character import (
    get_character,
    find_character,
    characters_of_vn,
    iter_characters,
)
from pyvndb.producer import get_producer, find_producer, iter_producers
from pyvndb.ids import (
    vn_to_extra,
    character_to_extra,
    producer_to_extra,
    id_from_url,
    id_kind,
    ID_KINDS,
)
from pyvndb.dataset import (
    export_jsonl,
    export_csv,
    to_row,
    CONFIGS,
)

# Module-level search aliases live on the entity modules as ``search``; expose
# the namespaced names at the package root for ergonomics.
search_vn = _vn.search
search_character = _character.search
search_producer = _producer.search

__all__ = [
    "__version__",
    # transport
    "set_delay",
    "reset_session",
    "post_query",
    "get_stats",
    "use_requests",
    "transport",
    # models
    "VisualNovel",
    "Character",
    "Producer",
    "QueryResult",
    "NotFoundError",
    "Title",
    "Tag",
    "Trait",
    "VNRef",
    "ProducerRef",
    "LENGTH_LABELS",
    "DEVSTATUS_LABELS",
    # vn
    "search_vn",
    "get_vn",
    "find_vn",
    "iter_vns",
    # character
    "search_character",
    "get_character",
    "find_character",
    "characters_of_vn",
    "iter_characters",
    # producer
    "search_producer",
    "get_producer",
    "find_producer",
    "iter_producers",
    # ids
    "vn_to_extra",
    "character_to_extra",
    "producer_to_extra",
    "id_from_url",
    "id_kind",
    "ID_KINDS",
    # dataset
    "export_jsonl",
    "export_csv",
    "to_row",
    "CONFIGS",
]
