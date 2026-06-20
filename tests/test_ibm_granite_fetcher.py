"""Tests for IBM Granite pricing fetcher."""

import pytest
from bs4 import BeautifulSoup

from fetchers.ibm_granite_fetcher import (
    IBM_GRANITE_PRICING_URL,
    _parse_ibm_granite_pricing,
    _parse_price_text,
)


class TestParsePriceText:
    @pytest.mark.parametrize(
        "text,expected",
        [
            (
                "USD 0.0636 per 1M tokens input USD 0.265 per 1M tokens output",
                {"base_input": 0.0636, "output": 0.265},
            ),
            ("USD 0.20", {"base_input": 0.20, "output": 0.20}),
            ("Not available", None),
        ],
    )
    def test_parse_price_text(self, text, expected):
        assert _parse_price_text(text) == expected


class TestParseIbmGranitePricing:
    @pytest.mark.unit
    def test_parse_sample_table(self):
        html = """
        <c4d-pricing-table-header-cell><strong>granite-4-h-small</strong></c4d-pricing-table-header-cell>
        <c4d-pricing-table-cell><p>USD 0.0636 per 1M tokens input USD 0.265 per 1M tokens output</p></c4d-pricing-table-cell>
        <c4d-pricing-table-header-cell><strong>granite-8b-code-instruct</strong></c4d-pricing-table-header-cell>
        <c4d-pricing-table-cell><p>USD 0.20</p></c4d-pricing-table-cell>
        """
        soup = BeautifulSoup(html, "html.parser")
        result = _parse_ibm_granite_pricing(soup)

        assert result is not None
        assert result["pricing_url"] == IBM_GRANITE_PRICING_URL
        assert result["models"]["Granite 4-H Small"]["base_input"] == 0.0636
        assert result["models"]["Granite 8B Code Instruct"]["output"] == 0.20
