"""Counts, time limits, link markup, and answers that are not results. No network."""
from __future__ import annotations

import json
import time

import pytest
import requests

import pyvndb
from pyvndb import _clean, transport


class Session:
    """Answers each request with ``status`` and ``text``; records the calls."""

    def __init__(self, text, status=200):
        self.text, self.status, self.calls = text, status, []

    def _answer(self, url, **kwargs):
        self.calls.append(kwargs)
        response = requests.Response()
        response.status_code, response._content, response.url = self.status, self.text.encode(), url
        return response

    post = get = _answer


@pytest.fixture
def answer(monkeypatch):
    monkeypatch.setattr(transport, "_min_delay", 0)

    def set_answer(payload, status=200):
        text = payload if isinstance(payload, str) else json.dumps(payload)
        session = Session(text, status)
        monkeypatch.setattr(transport, "_session", session)
        return session

    return set_answer


SEARCHES = [pyvndb.search_vn, pyvndb.search_character, pyvndb.search_producer]


@pytest.mark.parametrize("search", SEARCHES)
def test_the_count_is_unknown_unless_asked_for(answer, search):
    session = answer({"results": [{"id": "v1"}, {"id": "v2"}], "more": True})

    assert search("x").count is None
    assert "count" not in json.loads(session.calls[0]["data"])


@pytest.mark.parametrize("search", SEARCHES)
def test_a_search_can_ask_for_the_count(answer, search):
    session = answer({"results": [{"id": "v1"}], "more": True, "count": 41})

    assert search("x", count=True).count == 41
    assert json.loads(session.calls[0]["data"])["count"] is True


def test_every_request_has_a_time_limit(answer):
    session = answer({"results": [], "more": False, "vn": 1})

    pyvndb.search_vn("x")
    pyvndb.get_stats()

    assert [call["timeout"] for call in session.calls] == [30.0, 30.0]


@pytest.mark.parametrize("markup", [
    "[url=/c1][b]Name[/b][/url]",
    "[url=/c1]Na[i]me[/i][/url]",
    "[b][url=/c1]Name[/url][/b]",
])
def test_link_markup_goes_and_the_label_stays(markup):
    assert _clean.strip_bbcode(markup) == "Name"


@pytest.mark.parametrize("markup, text", [
    ("[url=a][url=b]x[/url][/url]", "x"),
    ("[url]x[/url]", "x"),
    ("[URL=a]x[/URL]", "x"),
    ("[url=a]one[/url] [url=b]two", "one two"),
    ("one[/url] two", "one two"),
    ("[url=a]x[/url] then [url=b", "x then [url=b"),
    ("[url=a\nb]x[/url]", "x"),
    ("[urls] [curl=a] stay", "[urls] [curl=a] stay"),
])
def test_each_link_tag_goes(markup, text):
    assert _clean.strip_bbcode(markup) == text


@pytest.mark.parametrize("unit", ["[url=x]", "[url=", "[url]", "[url=a]b[/url]"])
def test_link_cleaning_time_is_linear(unit):
    start = time.process_time()
    _clean.strip_bbcode(unit * 50_000)
    assert time.process_time() - start < 5  # quadratic: minutes


def test_a_label_with_brackets_stays():
    assert _clean.strip_bbcode("[url=/v1]Part [1][/url] and [url=/v2]2[/url]") == "Part [1] and 2"


CALLS = {
    "search": lambda: pyvndb.search_vn("x"),
    "find": lambda: pyvndb.find_vn("v1"),
    "iterate": lambda: list(pyvndb.iter_producers()),
    "stats": pyvndb.get_stats,
}


@pytest.mark.parametrize("call", CALLS)
@pytest.mark.parametrize("payload", [
    "<html><title>Just a moment...</title></html>",
    {"message": "blocked"},
    {"results": None, "more": False},
    {"results": [], "more": True},
    [],
], ids=["page", "message", "null", "empty with more", "list"])
def test_an_odd_answer_raises(answer, call, payload):
    answer(payload)
    with pytest.raises(ValueError):
        CALLS[call]()


@pytest.mark.parametrize("entries", [pyvndb.iter_vns, pyvndb.iter_characters, pyvndb.iter_producers])
def test_an_empty_page_in_the_middle_raises(monkeypatch, entries):
    pages = [{"results": [{"id": "v1"}], "more": True}, {"results": [], "more": True}]
    monkeypatch.setattr(transport, "post_query", lambda endpoint, body: pages.pop(0))
    found = entries()
    assert next(found).id == "v1"
    with pytest.raises(ValueError):
        next(found)


def test_an_empty_last_page_ends_the_paging(monkeypatch):
    pages = [{"results": [{"id": "v1"}], "more": True}, {"results": [], "more": False}]
    monkeypatch.setattr(transport, "post_query", lambda endpoint, body: pages.pop(0))
    assert [vn.id for vn in pyvndb.iter_vns()] == ["v1"]


def test_records_without_an_id_raise(answer):
    answer({"results": [{"name": "x"}], "more": False})
    with pytest.raises(ValueError):
        pyvndb.search_vn("x")


@pytest.mark.parametrize("call", CALLS)
def test_an_http_error_raises(answer, call):
    answer("", status=503)
    with pytest.raises(requests.HTTPError):
        CALLS[call]()


def test_a_failure_of_the_client_is_not_a_missing_entry(monkeypatch):
    def fail(endpoint, body):
        raise RuntimeError("the bot check did not pass")

    monkeypatch.setattr(transport, "post_query", fail)
    with pytest.raises(RuntimeError, match="bot check"):
        pyvndb.find_vn("v1")


def test_a_missing_entry_is_none(answer):
    answer({"results": [], "more": False})

    assert pyvndb.find_vn("v1") is None
    with pytest.raises(pyvndb.NotFoundError):
        pyvndb.get_vn("v1")
