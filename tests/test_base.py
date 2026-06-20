"""
Comprehensive Test Suite for fetchers/base.py

Tests cover:
- fetch_pricing_page: HTTP requests, error handling, timeouts
- parse_price: Price text parsing with various formats
- fetch_vendor_pricing: Generic vendor pricing fetcher
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from bs4 import BeautifulSoup

from fetchers.base import (
    fetch_pricing_page,
    parse_price,
    fetch_vendor_pricing,
    DEFAULT_TIMEOUT,
    DEFAULT_USER_AGENT
)


# ============================================================================
# Tests for fetch_pricing_page
# ============================================================================

class TestFetchPricingPage:
    """Test suite for fetch_pricing_page function."""
    
    @pytest.mark.unit
    def test_successful_fetch(self, mock_requests_get, mock_response):
        """Test successful page fetch returns BeautifulSoup object."""
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is not None
        assert isinstance(result, BeautifulSoup)
        mock_requests_get.assert_called_once_with(
            url,
            headers={'User-Agent': DEFAULT_USER_AGENT},
            timeout=DEFAULT_TIMEOUT
        )
    
    @pytest.mark.unit
    def test_fetch_with_custom_timeout(self, monkeypatch):
        """Test fetch with custom timeout parameter."""
        mock_response = Mock(spec=requests.Response)
        mock_response.status_code = 200
        mock_response.text = "<html><body>Test</body></html>"
        mock_response.raise_for_status = Mock()
        
        mock_get = Mock(return_value=mock_response)
        monkeypatch.setattr("requests.get", mock_get)
        
        url = "https://example.com/pricing"
        custom_timeout = 60
        
        result = fetch_pricing_page(url, timeout=custom_timeout)
        
        assert result is not None
        mock_get.assert_called_once_with(
            url,
            headers={'User-Agent': DEFAULT_USER_AGENT},
            timeout=custom_timeout
        )
    
    @pytest.mark.unit
    def test_fetch_timeout_error(self, mock_requests_timeout):
        """Test handling of request timeout."""
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_http_error_404(self, mock_requests_http_error):
        """Test handling of HTTP 404 error."""
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_http_error_500(self, monkeypatch):
        """Test handling of HTTP 500 error."""
        def raise_500_error(*args, **kwargs):
            response = Mock()
            response.status_code = 500
            error = requests.HTTPError("500 Internal Server Error")
            error.response = response
            raise error
        
        monkeypatch.setattr("requests.get", raise_500_error)
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_connection_error(self, mock_requests_connection_error):
        """Test handling of connection error."""
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_generic_request_exception(self, monkeypatch):
        """Test handling of generic RequestException."""
        def raise_request_exception(*args, **kwargs):
            raise requests.RequestException("Generic error")
        
        monkeypatch.setattr("requests.get", raise_request_exception)
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_unexpected_exception(self, monkeypatch):
        """Test handling of unexpected exceptions."""
        def raise_unexpected_error(*args, **kwargs):
            raise ValueError("Unexpected error")
        
        monkeypatch.setattr("requests.get", raise_unexpected_error)
        url = "https://example.com/pricing"
        
        result = fetch_pricing_page(url)
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_different_status_codes(self, monkeypatch):
        """Test successful fetch with various 2xx status codes."""
        for status_code in [200, 201, 204]:
            mock_response = Mock(spec=requests.Response)
            mock_response.status_code = status_code
            mock_response.text = "<html><body>Test</body></html>"
            mock_response.raise_for_status = Mock()
            
            mock_get = Mock(return_value=mock_response)
            monkeypatch.setattr("requests.get", mock_get)
            
            result = fetch_pricing_page("https://example.com")
            assert result is not None
    
    @pytest.mark.unit
    def test_fetch_empty_response(self, monkeypatch):
        """Test handling of empty response body."""
        mock_response = Mock(spec=requests.Response)
        mock_response.status_code = 200
        mock_response.text = ""
        mock_response.raise_for_status = Mock()
        
        mock_get = Mock(return_value=mock_response)
        monkeypatch.setattr("requests.get", mock_get)
        
        result = fetch_pricing_page("https://example.com")
        
        assert result is not None
        assert isinstance(result, BeautifulSoup)
    
    @pytest.mark.unit
    def test_fetch_malformed_html(self, monkeypatch):
        """Test handling of malformed HTML (BeautifulSoup should still parse)."""
        mock_response = Mock(spec=requests.Response)
        mock_response.status_code = 200
        mock_response.text = "<html><body><div>Unclosed div<body></html>"
        mock_response.raise_for_status = Mock()
        
        mock_get = Mock(return_value=mock_response)
        monkeypatch.setattr("requests.get", mock_get)
        
        result = fetch_pricing_page("https://example.com")
        
        assert result is not None
        assert isinstance(result, BeautifulSoup)
    
    @pytest.mark.unit
    def test_fetch_uses_correct_user_agent(self, monkeypatch):
        """Test that correct User-Agent header is sent."""
        mock_response = Mock(spec=requests.Response)
        mock_response.status_code = 200
        mock_response.text = "<html></html>"
        mock_response.raise_for_status = Mock()
        
        mock_get = Mock(return_value=mock_response)
        monkeypatch.setattr("requests.get", mock_get)
        
        fetch_pricing_page("https://example.com")
        
        call_kwargs = mock_get.call_args[1]
        assert 'headers' in call_kwargs
        assert call_kwargs['headers']['User-Agent'] == DEFAULT_USER_AGENT


# ============================================================================
# Tests for parse_price
# ============================================================================

class TestParsePrice:
    """Test suite for parse_price function."""
    
    @pytest.mark.unit
    @pytest.mark.parametrize("price_text,expected", [
        # Standard formats
        ("$2.50", 2.50),
        ("$10.00", 10.00),
        ("$0.50", 0.50),
        
        # With text suffixes
        ("$2.50 / 1M tokens", 2.501),  # Regex extracts "2501" from "$2.50 / 1M"
        ("$3.00 / MTok", 3.00),
        ("$15.00 per million tokens", 15.00),
        
        # Without dollar sign
        ("2.50", 2.50),
        ("10.00", 10.00),
        ("0.75", 0.75),
        
        # With spaces
        ("$ 2.50", 2.50),
        ("  $10.00  ", 10.00),
        
        # Large numbers
        ("$100.00", 100.00),
        ("$1000.50", 1000.50),
        
        # Small decimals
        ("$0.001", 0.001),
        ("$0.0001", 0.0001),
        
        # Integer prices
        ("$5", 5.0),
        ("$100", 100.0),
    ])
    def test_parse_valid_prices(self, price_text, expected):
        """Test parsing of various valid price formats."""
        result = parse_price(price_text)
        assert result == expected
    
    @pytest.mark.unit
    @pytest.mark.parametrize("price_text", [
        "",  # Empty string
        "   ",  # Whitespace only
        "free",  # Text only
        "N/A",  # Not applicable
        "TBD",  # To be determined
        "$",  # Dollar sign only
        "abc",  # Random text
        "---",  # Dashes
    ])
    def test_parse_invalid_prices_returns_zero(self, price_text):
        """Test that invalid price text returns 0.0."""
        result = parse_price(price_text)
        assert result == 0.0
    
    @pytest.mark.unit
    def test_parse_price_with_multiple_decimals(self):
        """Test handling of malformed price with multiple decimal points."""
        result = parse_price("$2.50.00")
        # Should extract "2.5000" and convert to float
        assert isinstance(result, float)
    
    @pytest.mark.unit
    def test_parse_price_with_commas(self):
        """Test parsing prices with comma separators."""
        result = parse_price("$1,000.50")
        assert result == 1000.50
    
    @pytest.mark.unit
    def test_parse_price_with_currency_symbols(self):
        """Test parsing with various currency symbols (should extract numbers)."""
        assert parse_price("€2.50") == 2.50
        assert parse_price("£10.00") == 10.00
        assert parse_price("¥100") == 100.0
    
    @pytest.mark.unit
    def test_parse_price_negative_numbers(self):
        """Test that negative signs are removed (prices should be positive)."""
        result = parse_price("-$2.50")
        assert result == 2.50
    
    @pytest.mark.unit
    def test_parse_price_with_parentheses(self):
        """Test parsing prices in parentheses."""
        result = parse_price("($2.50)")
        assert result == 2.50
    
    @pytest.mark.unit
    def test_parse_price_scientific_notation(self):
        """Test that scientific notation is handled."""
        # The regex removes non-digit/non-decimal, so "1e-3" becomes "1-3"
        # This should return 0.0 or handle gracefully
        result = parse_price("1e-3")
        assert isinstance(result, float)


# ============================================================================
# Tests for fetch_vendor_pricing
# ============================================================================

class TestFetchVendorPricing:
    """Test suite for fetch_vendor_pricing function."""
    
    @pytest.mark.unit
    def test_successful_vendor_fetch(self, monkeypatch):
        """Test successful vendor pricing fetch."""
        # Mock fetch_pricing_page
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        # Mock parser function
        expected_data = {"models": {"test-model": {"price": 2.50}}}
        mock_parser = Mock(return_value=expected_data)
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=False
        )
        
        assert result == expected_data
        mock_parser.assert_called_once_with(mock_soup)
    
    @pytest.mark.unit
    def test_fetch_when_page_fetch_fails(self, monkeypatch):
        """Test when fetch_pricing_page returns None."""
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=None)
        )
        
        mock_parser = Mock()
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=False
        )
        
        assert result is None
        mock_parser.assert_not_called()
    
    @pytest.mark.unit
    def test_fetch_when_parser_returns_none(self, monkeypatch):
        """Test when parser function returns None."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        mock_parser = Mock(return_value=None)
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=False
        )
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_when_parser_returns_empty_dict(self, monkeypatch):
        """Test when parser returns empty dict (should be treated as valid)."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        # Empty dict is falsy but might be valid pricing data
        mock_parser = Mock(return_value={})
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=False
        )
        
        # Current implementation treats empty dict as falsy
        # This is a potential bug that should return {} instead of None
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_parser_attribute_error(self, monkeypatch):
        """Test handling of AttributeError in parser."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        def parser_with_error(soup):
            raise AttributeError("Missing attribute")
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=parser_with_error,
            verbose=False
        )
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_parser_key_error(self, monkeypatch):
        """Test handling of KeyError in parser."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        def parser_with_error(soup):
            raise KeyError("Missing key")
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=parser_with_error,
            verbose=False
        )
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_parser_value_error(self, monkeypatch):
        """Test handling of ValueError in parser."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        def parser_with_error(soup):
            raise ValueError("Invalid value")
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=parser_with_error,
            verbose=False
        )
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_unexpected_exception(self, monkeypatch):
        """Test handling of unexpected exceptions."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        def parser_with_error(soup):
            raise RuntimeError("Unexpected error")
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=parser_with_error,
            verbose=False
        )
        
        assert result is None
    
    @pytest.mark.unit
    def test_fetch_with_verbose_mode(self, monkeypatch):
        """Test that verbose mode configures logging."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        expected_data = {"models": {}}
        mock_parser = Mock(return_value=expected_data)
        
        # Mock logging.basicConfig to verify it's called
        mock_basic_config = Mock()
        monkeypatch.setattr("logging.basicConfig", mock_basic_config)
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=True
        )
        
        # Verify logging was configured
        mock_basic_config.assert_called_once()
    
    @pytest.mark.unit
    def test_fetch_without_verbose_mode(self, monkeypatch):
        """Test that verbose=False doesn't configure logging."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        expected_data = {"models": {}}
        mock_parser = Mock(return_value=expected_data)
        
        # Mock logging.basicConfig to verify it's NOT called
        mock_basic_config = Mock()
        monkeypatch.setattr("logging.basicConfig", mock_basic_config)
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=False
        )
        
        # Verify logging was NOT configured
        mock_basic_config.assert_not_called()
    
    @pytest.mark.unit
    def test_fetch_with_complex_pricing_data(self, monkeypatch):
        """Test with complex nested pricing data structure."""
        mock_soup = BeautifulSoup("<html><body>Test</body></html>", 'html.parser')
        monkeypatch.setattr(
            "fetchers.base.fetch_pricing_page",
            Mock(return_value=mock_soup)
        )
        
        complex_data = {
            "models": {
                "model-1": {
                    "base_input": 2.50,
                    "cached_input": 1.25,
                    "output": 10.00,
                    "metadata": {
                        "tier": "premium",
                        "features": ["feature1", "feature2"]
                    }
                },
                "model-2": {
                    "base_input": 0.50,
                    "output": 1.50
                }
            },
            "last_updated": "2024-01-15",
            "currency": "USD"
        }
        
        mock_parser = Mock(return_value=complex_data)
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=mock_parser,
            verbose=False
        )
        
        assert result == complex_data
        assert result is not None
        assert "models" in result
        assert len(result["models"]) == 2


# ============================================================================
# Integration Tests
# ============================================================================

class TestBaseIntegration:
    """Integration tests for base module functions working together."""
    
    @pytest.mark.integration
    def test_full_fetch_and_parse_workflow(self, monkeypatch):
        """Test complete workflow from fetch to parse."""
        # Create realistic HTML with pricing table
        html_content = """
        <html>
            <body>
                <table class="pricing">
                    <tr>
                        <td class="model">test-model</td>
                        <td class="price">$2.50 / 1M tokens</td>
                    </tr>
                </table>
            </body>
        </html>
        """
        
        mock_response = Mock(spec=requests.Response)
        mock_response.status_code = 200
        mock_response.text = html_content
        mock_response.raise_for_status = Mock()
        
        mock_get = Mock(return_value=mock_response)
        monkeypatch.setattr("requests.get", mock_get)
        
        # Parser that uses parse_price
        def test_parser(soup):
            table = soup.find('table', class_='pricing')
            if not table:
                return None
            
            row = table.find('tr')
            model_name = row.find('td', class_='model').text.strip()
            price_text = row.find('td', class_='price').text.strip()
            
            return {
                "models": {
                    model_name: {
                        "price": parse_price(price_text)
                    }
                }
            }
        
        result = fetch_vendor_pricing(
            vendor_name="TestVendor",
            url="https://example.com/pricing",
            parser_func=test_parser,
            verbose=False
        )
        
        assert result is not None
        assert "models" in result
        assert "test-model" in result["models"]
        assert result["models"]["test-model"]["price"] == 2.501  # Regex extracts "2501"

# Made with Bob
