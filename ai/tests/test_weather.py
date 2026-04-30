"""
Tests for weather.py
Covers: fetch_weather — successful parse, network errors, bad JSON, city param
"""
import json
import io
import pytest
from unittest.mock import patch, MagicMock

from weather import fetch_weather


VALID_WTTR_RESPONSE = {
    "current_condition": [
        {
            "temp_F": "68",
            "temp_C": "20",
            "weatherDesc": [{"value": "Partly cloudy"}],
        }
    ]
}


def _make_urlopen_mock(payload: dict):
    """Return a mock for urllib.request.urlopen that yields payload as JSON."""
    mock_response = MagicMock()
    mock_response.read.return_value = json.dumps(payload).encode()
    mock_response.__enter__ = lambda s: s
    mock_response.__exit__ = MagicMock(return_value=False)
    return mock_response


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_fetch_weather_parses_temp_f():
    with patch("urllib.request.urlopen", return_value=_make_urlopen_mock(VALID_WTTR_RESPONSE)):
        result = fetch_weather("Campbell+CA")
    assert result["temp_f"] == "68"


def test_fetch_weather_parses_temp_c():
    with patch("urllib.request.urlopen", return_value=_make_urlopen_mock(VALID_WTTR_RESPONSE)):
        result = fetch_weather("Campbell+CA")
    assert result["temp_c"] == "20"


def test_fetch_weather_parses_description():
    with patch("urllib.request.urlopen", return_value=_make_urlopen_mock(VALID_WTTR_RESPONSE)):
        result = fetch_weather("Campbell+CA")
    assert result["desc"] == "Partly cloudy"


def test_fetch_weather_returns_dict_with_all_keys():
    with patch("urllib.request.urlopen", return_value=_make_urlopen_mock(VALID_WTTR_RESPONSE)):
        result = fetch_weather()
    assert set(result.keys()) == {"temp_f", "temp_c", "desc"}


# ---------------------------------------------------------------------------
# City parameter
# ---------------------------------------------------------------------------

def test_fetch_weather_default_city_is_campbell():
    """Default city used when no argument given — URL contains Campbell."""
    with patch("urllib.request.Request") as mock_req, \
         patch("urllib.request.urlopen", return_value=_make_urlopen_mock(VALID_WTTR_RESPONSE)):
        fetch_weather()
        url_arg = mock_req.call_args[0][0]
        assert "Campbell" in url_arg


def test_fetch_weather_custom_city_in_url():
    with patch("urllib.request.Request") as mock_req, \
         patch("urllib.request.urlopen", return_value=_make_urlopen_mock(VALID_WTTR_RESPONSE)):
        fetch_weather("San+Jose+CA")
        url_arg = mock_req.call_args[0][0]
        assert "San+Jose+CA" in url_arg


# ---------------------------------------------------------------------------
# Failure / fallback
# ---------------------------------------------------------------------------

def test_fetch_weather_returns_defaults_on_network_error():
    with patch("urllib.request.urlopen", side_effect=OSError("connection refused")):
        result = fetch_weather("Campbell+CA")
    assert result == {"temp_f": "?", "temp_c": "?", "desc": "unknown"}


def test_fetch_weather_returns_defaults_on_timeout():
    import urllib.error
    with patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
        result = fetch_weather("Campbell+CA")
    assert result == {"temp_f": "?", "temp_c": "?", "desc": "unknown"}


def test_fetch_weather_returns_defaults_on_bad_json():
    mock_response = MagicMock()
    mock_response.read.return_value = b"not valid json"
    mock_response.__enter__ = lambda s: s
    mock_response.__exit__ = MagicMock(return_value=False)
    with patch("urllib.request.urlopen", return_value=mock_response):
        result = fetch_weather("Campbell+CA")
    assert result == {"temp_f": "?", "temp_c": "?", "desc": "unknown"}


def test_fetch_weather_returns_defaults_on_missing_key():
    """Partial/unexpected JSON structure also falls back gracefully."""
    bad_payload = {"weather": []}  # missing current_condition
    with patch("urllib.request.urlopen", return_value=_make_urlopen_mock(bad_payload)):
        result = fetch_weather("Campbell+CA")
    assert result == {"temp_f": "?", "temp_c": "?", "desc": "unknown"}
