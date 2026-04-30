"""
Tests for prompt_loader.py
Covers: load_prompt, fill_prompt, load_preferences, load_family_preferences
"""
import json
import os
import pytest

from prompt_loader import load_prompt, fill_prompt, load_preferences, load_family_preferences

ALL_PROMPT_FILES = [
    "quote.txt",
    "word.txt",
    "focus.txt",
    "health.txt",
    "signal.txt",
    "movie.txt",
    "book.txt",
    "restaurant.txt",
]


# ---------------------------------------------------------------------------
# load_prompt
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("filename", ALL_PROMPT_FILES)
def test_load_prompt_all_files_exist_and_parse(filename):
    """Every prompt file loads without error and returns non-empty strings."""
    system, user = load_prompt(filename)
    assert isinstance(system, str)
    assert isinstance(user, str)
    assert len(user) > 50, f"{filename}: user prompt suspiciously short"


@pytest.mark.parametrize("filename", ALL_PROMPT_FILES)
def test_load_prompt_system_is_non_empty(filename):
    """Every prompt file has a non-empty system block."""
    system, _ = load_prompt(filename)
    assert len(system) > 20, f"{filename}: system prompt missing or too short"


def test_load_prompt_missing_file_raises():
    """Non-existent file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_prompt("does_not_exist.txt")


def test_load_prompt_returns_tuple_of_two():
    """load_prompt always returns exactly a 2-tuple."""
    result = load_prompt("quote.txt")
    assert len(result) == 2


# ---------------------------------------------------------------------------
# fill_prompt
# ---------------------------------------------------------------------------

def test_fill_prompt_replaces_string_variable():
    template = "Hello {{name}}, welcome to {{place}}."
    result = fill_prompt(template, {"name": "Ajay", "place": "Campbell"})
    assert result == "Hello Ajay, welcome to Campbell."


def test_fill_prompt_list_is_comma_joined():
    template = "Genres: {{genres}}"
    result = fill_prompt(template, {"genres": ["Thriller", "Romance", "Drama"]})
    assert result == "Genres: Thriller, Romance, Drama"


def test_fill_prompt_dict_is_json_dumped():
    template = "Data: {{payload}}"
    data = {"key": "value", "num": 42}
    result = fill_prompt(template, {"payload": data})
    # Should contain valid JSON
    embedded = result.replace("Data: ", "")
    parsed = json.loads(embedded)
    assert parsed == data


def test_fill_prompt_unknown_placeholder_left_intact():
    """Placeholders with no matching key are left as-is — no KeyError."""
    template = "Hello {{name}}. Also: {{unknown}}."
    result = fill_prompt(template, {"name": "Ajay"})
    assert "{{unknown}}" in result
    assert "Ajay" in result


def test_fill_prompt_empty_variables_returns_template_unchanged():
    template = "No substitutions here."
    result = fill_prompt(template, {})
    assert result == template


def test_fill_prompt_integer_value_converted_to_string():
    template = "Steps: {{steps}}"
    result = fill_prompt(template, {"steps": 10000})
    assert result == "Steps: 10000"


# ---------------------------------------------------------------------------
# load_preferences
# ---------------------------------------------------------------------------

def test_load_preferences_ajay_has_required_keys():
    prefs = load_preferences("ajay")
    for key in ("name", "career", "health", "learning"):
        assert key in prefs, f"ajay.json missing key: {key}"


def test_load_preferences_archana_has_required_keys():
    prefs = load_preferences("archana")
    for key in ("name", "career", "health", "learning"):
        assert key in prefs, f"archana.json missing key: {key}"


def test_load_preferences_name_is_string():
    assert isinstance(load_preferences("ajay")["name"], str)
    assert isinstance(load_preferences("archana")["name"], str)


def test_load_preferences_career_has_required_keys():
    for person in ("ajay", "archana"):
        career = load_preferences(person)["career"]
        for key in ("current_role", "next_level", "future_level"):
            assert key in career, f"{person}.json career missing: {key}"


def test_load_preferences_missing_person_raises():
    with pytest.raises(FileNotFoundError):
        load_preferences("nobody")


# ---------------------------------------------------------------------------
# load_family_preferences
# ---------------------------------------------------------------------------

def test_load_family_preferences_returns_dict():
    prefs = load_family_preferences()
    assert isinstance(prefs, dict)


def test_load_family_preferences_has_required_keys():
    prefs = load_family_preferences()
    for key in ("quote", "entertainment"):
        assert key in prefs, f"family.json missing key: {key}"


def test_load_family_preferences_entertainment_has_subcategories():
    ent = load_family_preferences().get("entertainment", {})
    for key in ("movies", "books", "restaurants"):
        assert key in ent, f"family.json entertainment missing: {key}"
