"""
Tests for all 8 generators in generators/
Strategy:
  - Mock call_claude at the module level so no real API calls are made.
  - Each generator gets:
      (a) a schema test — required keys present with correct types
      (b) a no-crash test — valid inputs never raise an exception
  - Prompt-building logic IS exercised (we only mock the final API call).
"""
import pytest
from unittest.mock import patch


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _patch_claude(module_path: str, return_value):
    """Context manager that patches call_claude in the given module."""
    return patch(f"{module_path}.call_claude", return_value=return_value)


def _patch_search(module_path: str):
    """Context manager that patches search_news to avoid network calls."""
    return patch(f"{module_path}.search_news", return_value=[])


# ---------------------------------------------------------------------------
# generate_quote
# ---------------------------------------------------------------------------

class TestGenerateQuote:
    MODULE = "generators.quote"

    def test_returns_required_keys(self, quote_response, family_prefs):
        from generators.quote import generate_quote
        with _patch_claude(self.MODULE, quote_response):
            result = generate_quote("Wednesday, April 29 2026", family_prefs, [])
        for key in ("quote", "author", "author_context", "domain", "why_today"):
            assert key in result, f"quote missing key: {key}"

    def test_all_values_are_strings(self, quote_response, family_prefs):
        from generators.quote import generate_quote
        with _patch_claude(self.MODULE, quote_response):
            result = generate_quote("Wednesday, April 29 2026", family_prefs, [])
        for key in ("quote", "author", "author_context", "domain", "why_today"):
            assert isinstance(result[key], str), f"quote.{key} should be str"

    def test_no_crash_with_empty_seen_list(self, quote_response, family_prefs):
        from generators.quote import generate_quote
        with _patch_claude(self.MODULE, quote_response):
            generate_quote("Wednesday, April 29 2026", family_prefs, [])

    def test_no_crash_with_large_seen_list(self, quote_response, family_prefs):
        from generators.quote import generate_quote
        seen = [f"quote_{i}" for i in range(200)]
        with _patch_claude(self.MODULE, quote_response):
            generate_quote("Wednesday, April 29 2026", family_prefs, seen)


# ---------------------------------------------------------------------------
# generate_word
# ---------------------------------------------------------------------------

class TestGenerateWord:
    MODULE = "generators.word"

    def test_returns_required_keys(self, word_response, ajay_prefs):
        from generators.word import generate_word
        with _patch_claude(self.MODULE, word_response):
            result = generate_word("ajay", "Wednesday, April 29 2026", ajay_prefs, [])
        for key in ("word", "part_of_speech", "definition", "example_1", "example_2"):
            assert key in result, f"word missing key: {key}"

    def test_synonyms_and_antonyms_are_lists(self, word_response, ajay_prefs):
        from generators.word import generate_word
        with _patch_claude(self.MODULE, word_response):
            result = generate_word("ajay", "Wednesday, April 29 2026", ajay_prefs, [])
        assert isinstance(result["synonyms"], list)
        assert isinstance(result["antonyms"], list)

    def test_word_is_string(self, word_response, ajay_prefs):
        from generators.word import generate_word
        with _patch_claude(self.MODULE, word_response):
            result = generate_word("ajay", "Wednesday, April 29 2026", ajay_prefs, [])
        assert isinstance(result["word"], str)

    def test_works_for_archana(self, word_response, archana_prefs):
        from generators.word import generate_word
        with _patch_claude(self.MODULE, word_response):
            result = generate_word("archana", "Wednesday, April 29 2026", archana_prefs, [])
        assert "word" in result


# ---------------------------------------------------------------------------
# generate_focus
# ---------------------------------------------------------------------------

class TestGenerateFocus:
    MODULE = "generators.focus"

    def test_returns_required_keys(self, focus_response, ajay_prefs):
        from generators.focus import generate_focus
        with _patch_claude(self.MODULE, focus_response):
            result = generate_focus("ajay", "Wednesday, April 29 2026", ajay_prefs, [])
        for key in ("current_skills", "next_skills", "today_task", "today_task_context",
                    "possibility_headline", "possibility_sub"):
            assert key in result, f"focus missing key: {key}"

    def test_current_and_next_skills_are_lists(self, focus_response, ajay_prefs):
        from generators.focus import generate_focus
        with _patch_claude(self.MODULE, focus_response):
            result = generate_focus("ajay", "Wednesday, April 29 2026", ajay_prefs, [])
        assert isinstance(result["current_skills"], list)
        assert isinstance(result["next_skills"], list)

    def test_today_task_is_string(self, focus_response, ajay_prefs):
        from generators.focus import generate_focus
        with _patch_claude(self.MODULE, focus_response):
            result = generate_focus("ajay", "Wednesday, April 29 2026", ajay_prefs, [])
        assert isinstance(result["today_task"], str)
        assert len(result["today_task"]) > 0

    def test_works_for_archana(self, focus_response, archana_prefs):
        from generators.focus import generate_focus
        with _patch_claude(self.MODULE, focus_response):
            result = generate_focus("archana", "Wednesday, April 29 2026", archana_prefs, [])
        assert "today_task" in result


