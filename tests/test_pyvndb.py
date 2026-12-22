"""Offline tests for pyvndb — fixture-backed model parsing, ids, dataset.

Fixtures under ``tests/fixtures/`` are real VNDB kana API responses. The single
``-m live`` smoke test at the bottom is the only one that hits the network.
"""
from __future__ import annotations

import json
import os
import tempfile
from unittest.mock import MagicMock, patch

import pytest

from pyvndb import _clean, transport
from pyvndb.dataset import (
    CONFIGS,
    CHARACTER_COLUMNS,
    PRODUCER_COLUMNS,
    VN_COLUMNS,
    character_to_row,
    export_csv,
    export_jsonl,
    producer_to_row,
    to_row,
    vn_to_row,
)
from pyvndb.ids import (
    character_to_extra,
    id_from_url,
    id_kind,
    producer_to_extra,
    vn_to_extra,
)
from pyvndb.models import Character, Producer, QueryResult, VisualNovel


# ---------------------------------------------------------------------------
# _clean helpers
# ---------------------------------------------------------------------------

class TestClean:
    def test_clean_collapses_whitespace(self):
        assert _clean.clean_str("  a   b ") == "a b"

    def test_clean_or_none(self):
        assert _clean.clean_or_none("") is None
        assert _clean.clean_or_none(None) is None
        assert _clean.clean_or_none(" x ") == "x"

    def test_strip_bbcode_url_label(self):
        out = _clean.strip_bbcode("see [url=http://x]Steam[/url] now")
        assert out == "see Steam now"

    def test_strip_bbcode_simple_tags(self):
        assert _clean.strip_bbcode("[b]bold[/b] [i]x[/i]") == "bold x"

    def test_strip_bbcode_keeps_newlines(self):
        assert _clean.strip_bbcode("a\n\nb") == "a\n\nb"

    def test_to_int(self):
        assert _clean.to_int("42") == 42
        assert _clean.to_int(None) is None
        assert _clean.to_int("x", 0) == 0

    def test_to_float(self):
        assert _clean.to_float("90.2") == 90.2
        assert _clean.to_float(None) is None

    def test_dedupe(self):
        assert _clean.dedupe(["A", "a", "b", ""]) == ["A", "b"]


# ---------------------------------------------------------------------------
# VisualNovel
# ---------------------------------------------------------------------------

