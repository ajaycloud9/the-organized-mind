"""
Tests for ai-sync.py
Covers: load_previous, load_step_data, safe_call, run() integration

run() integration test mocks every external call (Claude, weather, file I/O
for output) and verifies the output JSON contains all expected keys.
"""
import json
import os
import pytest
from unittest.mock import patch, MagicMock


# ---------------------------------------------------------------------------
# load_previous
# ---------------------------------------------------------------------------

class TestLoadPrevious:
    def test_returns_dict_when_file_exists(self, tmp_path):
        import ai_sync
        data = {"quote": {"text": "hello"}, "word_ajay": {"word": "test"}}
        out = tmp_path / "ai-data.json"
        out.write_text(json.dumps(data))
        with patch.object(ai_sync, "OUTPUT_PATH", str(out)):
            result = ai_sync.load_previous()
        assert result == data

    def test_returns_empty_dict_when_file_missing(self, tmp_path):
        import ai_sync
        missing = str(tmp_path / "nonexistent.json")
        with patch.object(ai_sync, "OUTPUT_PATH", missing):
            result = ai_sync.load_previous()
        assert result == {}

    def test_returns_empty_dict_on_corrupt_json(self, tmp_path):
        import ai_sync
        bad = tmp_path / "bad.json"
        bad.write_text("{not json{{")
        with patch.object(ai_sync, "OUTPUT_PATH", str(bad)):
            result = ai_sync.load_previous()
        assert result == {}


# ---------------------------------------------------------------------------
# load_step_data
# ---------------------------------------------------------------------------

class TestLoadStepData:
    def _write_data_json(self, tmp_path, payload: dict) -> str:
        p = tmp_path / "data.json"
        p.write_text(json.dumps(payload))
        return str(p)

    def test_parses_steps_for_person(self, tmp_path):
        import ai_sync
        data = {
            "ajay": {
                "steps": 9933,
                "steps_goal": 10000,
                "steps_history": [{"date": "Apr 28", "value": 9933}],
            }
        }
        path = self._write_data_json(tmp_path, data)
        with patch.object(ai_sync, "DATA_JSON_PATH", path):
            result = ai_sync.load_step_data("ajay")
        assert result["today"] == 9933
        assert result["goal"] == 10000
        assert len(result["history"]) == 1

    def test_returns_defaults_when_file_missing(self, tmp_path):
        import ai_sync
        missing = str(tmp_path / "no-data.json")
        with patch.object(ai_sync, "DATA_JSON_PATH", missing):
            result = ai_sync.load_step_data("ajay")
        assert result == {"today": 0, "goal": 10000, "history": []}

    def test_returns_defaults_on_corrupt_json(self, tmp_path):
        import ai_sync
        bad = tmp_path / "bad.json"
        bad.write_text("{invalid}")
        with patch.object(ai_sync, "DATA_JSON_PATH", str(bad)):
            result = ai_sync.load_step_data("ajay")
        assert result == {"today": 0, "goal": 10000, "history": []}

    def test_returns_defaults_when_person_missing_from_data(self, tmp_path):
        import ai_sync
        data = {"archana": {"steps": 5000}}
        path = self._write_data_json(tmp_path, data)
        with patch.object(ai_sync, "DATA_JSON_PATH", path):
            result = ai_sync.load_step_data("ajay")  # ajay not in data
        assert result["today"] == 0


# ---------------------------------------------------------------------------
# safe_call
# ---------------------------------------------------------------------------

class TestSafeCall:
    def test_returns_function_result_on_success(self):
        import ai_sync
        expected = {"word": "liminal"}
        result = ai_sync.safe_call(lambda: expected, "word_ajay", {})
        assert result == expected

    def test_returns_previous_value_on_exception(self):
        import ai_sync
        previous = {"word_ajay": {"word": "yesterday_word"}}

        def boom():
            raise RuntimeError("API down")

        result = ai_sync.safe_call(boom, "word_ajay", previous)
        assert result == {"word": "yesterday_word"}

    def test_returns_empty_dict_when_exception_and_no_fallback(self):
        import ai_sync

        def boom():
            raise RuntimeError("API down")

        result = ai_sync.safe_call(boom, "word_ajay", {})
        assert result == {}

    def test_passes_args_to_function(self):
        import ai_sync
        received = []

        def capture(*args, **kwargs):
            received.extend(args)
            return {"ok": True}

        ai_sync.safe_call(capture, "key", {}, "arg1", "arg2")
        assert received == ["arg1", "arg2"]


# ---------------------------------------------------------------------------
# run() — full integration (all external I/O mocked)
# ---------------------------------------------------------------------------