# ---------------------------------------------------------------------------
# generate_health
# ---------------------------------------------------------------------------

class TestGenerateHealth:
    MODULE = "generators.health"

    def test_returns_required_keys(self, health_response, ajay_prefs, sample_steps, sample_weather):
        from generators.health import generate_health
        with _patch_claude(self.MODULE, health_response):
            result = generate_health("ajay", ajay_prefs, sample_steps, sample_weather)
        for key in ("observation", "primary", "alternative"):
            assert key in result, f"health missing key: {key}"

    def test_primary_has_required_subkeys(self, health_response, ajay_prefs, sample_steps, sample_weather):
        from generators.health import generate_health
        with _patch_claude(self.MODULE, health_response):
            result = generate_health("ajay", ajay_prefs, sample_steps, sample_weather)
        primary = result["primary"]
        for key in ("name", "duration", "description", "why_today"):
            assert key in primary, f"health.primary missing key: {key}"

    def test_alternative_has_required_subkeys(self, health_response, ajay_prefs, sample_steps, sample_weather):
        from generators.health import generate_health
        with _patch_claude(self.MODULE, health_response):
            result = generate_health("ajay", ajay_prefs, sample_steps, sample_weather)
        alt = result["alternative"]
        for key in ("name", "duration", "description"):
            assert key in alt, f"health.alternative missing key: {key}"

    def test_observation_is_string(self, health_response, ajay_prefs, sample_steps, sample_weather):
        from generators.health import generate_health
        with _patch_claude(self.MODULE, health_response):
            result = generate_health("ajay", ajay_prefs, sample_steps, sample_weather)
        assert isinstance(result["observation"], str)

    def test_handles_empty_step_history(self, health_response, ajay_prefs, sample_weather):
        from generators.health import generate_health
        empty_steps = {"today": 0, "goal": 10000, "history": []}
        with _patch_claude(self.MODULE, health_response):
            result = generate_health("ajay", ajay_prefs, empty_steps, sample_weather)
        assert "primary" in result


# ---------------------------------------------------------------------------
# generate_signal
# ---------------------------------------------------------------------------

class TestGenerateSignal:
    MODULE = "generators.signal"

    def test_returns_list(self, signal_response, ajay_prefs):
        from generators.signal import generate_signal
        with _patch_search(self.MODULE), _patch_claude(self.MODULE, signal_response):
            result = generate_signal("ajay", "Wednesday, April 29 2026", ajay_prefs)
        assert isinstance(result, list)

    def test_returns_three_stories(self, signal_response, ajay_prefs):
        from generators.signal import generate_signal
        with _patch_search(self.MODULE), _patch_claude(self.MODULE, signal_response):
            result = generate_signal("ajay", "Wednesday, April 29 2026", ajay_prefs)
        assert len(result) == 3

    def test_each_story_has_required_keys(self, signal_response, ajay_prefs):
        from generators.signal import generate_signal
        with _patch_search(self.MODULE), _patch_claude(self.MODULE, signal_response):
            result = generate_signal("ajay", "Wednesday, April 29 2026", ajay_prefs)
        for i, story in enumerate(result):
            for key in ("headline", "source", "url", "date", "summary", "why_it_matters"):
                assert key in story, f"signal story[{i}] missing key: {key}"

    def test_all_story_fields_are_strings(self, signal_response, ajay_prefs):
        from generators.signal import generate_signal
        with _patch_search(self.MODULE), _patch_claude(self.MODULE, signal_response):
            result = generate_signal("ajay", "Wednesday, April 29 2026", ajay_prefs)
        for story in result:
            for key in ("headline", "source", "url", "date", "summary", "why_it_matters"):
                assert isinstance(story[key], str)

    def test_works_for_archana(self, signal_response, archana_prefs):
        from generators.signal import generate_signal
        with _patch_search(self.MODULE), _patch_claude(self.MODULE, signal_response):
            result = generate_signal("archana", "Wednesday, April 29 2026", archana_prefs)
        assert len(result) == 3


# ---------------------------------------------------------------------------
# generate_movie
# ---------------------------------------------------------------------------

class TestGenerateMovie:
    MODULE = "generators.movie"

    def test_returns_required_keys(self, movie_response, family_prefs):
        from generators.movie import generate_movie
        with _patch_claude(self.MODULE, movie_response):
            result = generate_movie(family_prefs, [])
        for key in ("title", "year", "director", "description", "why_this_week"):
            assert key in result, f"movie missing key: {key}"

    def test_title_and_year_are_strings(self, movie_response, family_prefs):
        from generators.movie import generate_movie
        with _patch_claude(self.MODULE, movie_response):
            result = generate_movie(family_prefs, [])
        assert isinstance(result["title"], str)
        assert isinstance(result["year"], str)

    def test_genres_is_list(self, movie_response, family_prefs):
        from generators.movie import generate_movie
        with _patch_claude(self.MODULE, movie_response):
            result = generate_movie(family_prefs, [])
        assert isinstance(result.get("genres", []), list)

    def test_no_crash_with_populated_seen_list(self, movie_response, family_prefs):
        from generators.movie import generate_movie
        seen = ["Parasite", "Drive My Car", "Shoplifters"]
        with _patch_claude(self.MODULE, movie_response):
            generate_movie(family_prefs, seen)


