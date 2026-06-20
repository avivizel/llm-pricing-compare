"""
Comprehensive Test Suite for fetchers/claude_fetcher.py

Tests cover:
- _parse_claude_pricing: HTML parsing logic
- fetch_claude_pricing: Complete fetch workflow
- Error handling and edge cases
"""

import pytest
from unittest.mock import Mock, patch
from bs4 import BeautifulSoup

from fetchers.claude_fetcher import (
    fetch_claude_pricing,
    _parse_claude_pricing,
    CLAUDE_PRICING_URL
)


# ============================================================================
# Tests for _parse_claude_pricing
# ============================================================================

class TestParseClaudePricing:
    """Test suite for _parse_claude_pricing function."""
    
    @pytest.mark.unit
    def test_parse_returns_none_placeholder(self, mock_soup):
        """Test that placeholder parser returns None."""
        result = _parse_claude_pricing(mock_soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_empty_soup(self):
        """Test parsing with empty BeautifulSoup object."""
        empty_soup = BeautifulSoup("", 'html.parser')
        result = _parse_claude_pricing(empty_soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_malformed_html(self):
        """Test parsing with malformed HTML."""
        malformed_html = "<html><body><div>Unclosed div"
        soup = BeautifulSoup(malformed_html, 'html.parser')
        result = _parse_claude_pricing(soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_none_input(self):
        """Test that parser handles None input gracefully."""
        # Placeholder parser returns None without raising error
        result = _parse_claude_pricing(None)  # type: ignore
        assert result is None


# ============================================================================
# Tests for fetch_claude_pricing
# ============================================================================

class TestFetchClaudePricing:
    """Test suite for fetch_claude_pricing function."""
    
    @pytest.mark.unit
    def test_successful_fetch_returns_none_placeholder(self, monkeypatch):
        """Test that fetch returns None when parser is placeholder."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is None
        mock_fetch.assert_called_once_with(CLAUDE_PRICING_URL)
    
    @pytest.mark.unit
    def test_fetch_when_page_fetch_fails(self, monkeypatch):
        """Test when fetch_pricing_page returns None."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_verbose_mode(self, monkeypatch):
        """Test fetch with verbose logging enabled."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock logging.basicConfig
        mock_basic_config = Mock()
        monkeypatch.setattr("logging.basicConfig", mock_basic_config)
        
        result = fetch_claude_pricing(verbose=True)
        
        # Verify logging was configured
        mock_basic_config.assert_called_once()
    
    @pytest.mark.unit
    def test_fetch_handles_attribute_error(self, monkeypatch):
        """Test handling of AttributeError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock parser to raise AttributeError
        def raise_attribute_error(soup):
            raise AttributeError("Missing attribute")
        
        monkeypatch.setattr(
            "fetchers.claude_fetcher._parse_claude_pricing",
            raise_attribute_error
        )
        
        result = fetch_claude_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_key_error(self, monkeypatch):
        """Test handling of KeyError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_key_error(soup):
            raise KeyError("Missing key")
        
        monkeypatch.setattr(
            "fetchers.claude_fetcher._parse_claude_pricing",
            raise_key_error
        )
        
        result = fetch_claude_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_value_error(self, monkeypatch):
        """Test handling of ValueError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_value_error(soup):
            raise ValueError("Invalid value")
        
        monkeypatch.setattr(
            "fetchers.claude_fetcher._parse_claude_pricing",
            raise_value_error
        )
        
        result = fetch_claude_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_unexpected_exception(self, monkeypatch):
        """Test handling of unexpected exceptions."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_runtime_error(soup):
            raise RuntimeError("Unexpected error")
        
        monkeypatch.setattr(
            "fetchers.claude_fetcher._parse_claude_pricing",
            raise_runtime_error
        )
        
        result = fetch_claude_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_uses_correct_url(self, monkeypatch):
        """Test that correct URL is used for fetching."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        fetch_claude_pricing(verbose=False)
        
        mock_fetch.assert_called_once_with(CLAUDE_PRICING_URL)
        assert CLAUDE_PRICING_URL == "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching"
    
    @pytest.mark.unit
    def test_fetch_returns_dict_when_successful(self, monkeypatch, sample_claude_pricing):
        """Test that successful fetch returns dict (not TypedDict)."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock parser to return sample data
        mock_parser = Mock(return_value=sample_claude_pricing)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is not None
        assert isinstance(result, dict)
        assert "models" in result


# ============================================================================
# Integration Tests
# ============================================================================

class TestClaudeFetcherIntegration:
    """Integration tests for Claude fetcher."""
    
    @pytest.mark.integration
    def test_full_workflow_with_mock_parser(self, monkeypatch, sample_claude_pricing):
        """Test complete workflow with mocked parser."""
        # Create realistic HTML
        html_content = """
        <html>
            <body>
                <div class="pricing-section">
                    <h3>Claude 3 Opus</h3>
                    <span class="price">$15.00</span>
                    <span class="price">$18.75</span>
                    <span class="price">$3.75</span>
                    <span class="price">$1.50</span>
                    <span class="price">$75.00</span>
                </div>
            </body>
        </html>
        """
        
        mock_soup = BeautifulSoup(html_content, 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        # Use sample pricing data
        mock_parser = Mock(return_value=sample_claude_pricing)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is not None
        assert "models" in result
        assert "claude-3-opus" in result["models"]
        
        opus_pricing = result["models"]["claude-3-opus"]
        assert opus_pricing["base_input"] == 15.0
        assert opus_pricing["cache_write_5m"] == 18.75
        assert opus_pricing["cache_write_1h"] == 3.75
        assert opus_pricing["cache_hit"] == 1.5
        assert opus_pricing["output"] == 75.0
    
    @pytest.mark.integration
    def test_workflow_with_multiple_models(self, monkeypatch, sample_claude_pricing):
        """Test workflow with multiple Claude models."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        mock_parser = Mock(return_value=sample_claude_pricing)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is not None
        assert len(result["models"]) == 2
        assert "claude-3-opus" in result["models"]
        assert "claude-3-sonnet" in result["models"]


# ============================================================================
# Edge Case Tests
# ============================================================================

class TestClaudeFetcherEdgeCases:
    """Test edge cases and boundary conditions."""
    
    @pytest.mark.unit
    def test_fetch_with_empty_pricing_data(self, monkeypatch):
        """Test when parser returns empty models dict."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        empty_data = {"models": {}}
        mock_parser = Mock(return_value=empty_data)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        # Empty dict is truthy, so should return the data
        assert result is not None
        assert result == empty_data
    
    @pytest.mark.unit
    def test_fetch_with_partial_model_data(self, monkeypatch):
        """Test with incomplete model pricing data."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        partial_data = {
            "models": {
                "claude-3-opus": {
                    "base_input": 15.0,
                    # Missing other fields
                }
            }
        }
        
        mock_parser = Mock(return_value=partial_data)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is not None
        assert "models" in result
        assert "claude-3-opus" in result["models"]
    
    @pytest.mark.unit
    def test_fetch_with_unicode_model_names(self, monkeypatch):
        """Test handling of Unicode characters in model names."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        unicode_data = {
            "models": {
                "claude-3-opus-日本語": {
                    "base_input": 15.0,
                    "cache_write_5m": 18.75,
                    "cache_write_1h": 3.75,
                    "cache_hit": 1.5,
                    "output": 75.0
                }
            }
        }
        
        mock_parser = Mock(return_value=unicode_data)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is not None
        assert "claude-3-opus-日本語" in result["models"]
    
    @pytest.mark.unit
    def test_fetch_with_extreme_price_values(self, monkeypatch):
        """Test handling of extreme price values."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        extreme_data = {
            "models": {
                "test-model": {
                    "base_input": 0.0001,  # Very small
                    "cache_write_5m": 999999.99,  # Very large
                    "cache_write_1h": 0.0,  # Zero
                    "cache_hit": 1.5,
                    "output": 75.0
                }
            }
        }
        
        mock_parser = Mock(return_value=extreme_data)
        monkeypatch.setattr("fetchers.claude_fetcher._parse_claude_pricing", mock_parser)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is not None
        assert result["models"]["test-model"]["base_input"] == 0.0001
        assert result["models"]["test-model"]["cache_write_5m"] == 999999.99
        assert result["models"]["test-model"]["cache_write_1h"] == 0.0


# ============================================================================
# Mock Network Tests
# ============================================================================

class TestClaudeFetcherNetwork:
    """Test network-related scenarios."""
    
    @pytest.mark.unit
    def test_fetch_with_network_timeout(self, monkeypatch):
        """Test handling of network timeout."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_http_error(self, monkeypatch):
        """Test handling of HTTP errors."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.claude_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_claude_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.network
    @pytest.mark.slow
    def test_fetch_real_url_structure(self):
        """Test that the URL constant is properly formatted."""
        assert CLAUDE_PRICING_URL.startswith("https://")
        assert "docs.anthropic.com" in CLAUDE_PRICING_URL
        assert "prompt-caching" in CLAUDE_PRICING_URL

# Made with Bob
