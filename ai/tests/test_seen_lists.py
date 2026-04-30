"""
Tests for seen_lists.py
Covers: load_seen, append_seen, format_seen_block
"""
import json
import os
import pytest

from seen_lists import load_seen, append_seen, format_seen_block

KNOWN_TOPICS = ["quotes", "movies", "books", "restaurants"]


# ---------------------------------------------------------------------------
# load_seen
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("topic", KNOWN_TOPICS)
def test_load_seen_known_topic_returns_list(topic):
    """Each known seen-list file loads and returns a list."""
    result = load_seen(topic)
    assert isinstance(result, list)


def test_load_seen_missing_file_returns_empty_list():
    result = load_seen("nonexistent_topic_xyz")
    assert result == []


def test_load_seen_corrupt_json_returns_empty_list(tmp_path, monkeypatch):
    """Corrupt JSON in seen file should not crash — returns []."""
    import seen_lists
    corrupt_file = tmp_path / "corrupt.json"
    corrupt_file.write_text("{not valid json{{")
    monkeypatch.setattr(seen_lists, "SEEN_DIR", str(tmp_path))
    result = load_seen("corrupt")
    assert result == []


def test_load_seen_empty_file_returns_empty_list(tmp_path, monkeypatch):
    import seen_lists
    empty_file = tmp_path / "empty.json"
    empty_file.write_text("[]")
    monkeypatch.setattr(seen_lists, "SEEN_DIR", str(tmp_path))
    result = load_seen("empty")
    assert result == []


# ---------------------------------------------------------------------------
# append_seen
# ---------------------------------------------------------------------------

def test_append_seen_writes_new_item(tmp_path, monkeypatch):
    import seen_lists
    monkeypatch.setattr(seen_lists, "SEEN_DIR", str(tmp_path))
    append_seen("movies", "Parasite")
    result = load_seen("movies")  # still uses monkeypatched SEEN_DIR
    assert "Parasite" in result


def test_append_seen_does_not_duplicate(tmp_path, monkeypatch):
    import seen_lists
    monkeypatch.setattr(seen_lists, "SEEN_DIR", str(tmp_path))
    append_seen("movies", "Parasite")
    append_seen("movies", "Parasite")
    result = load_seen("movies")
    assert result.count("Parasite") == 1


def test_append_seen_preserves_existing_items(tmp_path, monkeypatch):
    import seen_lists
    monkeypatch.setattr(seen_lists, "SEEN_DIR", str(tmp_path))
    seed_file = tmp_path / "books.json"
    seed_file.write_text(json.dumps(["The Overstory"]))
    append_seen("books", "Dune")
    result = load_seen("books")
    assert "The Overstory" in result
    assert "Dune" in result


def test_append_seen_ignores_empty_string(tmp_path, monkeypatch):
    import seen_lists
    monkeypatch.setattr(seen_lists, "SEEN_DIR", str(tmp_path))
    append_seen("movies", "")
    result = load_seen("movies")
    assert "" not in result


# ---------------------------------------------------------------------------
# format_seen_block
# ---------------------------------------------------------------------------

def test_format_seen_block_empty_list_returns_none_yet():
    assert format_seen_block([]) == "(none yet)"


def test_format_seen_block_each_line_is_bullet():
    result = format_seen_block(["Parasite", "Dune", "The Handmaiden"])
    lines = result.strip().split("\n")
    for line in lines:
        assert line.startswith("- "), f"Line does not start with '- ': {line!r}"


def test_format_seen_block_contains_all_items():
    items = ["Parasite", "Dune", "The Handmaiden"]
    result = format_seen_block(items)
    for item in items:
        assert item in result


def test_format_seen_block_limit_takes_last_n():
    items = ["A", "B", "C", "D", "E"]
    result = format_seen_block(items, limit=3)
    assert "C" in result
    assert "D" in result
    assert "E" in result
    assert "A" not in result
    assert "B" not in result


def test_format_seen_block_no_limit_returns_all():
    items = [f"item_{i}" for i in range(20)]
    result = format_seen_block(items)
    assert result.count("- ") == 20