class TestVisualNovel:
    def test_core(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert vn.id == "v2002"
        assert vn.title == "STEINS;GATE"
        assert vn.olang == "ja"

    def test_released_and_year(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert vn.released == "2009-10-15"
        assert vn.year == 2009

    def test_length_label(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert vn.length == 4
        assert vn.length_label == "Long"

    def test_devstatus_label(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert vn.devstatus == 0
        assert vn.devstatus_label == "Finished"

    def test_rating(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert vn.rating == 90.2
        assert vn.votecount and vn.votecount > 0

    def test_developers(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert "NITRO PLUS" in vn.developer_names

    def test_tags(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert "ADV" in vn.tag_names
        assert vn.tags[0].rating is not None

    def test_description_stripped(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert "[b]" not in vn.description
        assert "[url=" not in vn.description

    def test_url(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        assert vn.url == "https://vndb.org/v2002"

    def test_as_dict_keys(self, vn_record):
        d = VisualNovel.from_api(vn_record).as_dict
        for key in ("id", "title", "released", "rating", "tags", "developers", "url"):
            assert key in d


# ---------------------------------------------------------------------------
# Character
# ---------------------------------------------------------------------------

class TestCharacter:
    def test_core(self, character_record):
        c = Character.from_api(character_record)
        assert c.id == "c6498"
        assert c.name == "Okabe Rintarou"
        assert c.original == "岡部 倫太郎"

    def test_sex_pair(self, character_record):
        c = Character.from_api(character_record)
        assert c.sex == ["m", "m"]
        assert c.apparent_sex == "m"
        assert c.real_sex == "m"

    def test_measurements(self, character_record):
        c = Character.from_api(character_record)
        assert c.height == 177
        assert c.birthday == [12, 14]

    def test_traits(self, character_record):
        c = Character.from_api(character_record)
        assert "Black" in c.trait_names

    def test_vns_ref(self, character_record):
        c = Character.from_api(character_record)
        assert c.vns[0].id == "v2002"
        assert c.vns[0].role == "main"

    def test_nullable_sex_single(self):
        c = Character.from_api({"id": "c1", "name": "X", "sex": None})
        assert c.apparent_sex is None
        assert c.real_sex is None

    def test_as_dict(self, character_record):
        d = Character.from_api(character_record).as_dict
        assert d["apparent_sex"] == "m"
        assert "traits" in d


# ---------------------------------------------------------------------------
# Producer
# ---------------------------------------------------------------------------

class TestProducer:
    def test_core(self, producer_record):
        p = Producer.from_api(producer_record)
        assert p.id == "p42"
        assert p.name == "NITRO PLUS"
        assert p.original == "ニトロプラス"

    def test_type_label(self, producer_record):
        p = Producer.from_api(producer_record)
        assert p.type == "co"
        assert p.type_label == "Company"

    def test_aliases(self, producer_record):
        p = Producer.from_api(producer_record)
        assert "Nitro+" in p.aliases

    def test_url(self, producer_record):
        p = Producer.from_api(producer_record)
        assert p.url == "https://vndb.org/p42"


# ---------------------------------------------------------------------------
# ids — canonical anchors
# ---------------------------------------------------------------------------

class TestIds:
    def test_vn_anchor(self, vn_record):
        extra = vn_to_extra(VisualNovel.from_api(vn_record))
        assert extra["vndb_id"] == "v2002"
        assert extra["vndb_url"] == "https://vndb.org/v2002"
        assert extra["vndb_rating"] == "90.2"
        assert json.loads(extra["vndb_developers"])[0] == "NITRO PLUS"

    def test_character_anchor(self, character_record):
        extra = character_to_extra(Character.from_api(character_record))
        assert extra["vndb_id"] == "c6498"
        assert extra["vndb_sex"] == "m"
        assert "Black" in json.loads(extra["vndb_traits"])

    def test_producer_anchor(self, producer_record):
        extra = producer_to_extra(Producer.from_api(producer_record))
        assert extra["vndb_id"] == "p42"
        assert extra["vndb_type"] == "co"

    def test_id_from_url(self):
        assert id_from_url("https://vndb.org/v2002") == "v2002"
        assert id_from_url("https://vndb.org/c6498/edit") == "c6498"
        assert id_from_url("https://example.com") is None

    def test_id_kind(self):
        assert id_kind("v2002") == "vn"
        assert id_kind("c597") == "character"
        assert id_kind("p42") == "producer"
        assert id_kind("") is None


# ---------------------------------------------------------------------------
# dataset export — three configs
# ---------------------------------------------------------------------------

class TestDataset:
    def test_configs_registered(self):
        assert set(CONFIGS) == {"vn", "characters", "producers"}

    def test_vn_row_columns(self, vn_record):
        row = vn_to_row(VisualNovel.from_api(vn_record))
        for col in VN_COLUMNS:
            assert col in row
        assert row["id"] == "v2002"
        assert "NITRO PLUS" in row["developers"].split("|")

    def test_character_row_columns(self, character_record):
        row = character_to_row(Character.from_api(character_record))
        for col in CHARACTER_COLUMNS:
            assert col in row
        assert row["id"] == "c6498"

    def test_producer_row_columns(self, producer_record):
        row = producer_to_row(Producer.from_api(producer_record))
        for col in PRODUCER_COLUMNS:
            assert col in row
        assert row["id"] == "p42"

    def test_to_row_dispatch(self, vn_record):
        row = to_row(VisualNovel.from_api(vn_record), "vn")
        assert row["title"] == "STEINS;GATE"

    def test_unknown_config(self, vn_record):
        with pytest.raises(ValueError):
            to_row(VisualNovel.from_api(vn_record), "nope")

    def test_export_jsonl(self, vn_record):
        vn = VisualNovel.from_api(vn_record)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "vn.jsonl")
            assert export_jsonl([vn, vn], path, "vn") == 2
            lines = open(path, encoding="utf-8").read().strip().splitlines()
            assert len(lines) == 2
            assert json.loads(lines[0])["id"] == "v2002"

    def test_export_csv(self, character_record):
        c = Character.from_api(character_record)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "chars.csv")
            assert export_csv([c], path, "characters") == 1
            content = open(path, encoding="utf-8").read()
            assert "id" in content
            assert "c6498" in content


# ---------------------------------------------------------------------------
# Access functions — mocked transport (no network)
# ---------------------------------------------------------------------------

class TestAccessMocked:
    def test_search_vn(self, vn_envelope):
        with patch("pyvndb._query.transport.post_query", return_value=vn_envelope):
            from pyvndb.vn import search
            result = search("Steins;Gate")
            assert isinstance(result, QueryResult)
            assert result.results[0].id == "v2002"

    def test_get_vn(self, vn_envelope):
        with patch("pyvndb._query.transport.post_query", return_value=vn_envelope):
            from pyvndb.vn import get_vn
            assert get_vn("v2002").title == "STEINS;GATE"

    def test_get_vn_not_found(self):
        with patch("pyvndb._query.transport.post_query", return_value={"results": [], "more": False}):
            from pyvndb.vn import get_vn, find_vn
            with pytest.raises(RuntimeError):
                get_vn("v999999")
            assert find_vn("v999999") is None

    def test_iterate_follows_more(self, vn_record):
        pages = [
            {"results": [vn_record], "more": True},
            {"results": [vn_record], "more": False},
        ]
        with patch("pyvndb._query.transport.post_query", side_effect=pages):
            from pyvndb.vn import iter_vns
            got = list(iter_vns(filters=["id", "=", "v2002"]))
            assert len(got) == 2

    def test_iterate_max_items(self, vn_record):
        pages = [{"results": [vn_record, vn_record], "more": True}]
        with patch("pyvndb._query.transport.post_query", side_effect=pages):
            from pyvndb.vn import iter_vns
            got = list(iter_vns(filters=None, max_items=1))
            assert len(got) == 1

    def test_search_character(self, character_envelope):
        with patch("pyvndb._query.transport.post_query", return_value=character_envelope):
            from pyvndb.character import search
            result = search("Okabe Rintarou")
            assert result.results[0].id == "c6498"

    def test_get_character(self, character_envelope):
        with patch("pyvndb._query.transport.post_query", return_value=character_envelope):
            from pyvndb.character import get_character
            assert get_character("c6498").name == "Okabe Rintarou"

    def test_get_character_not_found(self):
        with patch("pyvndb._query.transport.post_query", return_value={"results": [], "more": False}):
            from pyvndb.character import get_character, find_character
            with pytest.raises(RuntimeError):
                get_character("c999999")
            assert find_character("c999999") is None

    def test_characters_of_vn_paginates(self, character_record):
        pages = [
            {"results": [character_record], "more": True},
            {"results": [character_record], "more": False},
        ]
        with patch("pyvndb._query.transport.post_query", side_effect=pages):
            from pyvndb.character import characters_of_vn
            got = list(characters_of_vn("v2002"))
            assert len(got) == 2

    def test_search_producer(self, producer_envelope):
        with patch("pyvndb._query.transport.post_query", return_value=producer_envelope):
            from pyvndb.producer import search
            result = search("Nitroplus")
            assert result.results[0].id == "p42"

    def test_get_producer(self, producer_envelope):
        with patch("pyvndb._query.transport.post_query", return_value=producer_envelope):
            from pyvndb.producer import get_producer
            assert get_producer("p42").name == "NITRO PLUS"

    def test_get_producer_not_found(self):
        with patch("pyvndb._query.transport.post_query", return_value={"results": [], "more": False}):
            from pyvndb.producer import get_producer, find_producer
            with pytest.raises(RuntimeError):
                get_producer("p999999")
            assert find_producer("p999999") is None

    def test_iter_producers_max_items(self, producer_record):
        pages = [{"results": [producer_record, producer_record], "more": True}]
        with patch("pyvndb._query.transport.post_query", side_effect=pages):
            from pyvndb.producer import iter_producers
            got = list(iter_producers(max_items=1))
            assert len(got) == 1


# ---------------------------------------------------------------------------
# Malformed / missing-field input — models must not raise on degenerate data
# ---------------------------------------------------------------------------

class TestMalformedInput:
    def test_visual_novel_minimal_dict(self):
        vn = VisualNovel.from_api({"id": "v1"})
        assert vn.id == "v1"
        assert vn.title == ""
        assert vn.tags == []
        assert vn.year is None
        assert vn.length_label == ""
        assert vn.devstatus_label == ""

    def test_visual_novel_empty_dict(self):
        vn = VisualNovel.from_api({})
        assert vn.id == ""
        assert vn.url == ""

    def test_visual_novel_none_dict(self):
        vn = VisualNovel.from_api(None)
        assert vn.id == ""

    def test_character_minimal_dict(self):
        c = Character.from_api({"id": "c1"})
        assert c.sex == []
        assert c.apparent_sex is None
        assert c.real_sex is None
        assert c.birthday is None
        assert c.vns == []
        assert c.traits == []

    def test_character_null_birthday(self):
        c = Character.from_api({"id": "c1", "birthday": None})
        assert c.birthday is None

    def test_producer_minimal_dict(self):
        p = Producer.from_api({"id": "p1"})
        assert p.name == ""
        assert p.type_label == ""
        assert p.aliases == []

    def test_dedupe_handles_falsy_and_whitespace(self):
        assert _clean.dedupe(["", "  ", None]) == []

    def test_export_jsonl_empty_items(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "empty.jsonl")
            assert export_jsonl([], path, "vn") == 0
            assert open(path, encoding="utf-8").read() == ""


# ---------------------------------------------------------------------------
# Transport — throttling and session plumbing, no real network
# ---------------------------------------------------------------------------

class TestTransport:
    def teardown_method(self):
        transport.reset_session()
        transport.set_delay(10.0)
        transport._force_requests = False

    def test_set_delay_clamps_negative(self):
        transport.set_delay(-5.0)
        assert transport._min_delay == 0.0

    def test_post_query_builds_url_and_returns_json(self):
        fake_session = MagicMock()
        fake_session.post.return_value.json.return_value = {"results": [], "more": False}
        transport._session = fake_session
        transport.set_delay(0.0)

        out = transport.post_query("vn", {"fields": "id"})

        assert out == {"results": [], "more": False}
        called_url = fake_session.post.call_args.args[0]
        assert called_url == "https://api.vndb.org/kana/vn"
        fake_session.post.return_value.raise_for_status.assert_called_once()

    def test_post_query_strips_leading_slash(self):
        fake_session = MagicMock()
        fake_session.post.return_value.json.return_value = {}
        transport._session = fake_session
        transport.set_delay(0.0)

        transport.post_query("/character", {})

        assert fake_session.post.call_args.args[0] == "https://api.vndb.org/kana/character"

    def test_get_stats(self):
        fake_session = MagicMock()
        fake_session.get.return_value.json.return_value = {"vn": 100}
        transport._session = fake_session
        transport.set_delay(0.0)

        assert transport.get_stats() == {"vn": 100}
        fake_session.get.assert_called_once_with("https://api.vndb.org/kana/stats",
                                                 timeout=transport.TIMEOUT)

    def test_reset_session_forces_rebuild(self):
        transport._session = object()
        transport.reset_session()
        assert transport._session is None

    def test_use_requests_resets_session_and_flag(self):
        transport._session = object()
        transport.use_requests(True)
        assert transport._force_requests is True
        assert transport._session is None


# ---------------------------------------------------------------------------
# Live smoke — only with `pytest -m live`
# ---------------------------------------------------------------------------

@pytest.mark.live
class TestLive:
    def test_search_vn_live(self):
        import pyvndb

        pyvndb.set_delay(1.0)
        result = pyvndb.search_vn("Steins;Gate", results=1)
        assert len(result) >= 1
        vn = result.results[0]
        assert vn.id.startswith("v")
        assert vn.title
        assert pyvndb.vn_to_extra(vn)["vndb_id"] == vn.id
