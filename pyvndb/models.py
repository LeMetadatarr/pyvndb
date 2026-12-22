"""Data models for VNDB kana API objects.

Three top-level entities mirror the kana endpoints: :class:`VisualNovel`
(``/vn``), :class:`Character` (``/character``), and :class:`Producer`
(``/producer``). Each carries the canonical ``id`` anchor (``v``/``c``/``p``
prefixed) and is built from a raw API dict via ``from_api``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


# VNDB ``length`` enum (vote-derived play-time bucket).
LENGTH_LABELS = {
    1: "Very short",
    2: "Short",
    3: "Medium",
    4: "Long",
    5: "Very long",
}

# VNDB ``devstatus`` enum.
DEVSTATUS_LABELS = {
    0: "Finished",
    1: "In development",
    2: "Cancelled",
}


# ---------------------------------------------------------------------------
# Sub-dataclasses
# ---------------------------------------------------------------------------

@dataclass
class Title:
    """One localized title for a visual novel."""

    lang: str = ""
    title: str = ""
    official: bool = True

    def __str__(self) -> str:
        return self.title

    @property
    def as_dict(self) -> dict:
        return {"lang": self.lang, "title": self.title, "official": self.official}

    @classmethod
    def from_api(cls, data: dict) -> "Title":
        from pyvndb._clean import clean_str

        data = data or {}
        return cls(
            lang=data.get("lang", "") or "",
            title=clean_str(data.get("title") or ""),
            official=bool(data.get("official", True)),
        )


@dataclass
class Tag:
    """A content tag applied to a visual novel, with its vote-weighted rating."""

    id: str = ""
    name: str = ""
    rating: Optional[float] = None
    spoiler: Optional[int] = None

    def __str__(self) -> str:
        return self.name

    @property
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "rating": self.rating,
            "spoiler": self.spoiler,
        }

    @classmethod
    def from_api(cls, data: dict) -> "Tag":
        from pyvndb._clean import clean_str, to_float, to_int

        data = data or {}
        return cls(
            id=data.get("id", "") or "",
            name=clean_str(data.get("name") or ""),
            rating=to_float(data.get("rating")),
            spoiler=to_int(data.get("spoiler")),
        )


@dataclass
class Trait:
    """A character trait, with optional spoiler level."""

    id: str = ""
    name: str = ""
    spoiler: Optional[int] = None

    def __str__(self) -> str:
        return self.name

    @property
    def as_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "spoiler": self.spoiler}

    @classmethod
    def from_api(cls, data: dict) -> "Trait":
        from pyvndb._clean import clean_str, to_int

        data = data or {}
        return cls(
            id=data.get("id", "") or "",
            name=clean_str(data.get("name") or ""),
            spoiler=to_int(data.get("spoiler")),
        )


@dataclass
class VNRef:
    """A lightweight reference from a character to a visual novel."""

    id: str = ""
    title: str = ""
    role: str = ""

    def __str__(self) -> str:
        return self.title or self.id

    @property
    def as_dict(self) -> dict:
        return {"id": self.id, "title": self.title, "role": self.role}

    @classmethod
    def from_api(cls, data: dict) -> "VNRef":
        from pyvndb._clean import clean_str

        data = data or {}
        return cls(
            id=data.get("id", "") or "",
            title=clean_str(data.get("title") or ""),
            role=data.get("role", "") or "",
        )


@dataclass
class ProducerRef:
    """A lightweight reference from a visual novel to a developer/producer."""

    id: str = ""
    name: str = ""

    def __str__(self) -> str:
        return self.name or self.id

    @property
    def as_dict(self) -> dict:
        return {"id": self.id, "name": self.name}

    @classmethod
    def from_api(cls, data: dict) -> "ProducerRef":
        from pyvndb._clean import clean_str

        data = data or {}
        return cls(
            id=data.get("id", "") or "",
            name=clean_str(data.get("name") or ""),
        )


# ---------------------------------------------------------------------------
# Top-level models
# ---------------------------------------------------------------------------

@dataclass
class VisualNovel:
    """A visual novel record from the VNDB ``/vn`` endpoint."""

    id: str
    title: str = ""
    alttitle: Optional[str] = None
    titles: List[Title] = field(default_factory=list)
    aliases: List[str] = field(default_factory=list)
    olang: str = ""

    released: Optional[str] = None
    devstatus: Optional[int] = None
    languages: List[str] = field(default_factory=list)
    platforms: List[str] = field(default_factory=list)

    length: Optional[int] = None
    length_minutes: Optional[int] = None
    rating: Optional[float] = None
    votecount: Optional[int] = None

    description: str = ""
    image_url: str = ""
    tags: List[Tag] = field(default_factory=list)
    developers: List[ProducerRef] = field(default_factory=list)

    def __str__(self) -> str:
        return self.title or self.id

    @property
    def url(self) -> str:
        return f"https://vndb.org/{self.id}" if self.id else ""

    @property
    def length_label(self) -> str:
        """Human-readable play-time bucket, e.g. ``Long``."""
        return LENGTH_LABELS.get(self.length or 0, "")

    @property
    def devstatus_label(self) -> str:
        return DEVSTATUS_LABELS.get(self.devstatus, "") if self.devstatus is not None else ""

    @property
    def year(self) -> Optional[int]:
        from pyvndb._clean import to_int

        if self.released and len(self.released) >= 4:
            return to_int(self.released[:4])
        return None

    @property
    def tag_names(self) -> List[str]:
        return [t.name for t in self.tags if t.name]

    @property
    def developer_names(self) -> List[str]:
        return [d.name for d in self.developers if d.name]

    @property
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "alttitle": self.alttitle,
            "titles": [t.as_dict for t in self.titles],
            "aliases": self.aliases,
            "olang": self.olang,
            "released": self.released,
            "devstatus": self.devstatus,
            "devstatus_label": self.devstatus_label,
            "languages": self.languages,
            "platforms": self.platforms,
            "length": self.length,
            "length_label": self.length_label,
            "length_minutes": self.length_minutes,
            "rating": self.rating,
            "votecount": self.votecount,
            "description": self.description,
            "image_url": self.image_url,
            "tags": [t.as_dict for t in self.tags],
            "developers": [d.as_dict for d in self.developers],
            "url": self.url,
        }

    @classmethod
    def from_api(cls, data: dict) -> "VisualNovel":
        from pyvndb._clean import clean_or_none, clean_str, dedupe, strip_bbcode, to_float, to_int

        data = data or {}
        image = data.get("image") or {}
        return cls(
            id=data.get("id", "") or "",
            title=clean_str(data.get("title") or ""),
            alttitle=clean_or_none(data.get("alttitle")),
            titles=[Title.from_api(t) for t in (data.get("titles") or [])],
            aliases=dedupe(data.get("aliases") or []),
            olang=data.get("olang", "") or "",
            released=clean_or_none(data.get("released")),
            devstatus=to_int(data.get("devstatus")),
            languages=list(data.get("languages") or []),
            platforms=list(data.get("platforms") or []),
            length=to_int(data.get("length")),
            length_minutes=to_int(data.get("length_minutes")),
            rating=to_float(data.get("rating")),
            votecount=to_int(data.get("votecount")),
            description=strip_bbcode(data.get("description")),
            image_url=(image.get("url") if isinstance(image, dict) else "") or "",
            tags=[Tag.from_api(t) for t in (data.get("tags") or [])],
            developers=[ProducerRef.from_api(d) for d in (data.get("developers") or [])],
        )


@dataclass
class Character:
    """A character record from the VNDB ``/character`` endpoint.

    ``sex`` is VNDB's ``[apparent, real]`` pair; :attr:`apparent_sex` and
    :attr:`real_sex` expose each side.
    """

    id: str
    name: str = ""
    original: Optional[str] = None
    aliases: List[str] = field(default_factory=list)
    description: str = ""

    sex: List[Optional[str]] = field(default_factory=list)
    blood_type: Optional[str] = None
    height: Optional[int] = None
    weight: Optional[int] = None
    bust: Optional[int] = None
    waist: Optional[int] = None
    hips: Optional[int] = None
    cup: Optional[str] = None
    age: Optional[int] = None
    birthday: Optional[List[int]] = None

    image_url: str = ""
    vns: List[VNRef] = field(default_factory=list)
    traits: List[Trait] = field(default_factory=list)

    def __str__(self) -> str:
        return self.name or self.id

    @property
    def url(self) -> str:
        return f"https://vndb.org/{self.id}" if self.id else ""

    @property
    def apparent_sex(self) -> Optional[str]:
        return self.sex[0] if self.sex else None

    @property
    def real_sex(self) -> Optional[str]:
        if self.sex and len(self.sex) > 1:
            return self.sex[1]
        return self.apparent_sex

    @property
    def trait_names(self) -> List[str]:
        return [t.name for t in self.traits if t.name]

    @property
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "original": self.original,
            "aliases": self.aliases,
            "description": self.description,
            "sex": self.sex,
            "apparent_sex": self.apparent_sex,
            "real_sex": self.real_sex,
            "blood_type": self.blood_type,
            "height": self.height,
            "weight": self.weight,
            "bust": self.bust,
            "waist": self.waist,
            "hips": self.hips,
            "cup": self.cup,
            "age": self.age,
            "birthday": self.birthday,
            "image_url": self.image_url,
            "vns": [v.as_dict for v in self.vns],
            "traits": [t.as_dict for t in self.traits],
            "url": self.url,
        }

    @classmethod
    def from_api(cls, data: dict) -> "Character":
        from pyvndb._clean import clean_or_none, clean_str, dedupe, strip_bbcode, to_int

        data = data or {}
        image = data.get("image") or {}
        sex = data.get("sex")
        sex_list = list(sex) if isinstance(sex, list) else ([] if sex is None else [sex])
        birthday = data.get("birthday")
        if isinstance(birthday, list):
            birthday = [int(x) for x in birthday if x is not None]
        else:
            birthday = None
        return cls(
            id=data.get("id", "") or "",
            name=clean_str(data.get("name") or ""),
            original=clean_or_none(data.get("original")),
            aliases=dedupe(data.get("aliases") or []),
            description=strip_bbcode(data.get("description")),
            sex=sex_list,
            blood_type=data.get("blood_type"),
            height=to_int(data.get("height")),
            weight=to_int(data.get("weight")),
            bust=to_int(data.get("bust")),
            waist=to_int(data.get("waist")),
            hips=to_int(data.get("hips")),
            cup=clean_or_none(data.get("cup")),
            age=to_int(data.get("age")),
            birthday=birthday,
            image_url=(image.get("url") if isinstance(image, dict) else "") or "",
            vns=[VNRef.from_api(v) for v in (data.get("vns") or [])],
            traits=[Trait.from_api(t) for t in (data.get("traits") or [])],
        )


@dataclass
class Producer:
    """A producer/developer record from the VNDB ``/producer`` endpoint."""

    id: str
    name: str = ""
    original: Optional[str] = None
    aliases: List[str] = field(default_factory=list)
    lang: str = ""
    type: str = ""
    description: str = ""

    def __str__(self) -> str:
        return self.name or self.id

    @property
    def url(self) -> str:
        return f"https://vndb.org/{self.id}" if self.id else ""

    @property
    def type_label(self) -> str:
        """Human-readable producer type (``co``→company, ``in``→individual…)."""
        return {
            "co": "Company",
            "in": "Individual",
            "ng": "Amateur group",
        }.get(self.type, self.type or "")

    @property
    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "original": self.original,
            "aliases": self.aliases,
            "lang": self.lang,
            "type": self.type,
            "type_label": self.type_label,
            "description": self.description,
            "url": self.url,
        }

    @classmethod
    def from_api(cls, data: dict) -> "Producer":
        from pyvndb._clean import clean_or_none, clean_str, dedupe, strip_bbcode

        data = data or {}
        return cls(
            id=data.get("id", "") or "",
            name=clean_str(data.get("name") or ""),
            original=clean_or_none(data.get("original")),
            aliases=dedupe(data.get("aliases") or []),
            lang=data.get("lang", "") or "",
            type=data.get("type", "") or "",
            description=strip_bbcode(data.get("description")),
        )


class NotFoundError(RuntimeError):
    """No entry has the id that was asked for."""


@dataclass
class QueryResult:
    """A page of query results with VNDB pagination metadata.

    Wraps the ``{"results": [...], "more": bool, "count": int}`` envelope the
    kana API returns. Iterable over its parsed records. ``count`` is the total
    number of matches, or ``None`` when the query did not ask for it.
    """

    results: list = field(default_factory=list)
    more: bool = False
    count: Optional[int] = None

    def __iter__(self):
        return iter(self.results)

    def __len__(self) -> int:
        return len(self.results)

    @property
    def as_dict(self) -> dict:
        return {
            "results": [r.as_dict for r in self.results],
            "more": self.more,
            "count": self.count,
        }
