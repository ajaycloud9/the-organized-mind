"""
Tests for claude_client.py
Covers: call_claude — JSON parsing, markdown fence stripping,
        kwargs forwarding, tools param behaviour.
"""
import json
import pytest
from unittest.mock import patch, MagicMock

import claude_client
from claude_client import call_claude


def _make_message_mock(text: str):
    """Build a minimal mock resembling anthropic.types.Message."""
    content_block = MagicMock()
    content_block.type = "text"
    content_block.text = text
    msg = MagicMock()
    msg.content = [content_block]
    return msg


# ---------------------------------------------------------------------------
# JSON parsing
# ---------------------------------------------------------------------------

def test_call_claude_returns_parsed_json():
    payload = {"quote": "Hello", "author": "Test"}
    mock_msg = _make_message_mock(json.dumps(payload))
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg):
        result = call_claude("system", "prompt")
    assert result == payload


def test_call_claude_strips_markdown_json_fence():
    payload = {"word": "liminal"}
    raw = f"```json\n{json.dumps(payload)}\n```"
    mock_msg = _make_message_mock(raw)
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg):
        result = call_claude("system", "prompt")
    assert result == payload


def test_call_claude_strips_plain_code_fence():
    payload = {"word": "liminal"}
    raw = f"```\n{json.dumps(payload)}\n```"
    mock_msg = _make_message_mock(raw)
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg):
        result = call_claude("system", "prompt")
    assert result == payload


def test_call_claude_raises_on_invalid_json():
    mock_msg = _make_message_mock("this is not json at all")
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg):
        with pytest.raises(json.JSONDecodeError):
            call_claude("system", "prompt")


# ---------------------------------------------------------------------------
# Parameter forwarding
# ---------------------------------------------------------------------------

def test_call_claude_passes_temperature():
    payload = {"ok": True}
    mock_msg = _make_message_mock(json.dumps(payload))
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg) as mock_create:
        call_claude("system", "prompt", temperature=0.7)
    kwargs = mock_create.call_args[1]
    assert kwargs["temperature"] == 0.7


def test_call_claude_passes_max_tokens():
    payload = {"ok": True}
    mock_msg = _make_message_mock(json.dumps(payload))
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg) as mock_create:
        call_claude("system", "prompt", max_tokens=500)
    kwargs = mock_create.call_args[1]
    assert kwargs["max_tokens"] == 500


def test_call_claude_passes_system_and_messages():
    payload = {"ok": True}
    mock_msg = _make_message_mock(json.dumps(payload))
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg) as mock_create:
        call_claude("my system", "my prompt")
    kwargs = mock_create.call_args[1]
    assert kwargs["system"] == "my system"
    assert kwargs["messages"][0]["content"] == "my prompt"


# ---------------------------------------------------------------------------
# Tools param
# ---------------------------------------------------------------------------

def test_call_claude_tools_included_when_provided():
    payload = {"ok": True}
    mock_msg = _make_message_mock(json.dumps(payload))
    tools = [{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}]
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg) as mock_create:
        call_claude("system", "prompt", tools=tools)
    kwargs = mock_create.call_args[1]
    assert "tools" in kwargs
    assert kwargs["tools"] == tools


def test_call_claude_tools_not_sent_when_none():
    """tools=None must not add a 'tools' key to the API call."""
    payload = {"ok": True}
    mock_msg = _make_message_mock(json.dumps(payload))
    with patch.object(claude_client.client.messages, "create", return_value=mock_msg) as mock_create:
        call_claude("system", "prompt", tools=None)
    kwargs = mock_create.call_args[1]
    assert "tools" not in kwargs


# ---------------------------------------------------------------------------
# Multi-block content (e.g. tool_use interleaved with text)
# ---------------------------------------------------------------------------

def test_call_claude_concatenates_multiple_text_blocks():
    """If response has multiple text blocks, they are joined before parsing."""
    payload = {"merged": True}
    half1 = json.dumps(payload)[:5]
    half2 = json.dumps(payload)[5:]

    block1 = MagicMock()
    block1.type = "text"
    block1.text = half1

    block2 = MagicMock()
    block2.type = "text"
    block2.text = half2

    non_text = MagicMock()
    non_text.type = "tool_use"  # should be ignored

    msg = MagicMock()
    msg.content = [block1, non_text, block2]

    with patch.object(claude_client.client.messages, "create", return_value=msg):
        result = call_claude("system", "prompt")
    assert result == payload
