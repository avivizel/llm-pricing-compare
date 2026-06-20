"""
Comprehensive Test Suite for fetchers/gemini_fetcher.py

Tests cover:
- _parse_gemini_pricing: HTML parsing logic
- fetch_gemini_pricing: Complete fetch workflow
- Error handling and edge cases
- Gemini-specific features (tiered pricing, free tier)
"""

import pytest
from unittest.mock import Mock
from bs4 import BeautifulSoup

from fetchers.gemini_fetcher import (
    fetch_gemini_pricing,
    _parse_gemini_pricing,
    GEMINI_PRICING_URL
)


# ============================================================================
# Tests for _parse_gemini_pricing
# ============================================================================

class TestParseGeminiPricing:
    """Test suite for _parse_gemini_pricing function."""
    
    @pytest.mark.unit
    def test_parse_returns_none_placeholder(self, mock_soup):
        """Test that placeholder parser returns None."""
        result = _parse_gemini_pricing(mock_soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_empty_soup(self):
        """Test parsing with empty BeautifulSoup object."""
        empty_soup = BeautifulSoup("", 'html.parser')
        result = _parse_gemini_pricing(empty_soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_malformed_html(self):
        """Test parsing with malformed HTML."""
        malformed_html = "<html><body><div>Unclosed div"
        soup = BeautifulSoup(malformed_html, 'html.parser')
        result = _parse_gemini_pricing(soup)
        assert result is None
    
    @pytest.mark.unit
    def test_parse_with_none_input(self):
        """Test that parser handles None input gracefully."""
        # Placeholder parser returns None without raising error
        result = _parse_gemini_pricing(None)  # type: ignore
        assert result is None


# ============================================================================
# Tests for fetch_gemini_pricing
# ============================================================================

class TestFetchGeminiPricing:
    """Test suite for fetch_gemini_pricing function."""
    
    @pytest.mark.unit
    def test_successful_fetch_returns_none_placeholder(self, monkeypatch):
        """Test that fetch returns None when parser is placeholder."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is None
        mock_fetch.assert_called_once_with(GEMINI_PRICING_URL)
    
    @pytest.mark.unit
    def test_fetch_when_page_fetch_fails(self, monkeypatch):
        """Test when fetch_pricing_page returns None."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_verbose_mode(self, monkeypatch):
        """Test fetch with verbose logging enabled."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock logging.basicConfig
        mock_basic_config = Mock()
        monkeypatch.setattr("logging.basicConfig", mock_basic_config)
        
        result = fetch_gemini_pricing(verbose=True)
        
        # Verify logging was configured
        mock_basic_config.assert_called_once()
    
    @pytest.mark.unit
    def test_fetch_handles_attribute_error(self, monkeypatch):
        """Test handling of AttributeError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_attribute_error(soup):
            raise AttributeError("Missing attribute")
        
        monkeypatch.setattr(
            "fetchers.gemini_fetcher._parse_gemini_pricing",
            raise_attribute_error
        )
        
        result = fetch_gemini_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_key_error(self, monkeypatch):
        """Test handling of KeyError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_key_error(soup):
            raise KeyError("Missing key")
        
        monkeypatch.setattr(
            "fetchers.gemini_fetcher._parse_gemini_pricing",
            raise_key_error
        )
        
        result = fetch_gemini_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_value_error(self, monkeypatch):
        """Test handling of ValueError during parsing."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_value_error(soup):
            raise ValueError("Invalid value")
        
        monkeypatch.setattr(
            "fetchers.gemini_fetcher._parse_gemini_pricing",
            raise_value_error
        )
        
        result = fetch_gemini_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_handles_unexpected_exception(self, monkeypatch):
        """Test handling of unexpected exceptions."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        def raise_runtime_error(soup):
            raise RuntimeError("Unexpected error")
        
        monkeypatch.setattr(
            "fetchers.gemini_fetcher._parse_gemini_pricing",
            raise_runtime_error
        )
        
        result = fetch_gemini_pricing(verbose=False)
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_uses_correct_url(self, monkeypatch):
        """Test that correct URL is used for fetching."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        fetch_gemini_pricing(verbose=False)
        
        mock_fetch.assert_called_once_with(GEMINI_PRICING_URL)
        assert GEMINI_PRICING_URL == "https://ai.google.dev/pricing"
    
    @pytest.mark.unit
    def test_fetch_returns_dict_when_successful(self, monkeypatch, sample_gemini_pricing):
        """Test that successful fetch returns dict (not TypedDict)."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        # Mock parser to return sample data
        mock_parser = Mock(return_value=sample_gemini_pricing)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert isinstance(result, dict)
        assert "models" in result


# ============================================================================
# Integration Tests
# ============================================================================

class TestGeminiFetcherIntegration:
    """Integration tests for Gemini fetcher."""
    
    @pytest.mark.integration
    def test_full_workflow_with_mock_parser(self, monkeypatch, sample_gemini_pricing):
        """Test complete workflow with mocked parser."""
        html_content = """
        <html>
            <body>
                <div class="pricing-section">
                    <h3>Gemini 1.5 Pro</h3>
                    <span class="price">$1.25</span>
                    <span class="price">$2.50</span>
                    <span class="price">$5.00</span>
                    <span class="price">$10.00</span>
                </div>
            </body>
        </html>
        """
        
        mock_soup = BeautifulSoup(html_content, 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        mock_parser = Mock(return_value=sample_gemini_pricing)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert "models" in result
        assert "gemini-1.5-pro" in result["models"]
        
        pro_pricing = result["models"]["gemini-1.5-pro"]
        assert pro_pricing["input_small"] == 1.25
        assert pro_pricing["input_large"] == 2.50
        assert pro_pricing["output_small"] == 5.00
        assert pro_pricing["output_large"] == 10.00
        assert pro_pricing["free_tier"] is False
    
    @pytest.mark.integration
    def test_workflow_with_multiple_models(self, monkeypatch, sample_gemini_pricing):
        """Test workflow with multiple Gemini models."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        mock_parser = Mock(return_value=sample_gemini_pricing)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert len(result["models"]) == 2
        assert "gemini-1.5-pro" in result["models"]
        assert "gemini-1.5-flash" in result["models"]
    
    @pytest.mark.integration
    def test_workflow_with_free_tier_model(self, monkeypatch, sample_gemini_pricing):
        """Test workflow with free tier model."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        mock_parser = Mock(return_value=sample_gemini_pricing)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        flash_pricing = result["models"]["gemini-1.5-flash"]
        assert flash_pricing["free_tier"] is True


# ============================================================================
# Edge Case Tests
# ============================================================================

class TestGeminiFetcherEdgeCases:
    """Test edge cases and boundary conditions."""
    
    @pytest.mark.unit
    def test_fetch_with_empty_pricing_data(self, monkeypatch):
        """Test when parser returns empty models dict."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        empty_data = {"models": {}}
        mock_parser = Mock(return_value=empty_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert result == empty_data
    
    @pytest.mark.unit
    def test_fetch_with_partial_model_data(self, monkeypatch):
        """Test with incomplete model pricing data."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        partial_data = {
            "models": {
                "gemini-1.5-pro": {
                    "input_small": 1.25,
                    "input_large": 2.50,
                    # Missing other fields
                }
            }
        }
        
        mock_parser = Mock(return_value=partial_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert "models" in result
        assert "gemini-1.5-pro" in result["models"]
    
    @pytest.mark.unit
    def test_fetch_with_tiered_pricing(self, monkeypatch):
        """Test Gemini's tiered pricing structure (≤128K vs >128K)."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        tiered_data = {
            "models": {
                "gemini-1.5-pro": {
                    "input_small": 1.25,  # ≤128K tokens
                    "input_large": 2.50,  # >128K tokens
                    "output_small": 5.00,
                    "output_large": 10.00,
                    "cache_price_small": 0.3125,
                    "cache_price_large": 0.625,
                    "cache_storage": 1.00,
                    "free_tier": False
                }
            }
        }
        
        mock_parser = Mock(return_value=tiered_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        model = result["models"]["gemini-1.5-pro"]
        assert model["input_small"] < model["input_large"]
        assert model["output_small"] < model["output_large"]
    
    @pytest.mark.unit
    def test_fetch_with_cache_storage_pricing(self, monkeypatch):
        """Test cache storage pricing field."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        cache_data = {
            "models": {
                "gemini-1.5-pro": {
                    "input_small": 1.25,
                    "input_large": 2.50,
                    "output_small": 5.00,
                    "output_large": 10.00,
                    "cache_price_small": 0.3125,
                    "cache_price_large": 0.625,
                    "cache_storage": 1.00,  # Per million tokens per hour
                    "free_tier": False
                }
            }
        }
        
        mock_parser = Mock(return_value=cache_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert result["models"]["gemini-1.5-pro"]["cache_storage"] == 1.00
    
    @pytest.mark.unit
    def test_fetch_with_unicode_model_names(self, monkeypatch):
        """Test handling of Unicode characters in model names."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        unicode_data = {
            "models": {
                "gemini-1.5-pro-日本語": {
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
        
        mock_parser = Mock(return_value=unicode_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert "gemini-1.5-pro-日本語" in result["models"]
    
    @pytest.mark.unit
    def test_fetch_with_extreme_price_values(self, monkeypatch):
        """Test handling of extreme price values."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        extreme_data = {
            "models": {
                "test-model": {
                    "input_small": 0.0001,  # Very small
                    "input_large": 999999.99,  # Very large
                    "output_small": 0.0,  # Zero
                    "output_large": 10.00,
                    "cache_price_small": 0.0,
                    "cache_price_large": 0.625,
                    "cache_storage": 1.00,
                    "free_tier": True
                }
            }
        }
        
        mock_parser = Mock(return_value=extreme_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert result["models"]["test-model"]["input_small"] == 0.0001
        assert result["models"]["test-model"]["input_large"] == 999999.99
        assert result["models"]["test-model"]["output_small"] == 0.0
    
    @pytest.mark.unit
    def test_fetch_with_free_tier_variations(self, monkeypatch):
        """Test different free_tier boolean values."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        mock_fetch = Mock(return_value=mock_soup)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        mixed_data = {
            "models": {
                "paid-model": {
                    "input_small": 1.25,
                    "input_large": 2.50,
                    "output_small": 5.00,
                    "output_large": 10.00,
                    "cache_price_small": 0.3125,
                    "cache_price_large": 0.625,
                    "cache_storage": 1.00,
                    "free_tier": False
                },
                "free-model": {
                    "input_small": 0.0,
                    "input_large": 0.0,
                    "output_small": 0.0,
                    "output_large": 0.0,
                    "cache_price_small": 0.0,
                    "cache_price_large": 0.0,
                    "cache_storage": 0.0,
                    "free_tier": True
                }
            }
        }
        
        mock_parser = Mock(return_value=mixed_data)
        monkeypatch.setattr("fetchers.gemini_fetcher._parse_gemini_pricing", mock_parser)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is not None
        assert result["models"]["paid-model"]["free_tier"] is False
        assert result["models"]["free-model"]["free_tier"] is True


# ============================================================================
# Mock Network Tests
# ============================================================================

class TestGeminiFetcherNetwork:
    """Test network-related scenarios."""
    
    @pytest.mark.unit
    def test_fetch_with_network_timeout(self, monkeypatch):
        """Test handling of network timeout."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_http_error(self, monkeypatch):
        """Test handling of HTTP errors."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("fetchers.gemini_fetcher.fetch_pricing_page", mock_fetch)
        
        result = fetch_gemini_pricing(verbose=False)
        
        assert result is None
    
    @pytest.mark.network
    @pytest.mark.slow
    def test_fetch_real_url_structure(self):
        """Test that the URL constant is properly formatted."""
        assert GEMINI_PRICING_URL.startswith("https://")
        assert "google.dev" in GEMINI_PRICING_URL or "google.com" in GEMINI_PRICING_URL
        assert "pricing" in GEMINI_PRICING_URL

# Made with Bob
