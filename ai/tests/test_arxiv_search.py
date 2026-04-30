"""Tests for arxiv_search module — unit tests (no network calls)."""

import pytest
from arxiv_search import _extract_id, _parse_feed, format_authors, filter_unseen


SAMPLE_FEED = b"""<?xml version='1.0' encoding='UTF-8'?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2604.25225v2</id>
    <title>Semi-transmitter-device-independent quantum key distribution</title>
    <summary>This paper proposes a new QKD protocol.</summary>
    <published>2026-04-28T05:05:25Z</published>
    <category term="quant-ph"/>
    <author><name>Qiang Zeng</name></author>
    <author><name>Abhishek Mishra</name></author>
    <author><name>Haoyang Wang</name></author>
    <author><name>Another Author</name></author>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2604.22232v1</id>
    <title>Noise and Bell Violation in DI-QKD</title>
    <summary>We study the interplay between noise and Bell violation.</summary>
    <published>2026-04-24T05:17:59Z</published>
    <category term="quant-ph"/>
    <category term="cs.CR"/>
    <author><name>Nguyen Duong</name></author>
  </entry>
</feed>"""


class TestExtractId:
    def test_strips_version_v1(self):
        assert _extract_id("http://arxiv.org/abs/2604.26874v1") == "2604.26874"

    def test_strips_version_v2(self):
        assert _extract_id("http://arxiv.org/abs/2604.25225v2") == "2604.25225"

    def test_no_version(self):
        assert _extract_id("http://arxiv.org/abs/2604.26874") == "2604.26874"

    def test_old_format_id(self):
        assert _extract_id("http://arxiv.org/abs/quant-ph/0601050v3") == "quant-ph/0601050"


class TestFormatAuthors:
    def test_single_author(self):
        assert format_authors(["Alice"]) == "Alice"

    def test_two_authors(self):
        assert format_authors(["Alice", "Bob"]) == "Alice, Bob"

    def test_three_authors(self):
        assert format_authors(["Alice", "Bob", "Charlie"]) == "Alice, Bob, Charlie"

    def test_more_than_three(self):
        assert format_authors(["A", "B", "C", "D"]) == "A, B, C et al."

    def test_empty(self):
        assert format_authors([]) == "Unknown"


class TestFilterUnseen:
    def test_removes_seen_ids(self):
        papers = [{"id": "1"}, {"id": "2"}, {"id": "3"}]
        result = filter_unseen(papers, ["2"])
        assert len(result) == 2
        assert all(p["id"] != "2" for p in result)

    def test_empty_seen_returns_all(self):
        papers = [{"id": "1"}, {"id": "2"}]
        result = filter_unseen(papers, [])
        assert len(result) == 2

    def test_all_seen_returns_empty(self):
        papers = [{"id": "1"}, {"id": "2"}]
        result = filter_unseen(papers, ["1", "2"])
        assert result == []


class TestParseFeed:
    def test_parses_entries(self):
        papers = _parse_feed(SAMPLE_FEED)
        assert len(papers) == 2

    def test_first_paper_fields(self):
        papers = _parse_feed(SAMPLE_FEED)
        p = papers[0]
        assert p["id"] == "2604.25225"
        assert p["title"] == "Semi-transmitter-device-independent quantum key distribution"
        assert p["date"] == "2026-04-28"
        assert p["url"] == "http://arxiv.org/abs/2604.25225v2"
        assert len(p["authors"]) == 4
        assert p["authors"][0] == "Qiang Zeng"
        assert "quant-ph" in p["categories"]

    def test_abstract_parsed(self):
        papers = _parse_feed(SAMPLE_FEED)
        assert "QKD protocol" in papers[0]["abstract"]

    def test_multiple_categories(self):
        papers = _parse_feed(SAMPLE_FEED)
        assert "quant-ph" in papers[1]["categories"]
        assert "cs.CR" in papers[1]["categories"]

    def test_invalid_xml_returns_empty(self):
        assert _parse_feed(b"not xml at all") == []

    def test_empty_feed_returns_empty(self):
        empty = b"""<?xml version='1.0' encoding='UTF-8'?>
        <feed xmlns="http://www.w3.org/2005/Atom"></feed>"""
        assert _parse_feed(empty) == []