REQUIRED_OUTPUT_KEYS = [
    "generated_at", "date",
    "roles_ajay", "roles_archana",
    "word_history_ajay", "word_history_archana",
    "quote",
    "word_ajay", "word_archana",
    "focus_ajay", "focus_archana",
    "health_ajay", "health_archana",
    "signal_ajay", "signal_archana",
    "movie", "book", "restaurant", "papers",
]


def _make_signal_list():
    return [
        {"headline": "h1", "source": "s1", "summary": "sum1", "why_it_matters": "w1",
         "category": "AI", "domain_tag": "tech"},
        {"headline": "h2", "source": "s2", "summary": "sum2", "why_it_matters": "w2",
         "category": "Hardware", "domain_tag": "infra"},
        {"headline": "h3", "source": "s3", "summary": "sum3", "why_it_matters": "w3",
         "category": "Quantum", "domain_tag": "science"},
    ]


def _mock_generators(monkeypatch, word_resp, focus_resp, health_resp,
                     quote_resp, signal_list, movie_resp, book_resp, rest_resp):
    """Patch every generator function in the ai_sync namespace."""
    import ai_sync
    monkeypatch.setattr(ai_sync, "generate_quote",
                        lambda *a, **kw: quote_resp)
    monkeypatch.setattr(ai_sync, "generate_word",
                        lambda *a, **kw: word_resp)
    monkeypatch.setattr(ai_sync, "generate_focus",
                        lambda *a, **kw: focus_resp)
    monkeypatch.setattr(ai_sync, "generate_health",
                        lambda *a, **kw: health_resp)
    monkeypatch.setattr(ai_sync, "generate_signal",
                        lambda *a, **kw: signal_list)
    monkeypatch.setattr(ai_sync, "generate_movie",
                        lambda *a, **kw: movie_resp)
    monkeypatch.setattr(ai_sync, "generate_book",
                        lambda *a, **kw: book_resp)
    monkeypatch.setattr(ai_sync, "generate_restaurant",
                        lambda *a, **kw: rest_resp)
    monkeypatch.setattr(ai_sync, "generate_papers",
                        lambda *a, **kw: [])


