"""HTTP integration tests for GET /api/models."""

from __future__ import annotations

import json
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from pricing_store import save_pricing
from serve import create_handler


def _fetch_json(url: str) -> tuple[int, dict]:
    try:
        with urlopen(url, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8")
        return exc.code, json.loads(body)


@pytest.fixture
def api_server(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    save_pricing(
        {
            "last_updated": "2026-06-20T12:00:00+00:00",
            "vendors": {
                "claude": {
                    "models": {
                        "Opus 4.8": {"base_input": 5.0, "output": 25.0},
                    }
                }
            },
        },
        pricing_file,
    )

    handler = create_handler(pricing_path=pricing_file)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address
    base_url = f"http://{host}:{port}"

    yield base_url, pricing_file

    server.shutdown()
    server.server_close()


@pytest.mark.unit
def test_get_api_models_returns_200(api_server):
    base_url, _ = api_server
    status, body = _fetch_json(f"{base_url}/api/models")

    assert status == 200
    assert isinstance(body["models"], list)
    assert body["count"] == 1


@pytest.mark.unit
def test_get_api_models_response_shape(api_server):
    base_url, _ = api_server
    _, body = _fetch_json(f"{base_url}/api/models")

    required = {"vendor_key", "provider_name", "model_name", "base_input", "output"}
    assert body["count"] == len(body["models"])
    assert required.issubset(body["models"][0].keys())
    assert body["last_updated"] == "2026-06-20T12:00:00+00:00"


@pytest.mark.unit
def test_get_api_models_empty_database(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    pricing_file.write_text(json.dumps({"vendors": {}}), encoding="utf-8")

    handler = create_handler(pricing_path=pricing_file)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address

    try:
        status, body = _fetch_json(f"http://{host}:{port}/api/models")
        assert status == 200
        assert body["models"] == []
        assert body["count"] == 0
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.unit
def test_get_api_models_database_error(tmp_path):
    handler = create_handler(pricing_path=tmp_path / "missing.json")
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address

    try:
        status, body = _fetch_json(f"http://{host}:{port}/api/models")
        assert status == 500
        assert body["models"] == []
        assert body["error"]
    finally:
        server.shutdown()
        server.server_close()


@pytest.mark.unit
def test_get_api_models_concurrent_requests(api_server):
    base_url, _ = api_server
    url = f"{base_url}/api/models"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: _fetch_json(url), range(2)))

    for status, body in results:
        assert status == 200
        assert body["count"] == 1


@pytest.mark.unit
def test_get_api_models_with_satisfaction_merged(tmp_path):
    pricing_file = tmp_path / "pricing.json"
    save_pricing(
        {
            "vendors": {
                "deepseek": {
                    "models": {
                        "DeepSeek V4 Flash": {"base_input": 0.14, "output": 0.28},
                    }
                }
            }
        },
        pricing_file,
    )

    handler = create_handler(pricing_path=pricing_file)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address

    try:
        status, body = _fetch_json(f"http://{host}:{port}/api/models")
        assert status == 200
        assert body["models"][0]["model_name"] == "DeepSeek V4 Flash"
    finally:
        server.shutdown()
        server.server_close()