# ---------------------------------------------------------------------------
# generate_book
# ---------------------------------------------------------------------------

class TestGenerateBook:
    MODULE = "generators.book"

    def test_returns_required_keys(self, book_response, family_prefs):
        from generators.book import generate_book
        with _patch_claude(self.MODULE, book_response):
            result = generate_book(family_prefs, [])
        for key in ("title", "author", "description", "why_this_week"):
            assert key in result, f"book missing key: {key}"

    def test_title_and_author_are_strings(self, book_response, family_prefs):
        from generators.book import generate_book
        with _patch_claude(self.MODULE, book_response):
            result = generate_book(family_prefs, [])
        assert isinstance(result["title"], str)
        assert isinstance(result["author"], str)

    def test_no_crash_with_large_seen_list(self, book_response, family_prefs):
        from generators.book import generate_book
        seen = [f"Book {i}" for i in range(50)]
        with _patch_claude(self.MODULE, book_response):
            generate_book(family_prefs, seen)


# ---------------------------------------------------------------------------
# generate_restaurant
# ---------------------------------------------------------------------------

class TestGenerateRestaurant:
    MODULE = "generators.restaurant"

    def test_returns_required_keys(self, restaurant_response, family_prefs):
        from generators.restaurant import generate_restaurant
        with _patch_claude(self.MODULE, restaurant_response):
            result = generate_restaurant(family_prefs, [])
        for key in ("name", "cuisine", "description", "why_this_week"):
            assert key in result, f"restaurant missing key: {key}"

    def test_name_and_cuisine_are_strings(self, restaurant_response, family_prefs):
        from generators.restaurant import generate_restaurant
        with _patch_claude(self.MODULE, restaurant_response):
            result = generate_restaurant(family_prefs, [])
        assert isinstance(result["name"], str)
        assert isinstance(result["cuisine"], str)

    def test_must_order_is_list_if_present(self, restaurant_response, family_prefs):
        from generators.restaurant import generate_restaurant
        with _patch_claude(self.MODULE, restaurant_response):
            result = generate_restaurant(family_prefs, [])
        if "must_order" in result:
            assert isinstance(result["must_order"], list)

    def test_no_crash_with_empty_seen_list(self, restaurant_response, family_prefs):
        from generators.restaurant import generate_restaurant
        with _patch_claude(self.MODULE, restaurant_response):
            generate_restaurant(family_prefs, [])


# ---------------------------------------------------------------------------
# generate_papers
# ---------------------------------------------------------------------------

class TestGeneratePapers:
    MODULE = "generators.paper"

    def test_returns_list(self, paper_response, family_prefs):
        from generators.paper import generate_papers
        with patch(f"{self.MODULE}.fetch_papers_for_domain", return_value=[
            {"id": "2604.25225", "title": "Test Paper", "authors": ["A", "B"],
             "abstract": "Abstract text", "date": "2026-04-28",
             "url": "http://arxiv.org/abs/2604.25225v1", "categories": ["quant-ph"]},
        ]), _patch_claude(self.MODULE, paper_response):
            result = generate_papers(family_prefs, [])
        assert isinstance(result, list)

    def test_each_paper_has_required_keys(self, paper_response, family_prefs):
        from generators.paper import generate_papers
        with patch(f"{self.MODULE}.fetch_papers_for_domain", return_value=[
            {"id": "2604.25225", "title": "Test Paper", "authors": ["A", "B"],
             "abstract": "Abstract text", "date": "2026-04-28",
             "url": "http://arxiv.org/abs/2604.25225v1", "categories": ["quant-ph"]},
        ]), _patch_claude(self.MODULE, paper_response):
            result = generate_papers(family_prefs, [])
        for paper in result:
            for key in ("title", "authors", "url", "date", "arxiv_id", "domain", "summary", "why_read"):
                assert key in paper, f"paper missing key: {key}"

    def test_filters_seen_papers(self, paper_response, family_prefs):
        from generators.paper import generate_papers
        # All candidates are already seen — should get empty results
        with patch(f"{self.MODULE}.fetch_papers_for_domain", return_value=[
            {"id": "2604.25225", "title": "Test Paper", "authors": ["A"],
             "abstract": "Abstract", "date": "2026-04-28",
             "url": "http://arxiv.org/abs/2604.25225v1", "categories": ["quant-ph"]},
        ]), _patch_claude(self.MODULE, paper_response):
            result = generate_papers(family_prefs, ["2604.25225"])
        # No unseen candidates — no Claude call — empty result
        assert result == []

    def test_returns_empty_when_arxiv_fails(self, family_prefs):
        from generators.paper import generate_papers
        with patch(f"{self.MODULE}.fetch_papers_for_domain", return_value=[]):
            result = generate_papers(family_prefs, [])
        assert result == []