class TestRun:
    def test_run_writes_output_json_with_all_keys(
        self, tmp_path, monkeypatch,
        quote_response, word_response, focus_response, health_response,
        signal_response, movie_response, book_response, restaurant_response,
        sample_weather,
    ):
        import ai_sync

        out_file = tmp_path / "ai-data.json"
        data_file = tmp_path / "data.json"
        data_file.write_text(json.dumps({
            "ajay": {"steps": 9933, "steps_goal": 10000, "steps_history": []},
            "archana": {"steps": 18567, "steps_goal": 10000, "steps_history": []},
        }))

        monkeypatch.setattr(ai_sync, "OUTPUT_PATH", str(out_file))
        monkeypatch.setattr(ai_sync, "DATA_JSON_PATH", str(data_file))
        monkeypatch.setattr(ai_sync, "fetch_weather", lambda *a, **kw: sample_weather)
        # Suppress seen-list writes to tmp_path
        monkeypatch.setattr(ai_sync, "append_seen", lambda *a, **kw: None)
        monkeypatch.setattr(ai_sync, "load_seen", lambda *a, **kw: [])

        _mock_generators(
            monkeypatch,
            word_response, focus_response, health_response,
            quote_response, signal_response,
            movie_response, book_response, restaurant_response,
        )

        # Force Monday so entertainment branch runs
        with patch("ai_sync.datetime") as mock_dt:
            mock_now = MagicMock()
            mock_now.strftime.return_value = "Monday, April 27 2026"
            mock_now.weekday.return_value = 0
            mock_now.isoformat.return_value = "2026-04-27T06:03:00"
            mock_dt.now.return_value = mock_now
            ai_sync.run()

        assert out_file.exists(), "ai-data.json was not written"
        output = json.loads(out_file.read_text())
        for key in REQUIRED_OUTPUT_KEYS:
            assert key in output, f"run() output missing key: {key}"

    def test_run_non_monday_skips_entertainment_generation(
        self, tmp_path, monkeypatch,
        quote_response, word_response, focus_response, health_response,
        signal_response, movie_response, book_response, restaurant_response,
        sample_weather,
    ):
        """On non-Monday, movie/book/restaurant come from previous — generators not called."""
        import ai_sync

        out_file = tmp_path / "ai-data.json"
        data_file = tmp_path / "data.json"
        data_file.write_text(json.dumps({}))

        previous_movie = {"title": "Old Movie", "year": "2020"}
        prev_file = tmp_path / "prev.json"
        prev_file.write_text(json.dumps({"movie": previous_movie, "book": {}, "restaurant": {}}))

        monkeypatch.setattr(ai_sync, "OUTPUT_PATH", str(out_file))
        monkeypatch.setattr(ai_sync, "DATA_JSON_PATH", str(data_file))
        monkeypatch.setattr(ai_sync, "fetch_weather", lambda *a, **kw: sample_weather)
        monkeypatch.setattr(ai_sync, "append_seen", lambda *a, **kw: None)
        monkeypatch.setattr(ai_sync, "load_seen", lambda *a, **kw: [])

        movie_called = []

        def track_movie(*a, **kw):
            movie_called.append(True)
            return movie_response

        monkeypatch.setattr(ai_sync, "generate_movie", track_movie)
        monkeypatch.setattr(ai_sync, "generate_quote", lambda *a, **kw: quote_response)
        monkeypatch.setattr(ai_sync, "generate_word", lambda *a, **kw: word_response)
        monkeypatch.setattr(ai_sync, "generate_focus", lambda *a, **kw: focus_response)
        monkeypatch.setattr(ai_sync, "generate_health", lambda *a, **kw: health_response)
        monkeypatch.setattr(ai_sync, "generate_signal", lambda *a, **kw: signal_response)
        monkeypatch.setattr(ai_sync, "generate_book", lambda *a, **kw: book_response)
        monkeypatch.setattr(ai_sync, "generate_restaurant", lambda *a, **kw: restaurant_response)
        monkeypatch.setattr(ai_sync, "generate_papers", lambda *a, **kw: [])

        with patch("ai_sync.datetime") as mock_dt:
            mock_now = MagicMock()
            mock_now.strftime.return_value = "Wednesday, April 29 2026"
            mock_now.weekday.return_value = 2
            mock_now.isoformat.return_value = "2026-04-29T06:03:00"
            mock_dt.now.return_value = mock_now
            ai_sync.run()

        assert not movie_called, "generate_movie should NOT be called on non-Monday"

    def test_run_safe_call_fallback_on_generator_failure(
        self, tmp_path, monkeypatch,
        quote_response, word_response, focus_response, health_response,
        signal_response, movie_response, book_response, restaurant_response,
        sample_weather,
    ):
        """If a generator raises, safe_call returns previous value — run() still completes."""
        import ai_sync

        out_file = tmp_path / "ai-data.json"
        data_file = tmp_path / "data.json"
        data_file.write_text(json.dumps({}))

        # Previous has a quote so fallback works
        prev_quote = {"quote": "Old quote", "author": "Old Author",
                      "author_context": "", "domain": "Test", "why_today": ""}
        prev_file = tmp_path / "output" / "ai-data.json"
        prev_file.parent.mkdir(parents=True, exist_ok=True)
        prev_file.write_text(json.dumps({"quote": prev_quote}))

        monkeypatch.setattr(ai_sync, "OUTPUT_PATH", str(out_file))
        monkeypatch.setattr(ai_sync, "DATA_JSON_PATH", str(data_file))
        monkeypatch.setattr(ai_sync, "fetch_weather", lambda *a, **kw: sample_weather)
        monkeypatch.setattr(ai_sync, "append_seen", lambda *a, **kw: None)
        monkeypatch.setattr(ai_sync, "load_seen", lambda *a, **kw: [])

        def failing_quote(*a, **kw):
            raise RuntimeError("Claude API error")

        monkeypatch.setattr(ai_sync, "generate_quote", failing_quote)
        monkeypatch.setattr(ai_sync, "generate_word", lambda *a, **kw: word_response)
        monkeypatch.setattr(ai_sync, "generate_focus", lambda *a, **kw: focus_response)
        monkeypatch.setattr(ai_sync, "generate_health", lambda *a, **kw: health_response)
        monkeypatch.setattr(ai_sync, "generate_signal", lambda *a, **kw: signal_response)
        monkeypatch.setattr(ai_sync, "generate_movie", lambda *a, **kw: movie_response)
        monkeypatch.setattr(ai_sync, "generate_book", lambda *a, **kw: book_response)
        monkeypatch.setattr(ai_sync, "generate_restaurant", lambda *a, **kw: restaurant_response)
        monkeypatch.setattr(ai_sync, "generate_papers", lambda *a, **kw: [])

        with patch("ai_sync.datetime") as mock_dt:
            mock_now = MagicMock()
            mock_now.strftime.return_value = "Wednesday, April 29 2026"
            mock_now.weekday.return_value = 2
            mock_now.isoformat.return_value = "2026-04-29T06:03:00"
            mock_dt.now.return_value = mock_now
            ai_sync.run()  # must not raise

        assert out_file.exists()
        output = json.loads(out_file.read_text())
        assert "quote" in output  # fallback value (empty {})
