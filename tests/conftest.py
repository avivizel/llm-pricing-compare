"""
Pytest Configuration and Shared Fixtures

This module provides shared fixtures and configuration for all tests.
"""

import pytest
from unittest.mock import Mock, MagicMock
from bs4 import BeautifulSoup
import requests


@pytest.fixture
def mock_response():
    """Create a mock requests.Response object."""
    response = Mock(spec=requests.Response)
    response.status_code = 200
    response.text = "<html><body>Test content</body></html>"
    response.raise_for_status = Mock()
    return response


@pytest.fixture
def mock_soup():
    """Create a mock BeautifulSoup object with sample HTML."""
    html = """
    <html>
        <body>
            <table class="pricing-table">
                <tr>
                    <th>Model</th>
                    <th>Input Price</th>
                    <th>Output Price</th>
                </tr>
                <tr>
                    <td>test-model</td>
                    <td>$2.50 / 1M tokens</td>
                    <td>$10.00 / 1M tokens</td>
                </tr>
            </table>
        </body>
    </html>
    """
    return BeautifulSoup(html, 'html.parser')


@pytest.fixture
def sample_openai_pricing():
    """Sample OpenAI pricing data structure."""
    return {
        "models": {
            "gpt-4": {
                "base_input": 30.0,
                "cached_input": 15.0,
                "output": 60.0
            },
            "gpt-3.5-turbo": {
                "base_input": 0.5,
                "cached_input": 0.25,
                "output": 1.5
            }
        }
    }


@pytest.fixture
def sample_claude_pricing():
    """Sample Claude pricing data structure."""
    return {
        "models": {
            "claude-3-opus": {
                "base_input": 15.0,
                "cache_write_5m": 18.75,
                "cache_write_1h": 3.75,
                "cache_hit": 1.5,
                "output": 75.0
            },
            "claude-3-sonnet": {
                "base_input": 3.0,
                "cache_write_5m": 3.75,
                "cache_write_1h": 0.75,
                "cache_hit": 0.3,
                "output": 15.0
            }
        }
    }


@pytest.fixture
def sample_gemini_pricing():
    """Sample Gemini pricing data structure."""
    return {
        "models": {
            "gemini-1.5-pro": {
                "input_small": 1.25,
                "input_large": 2.50,
                "output_small": 5.00,
                "output_large": 10.00,
                "cache_price_small": 0.3125,
                "cache_price_large": 0.625,
                "cache_storage": 1.00,
                "free_tier": False
            },
            "gemini-1.5-flash": {
                "input_small": 0.075,
                "input_large": 0.15,
                "output_small": 0.30,
                "output_large": 0.60,
                "cache_price_small": 0.01875,
                "cache_price_large": 0.0375,
                "cache_storage": 1.00,
                "free_tier": True
            }
        }
    }


@pytest.fixture
def mock_requests_get(monkeypatch, mock_response):
    """Mock requests.get to return a successful response."""
    mock_get = Mock(return_value=mock_response)
    monkeypatch.setattr("requests.get", mock_get)
    return mock_get


@pytest.fixture
def mock_requests_timeout(monkeypatch):
    """Mock requests.get to raise a Timeout exception."""
    def raise_timeout(*args, **kwargs):
        raise requests.Timeout("Connection timeout")
    
    monkeypatch.setattr("requests.get", raise_timeout)


@pytest.fixture
def mock_requests_http_error(monkeypatch):
    """Mock requests.get to raise an HTTPError."""
    def raise_http_error(*args, **kwargs):
        response = Mock()
        response.status_code = 404
        error = requests.HTTPError("404 Not Found")
        error.response = response
        raise error
    
    monkeypatch.setattr("requests.get", raise_http_error)


@pytest.fixture
def mock_requests_connection_error(monkeypatch):
    """Mock requests.get to raise a ConnectionError."""
    def raise_connection_error(*args, **kwargs):
        raise requests.ConnectionError("Failed to establish connection")
    
    monkeypatch.setattr("requests.get", raise_connection_error)


@pytest.fixture
def mock_logger(monkeypatch):
    """Mock the logger to capture log messages."""
    mock_log = MagicMock()
    monkeypatch.setattr("fetchers.base.logger", mock_log)
    return mock_log


@pytest.fixture
def temp_pricing_file(tmp_path):
    """Create a temporary pricing.json file for testing."""
    pricing_file = tmp_path / "pricing.json"
    return pricing_file


@pytest.fixture
def sample_pricing_json():
    """Sample complete pricing.json structure."""
    return {
        "last_updated": "2024-01-15T10:30:00Z",
        "version": "1.0",
        "source": "Automated fetch from vendor websites",
        "vendors": {
            "claude": {
                "models": {
                    "claude-3-opus": {
                        "base_input": 15.0,
                        "cache_write_5m": 18.75,
                        "cache_write_1h": 3.75,
                        "cache_hit": 1.5,
                        "output": 75.0
                    }
                }
            },
            "openai": {
                "models": {
                    "gpt-4": {
                        "base_input": 30.0,
                        "cached_input": 15.0,
                        "output": 60.0
                    }
                }
            },
            "gemini": {
                "models": {
                    "gemini-1.5-pro": {
                        "input_small": 1.25,
                        "input_large": 2.50,
                        "output_small": 5.00,
                        "output_large": 10.00,
                        "cache_price_small": 0.3125,
                        "cache_price_large": 0.625,
                        "cache_storage": 1.00,
                        "free_tier": False
                    }
                }
            }
        }
    }


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: Unit tests for individual functions"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests for complete workflows"
    )
    config.addinivalue_line(
        "markers", "network: Tests that require network access"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take significant time to run"
    )

# Made with Bob
