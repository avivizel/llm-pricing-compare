"""Tests for fetchers/arena_leaderboard_fetcher.py."""

import pytest
from unittest.mock import Mock

from fetchers.arena_leaderboard_fetcher import (
    fetch_arena_satisfaction,
    parse_arena_leaderboard,
)


SAMPLE_ARENA_PAYLOAD = {
    "meta": {"leaderboard": "code", "model_count": 3},
    "models": [
        {"rank": 4, "model": "qwen3.7-max-20260517", "score": 1541, "ci": 16},
        {"rank": 8, "model": "kimi-k2.6", "score": 1518, "ci": 10},
        {"rank": 6, "model": "glm-5.1", "score": 1533, "ci": 11},
        {"rank": 99, "model": "unknown-model-xyz", "score": 1200, "ci": 20},
    ],
}


@pytest.mark.unit
def test_parse_arena_leaderboard_maps_known_models():
    result = parse_arena_leaderboard(SAMPLE_ARENA_PAYLOAD)

    qwen = result["model_overrides"]["qwen"]["Qwen3.7 Max Preview"]
    assert qwen["arena_rank"] == 4
    assert qwen["arena_score"] == 1541
    assert qwen["arena_margin"] == 16
    assert "Arena rank #4" in qwen["summary"]

    kimi = result["model_overrides"]["kimi"]["Kimi K2.6"]
    assert kimi["arena_score"] == 1518

    glm = result["model_overrides"]["glm"]["GLM 5.1"]
    assert glm["arena_rank"] == 6


@pytest.mark.unit
def test_parse_arena_leaderboard_skips_unknown_models():
    payload = {"models": [{"rank": 1, "model": "totally-unknown", "score": 1500}]}
    assert parse_arena_leaderboard(payload) == {}


@pytest.mark.unit
def test_fetch_arena_success(monkeypatch):
    mock_response = Mock()
    mock_response.raise_for_status = Mock()
    mock_response.json = Mock(return_value=SAMPLE_ARENA_PAYLOAD)
    monkeypatch.setattr(
        "fetchers.arena_leaderboard_fetcher.requests.get",
        Mock(return_value=mock_response),
    )
    result = fetch_arena_satisfaction(verbose=False)
    assert result is not None
    assert "qwen" in result["model_overrides"]


@pytest.mark.unit
def test_fetch_arena_network_failure(monkeypatch):
    import requests

    monkeypatch.setattr(
        "fetchers.arena_leaderboard_fetcher.requests.get",
        Mock(side_effect=requests.RequestException("timeout")),
    )
    assert fetch_arena_satisfaction(verbose=False) is None
