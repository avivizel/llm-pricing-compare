"""
Comprehensive Test Suite for fetchers/openai_fetcher.py

Tests cover:
- _parse_openai_pricing: HTML parsing logic
- fetch_openai_pricing: Complete fetch workflow
- Error handling and edge cases
"""

import pytest
from unittest.mock import Mock
from bs4 import BeautifulSoup

from fetchers.openai_fetcher import (
    fetch_openai_pricing,
    _parse_openai_pricing,
    OPENAI_PRICING_URL
)


# ============================================================================
# Tests for _parse_openai_pricing
# ============================================================================

class TestParseOpenAIPricing:
    """Test suite for _parse_openai_pricing function."""
    
    @pytest.mark.unit
    def test_parse_returns_none_placeholder(self, mock_soup):
        """Test that placeholder parser returns None."""
        result = _parse_openai_pricing(mock_soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_empty_soup(self):
        """Test parsing with empty BeautifulSoup object."""
        empty_soup = BeautifulSoup("", 'html.parser')
        result = _parse_openai_pricing(empty_soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_malformed_html(self):
        """Test parsing with malformed HTML."""
        malformed_html = "<html><body><div>Unclosed div"
        soup = BeautifulSoup(malformed_html, 'html.parser')
        result = _parse_openai_pricing(soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_none_input(self):
        """Test that parser handles None input gracefully."""
        # Placeholder parser returns None without raising error
        result = _parse_openai_pricing(None)  # type: ignore
        assert result is None


# ============================================================================
# Tests for fetch_openai_pricing
# ============================================================================

class TestFetchOpenAIPricing:
    """Test suite for fetch_openai_pricing function."""
    
    @pytest.mark.unit
    def test_successful_fetch_returns_none_placeholder(self, monkeypatch):
        """Test that fetch returns None when parser is placeholder."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is None
        mock_fetch.assert_called_once_with(OPENAI_PRICING_URL)
    
    @pytest.mark.unit
    def test_fetch_when_page_fetch_fails(self, monkeypatch):
        """Test when fetch_pricing_page returns None."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_verbose_mode(self, monkeypatch):
        """Test fetch with verbose logging enabled."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock logging.basicConfig
        mock_basic_config = Mock()
        monkeypatch.setattr("logging.basicConfig", mock_basic_config)
        
        result = fetch_openai_pricing(verbose=True)
        
        # Verify logging was configured
        mock_basic_config.assert_called_once()
    
    @pytest.mark.unit
    def test_fetch_handles_attribute_error(self, monkeypatch):
        """Test handling of AttributeError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_attribute_error(soup):
            raise AttributeError("Missing attribute")
        
        monkeypatch.setattr(
            "fetchers.openai_fetcher._parse_openai_pricing",
            raise_attribute_error
        )
        
        result = fetch_openai_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_key_error(self, monkeypatch):
        """Test handling of KeyError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_key_error(soup):
            raise KeyError("Missing key")
        
        monkeypatch.setattr(
            "fetchers.openai_fetcher._parse_openai_pricing",
            raise_key_error
        )
        
        result = fetch_openai_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_value_error(self, monkeypatch):
        """Test handling of ValueError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_value_error(soup):
            raise ValueError("Invalid value")
        
        monkeypatch.setattr(
            "fetchers.openai_fetcher._parse_openai_pricing",
            raise_value_error
        )
        
        result = fetch_openai_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_unexpected_exception(self, monkeypatch):
        """Test handling of unexpected exceptions."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_runtime_error(soup):
            raise RuntimeError("Unexpected error")
        
        monkeypatch.setattr(
            "fetchers.openai_fetcher._parse_openai_pricing",
            raise_runtime_error
        )
        
        result = fetch_openai_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_uses_correct_url(self, monkeypatch):
        """Test that correct URL is used for fetching."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        fetch_openai_pricing(verbose=False)
        
        mock_fetch.assert_called_once_with(OPENAI_PRICING_URL)
        assert OPENAI_PRICING_URL == "https://openai.com/api/pricing/"
    
    @pytest.mark.unit
    def test_fetch_returns_dict_when_successful(self, monkeypatch, sample_openai_pricing):
        """Test that successful fetch returns dict (not TypedDict)."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock parser to return sample data
        mock_parser = Mock(return_value=sample_openai_pricing)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert isinstance(result, dict)
        assert "models" in result


# ============================================================================
# Integration Tests
# ============================================================================

class TestOpenAIFetcherIntegration:
    """Integration tests for OpenAI fetcher."""
    
    @pytest.mark.integration
    def test_full_workflow_with_mock_parser(self, monkeypatch, sample_openai_pricing):
        """Test complete workflow with mocked parser."""
        html_content = """
        <html>
            <body>
                <table class="pricing-table">
                    <tr>
                        <td>GPT-4</td>
                        <td>$30.00</td>
                        <td>$15.00</td>
                        <td>$60.00</td>
                    </tr>
                </table>
            </body>
        </html>
        """
        
        mock_soup = BeautifulSoup(html_content, 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        mock_parser = Mock(return_value=sample_openai_pricing)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert "models" in result
        assert "gpt-4" in result["models"]
        
        gpt4_pricing = result["models"]["gpt-4"]
        assert gpt4_pricing["base_input"] == 30.0
        assert gpt4_pricing["cached_input"] == 15.0
        assert gpt4_pricing["output"] == 60.0
    
    @pytest.mark.integration
    def test_workflow_with_multiple_models(self, monkeypatch, sample_openai_pricing):
        """Test workflow with multiple OpenAI models."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        mock_parser = Mock(return_value=sample_openai_pricing)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert len(result["models"]) == 2
        assert "gpt-4" in result["models"]
        assert "gpt-3.5-turbo" in result["models"]


# ============================================================================
# Edge Case Tests
# ============================================================================

class TestOpenAIFetcherEdgeCases:
    """Test edge cases and boundary conditions."""
    
    @pytest.mark.unit
    def test_fetch_with_empty_pricing_data(self, monkeypatch):
        """Test when parser returns empty models dict."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        empty_data = {"models": {}}
        mock_parser = Mock(return_value=empty_data)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert result == empty_data
    
    @pytest.mark.unit
    def test_fetch_with_partial_model_data(self, monkeypatch):
        """Test with incomplete model pricing data."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        partial_data = {
            "models": {
                "gpt-4": {
                    "base_input": 30.0,
                    # Missing cached_input and output
                }
            }
        }
        
        mock_parser = Mock(return_value=partial_data)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert "models" in result
        assert "gpt-4" in result["models"]
    
    @pytest.mark.unit
    def test_fetch_with_unicode_model_names(self, monkeypatch):
        """Test handling of Unicode characters in model names."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        unicode_data = {
            "models": {
                "gpt-4-中文": {
                    "base_input": 30.0,
                    "cached_input": 15.0,
                    "output": 60.0
                }
            }
        }
        
        mock_parser = Mock(return_value=unicode_data)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert "gpt-4-中文" in result["models"]
    
    @pytest.mark.unit
    def test_fetch_with_extreme_price_values(self, monkeypatch):
        """Test handling of extreme price values."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        extreme_data = {
            "models": {
                "test-model": {
                    "base_input": 0.0001,  # Very small
                    "cached_input": 999999.99,  # Very large
                    "output": 0.0  # Zero
                }
            }
        }
        
        mock_parser = Mock(return_value=extreme_data)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert result["models"]["test-model"]["base_input"] == 0.0001
        assert result["models"]["test-model"]["cached_input"] == 999999.99
        assert result["models"]["test-model"]["output"] == 0.0
    
    @pytest.mark.unit
    def test_fetch_with_special_characters_in_model_names(self, monkeypatch):
        """Test model names with special characters."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        special_data = {
            "models": {
                "gpt-4-turbo-2024-04-09": {
                    "base_input": 10.0,
                    "cached_input": 5.0,
                    "output": 30.0
                },
                "gpt-3.5-turbo-16k": {
                    "base_input": 3.0,
                    "cached_input": 1.5,
                    "output": 4.0
                }
            }
        }
        
        mock_parser = Mock(return_value=special_data)
        monkeypatch.setattr("fetchers.openai_fetcher._parse_openai_pricing", mock_parser)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is not None
        assert "gpt-4-turbo-2024-04-09" in result["models"]
        assert "gpt-3.5-turbo-16k" in result["models"]


# ============================================================================
# Mock Network Tests
# ============================================================================

class TestOpenAIFetcherNetwork:
    """Test network-related scenarios."""
    
    @pytest.mark.unit
    def test_fetch_with_network_timeout(self, monkeypatch):
        """Test handling of network timeout."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_http_error(self, monkeypatch):
        """Test handling of HTTP errors."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.openai_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_openai_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.network
    @pytest.mark.slow
    def test_fetch_real_url_structure(self):
        """Test that the URL constant is properly formatted."""
        assert OPENAI_PRICING_URL.startswith("https://")
        assert "openai.com" in OPENAI_PRICING_URL
        assert "pricing" in OPENAI_PRICING_URL

# Made with Bob
