"""
Comprehensive Test Suite for update_pricing.py

Tests cover:
- load_current_pricing: Loading existing pricing data
- save_pricing: Saving pricing data to file
- update_vendor_pricing: Updating individual vendor pricing
- main: Complete CLI workflow
- Error handling and edge cases
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
from datetime import datetime, timezone

import update_pricing


# ============================================================================
# Tests for load_current_pricing
# ============================================================================

class TestLoadCurrentPricing:
    """Test suite for load_current_pricing function."""
    
    @pytest.mark.unit
    def test_load_existing_pricing_file(self, temp_pricing_file, sample_pricing_json):
        """Test loading existing pricing file."""
        # Write sample data to temp file
        with open(temp_pricing_file, 'w', encoding='utf-8') as f:
            json.dump(sample_pricing_json, f)
        
        result = update_pricing.load_current_pricing(temp_pricing_file)
        
        assert result is not None
        assert result == sample_pricing_json
        assert "vendors" in result
        assert "last_updated" in result
    
    @pytest.mark.unit
    def test_load_nonexistent_file(self, temp_pricing_file):
        """Test loading non-existent file returns None."""
        # Don't create the file
        result = update_pricing.load_current_pricing(temp_pricing_file)
        
        assert result is None
    
    @pytest.mark.unit
    def test_load_empty_json_file(self, temp_pricing_file):
        """Test loading empty JSON file."""
        with open(temp_pricing_file, 'w', encoding='utf-8') as f:
            f.write("{}")
        
        result = update_pricing.load_current_pricing(temp_pricing_file)
        
        assert result == {}
    
    @pytest.mark.unit
    def test_load_malformed_json(self, temp_pricing_file):
        """Test loading malformed JSON raises error."""
        with open(temp_pricing_file, 'w', encoding='utf-8') as f:
            f.write("{ invalid json }")
        
        with pytest.raises(json.JSONDecodeError):
            update_pricing.load_current_pricing(temp_pricing_file)


# ============================================================================
# Tests for save_pricing
# ============================================================================

class TestSavePricing:
    """Test suite for save_pricing function."""
    
    @pytest.mark.unit
    def test_save_pricing_creates_file(self, temp_pricing_file, sample_pricing_json):
        """Test saving pricing data creates file."""
        update_pricing.save_pricing(sample_pricing_json, temp_pricing_file, verbose=False)
        
        assert temp_pricing_file.exists()

        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)

        assert saved_data["vendors"]["claude"]["provider_name"] == "Anthropic"
        assert len(saved_data["vendors"]["claude"]["models"]) == len(
            sample_pricing_json["vendors"]["claude"]["models"]
        )
    
    @pytest.mark.unit
    def test_save_pricing_overwrites_existing(self, temp_pricing_file):
        """Test saving overwrites existing file."""
        # Create initial file
        initial_data = {"test": "old"}
        with open(temp_pricing_file, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f)
        
        # Save new data
        new_data = {"test": "new"}
        update_pricing.save_pricing(new_data, temp_pricing_file, verbose=False)
        
        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)

        assert saved_data["test"] == "new"
        assert saved_data != initial_data
        assert "satisfaction_source" in saved_data["notes"]
        assert saved_data["notes"]["satisfaction_source"]
    
    @pytest.mark.unit
    def test_save_pricing_with_unicode(self, temp_pricing_file):
        """Test saving pricing data with Unicode characters."""
        unicode_data = {
            "vendors": {
                "test": {
                    "models": {
                        "model-日本語": {"price": 1.0}
                    }
                }
            }
        }
        
        update_pricing.save_pricing(unicode_data, temp_pricing_file, verbose=False)
        
        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        
        assert "model-日本語" in saved_data["vendors"]["test"]["models"]
    
    @pytest.mark.unit
    def test_save_pricing_verbose_mode(self, temp_pricing_file, capsys):
        """Test verbose mode prints confirmation."""
        data = {"test": "data"}
        update_pricing.save_pricing(data, temp_pricing_file, verbose=True)
        
        captured = capsys.readouterr()
        assert "Saved pricing data" in captured.out


# ============================================================================
# Tests for update_vendor_pricing
# ============================================================================

class TestUpdateVendorPricing:
    """Test suite for update_vendor_pricing function."""
    
    @pytest.mark.unit
    def test_update_claude_success(self, monkeypatch, sample_claude_pricing):
        """Test successful Claude pricing update."""
        mock_fetch = Mock(return_value=sample_claude_pricing)
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", mock_fetch)
        
        current_data = {"vendors": {}}
        success, pricing = update_pricing.update_vendor_pricing(
            "claude", current_data, verbose=False
        )
        
        assert success is True
        assert pricing == sample_claude_pricing
        mock_fetch.assert_called_once_with(verbose=False)
    
    @pytest.mark.unit
    def test_update_openai_success(self, monkeypatch, sample_openai_pricing):
        """Test successful OpenAI pricing update."""
        mock_fetch = Mock(return_value=sample_openai_pricing)
        monkeypatch.setattr("update_pricing.fetch_openai_pricing", mock_fetch)
        
        current_data = {"vendors": {}}
        success, pricing = update_pricing.update_vendor_pricing(
            "openai", current_data, verbose=False
        )
        
        assert success is True
        assert pricing == sample_openai_pricing
    
    @pytest.mark.unit
    def test_update_gemini_success(self, monkeypatch, sample_gemini_pricing):
        """Test successful Gemini pricing update."""
        mock_fetch = Mock(return_value=sample_gemini_pricing)
        monkeypatch.setattr("update_pricing.fetch_gemini_pricing", mock_fetch)
        
        current_data = {"vendors": {}}
        success, pricing = update_pricing.update_vendor_pricing(
            "gemini", current_data, verbose=False
        )
        
        assert success is True
        assert pricing == sample_gemini_pricing
    
    @pytest.mark.unit
    def test_update_vendor_failure(self, monkeypatch):
        """Test vendor update when fetch returns None."""
        mock_fetch = Mock(return_value=None)
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", mock_fetch)
        
        current_data = {"vendors": {"claude": {"models": {"old": {}}}}}
        success, pricing = update_pricing.update_vendor_pricing(
            "claude", current_data, verbose=False
        )
        
        assert success is False
        # Should return existing data
        assert pricing == {"models": {"old": {}}}
    
    @pytest.mark.unit
    def test_update_unknown_vendor(self, capsys):
        """Test updating unknown vendor."""
        current_data = {"vendors": {}}
        success, pricing = update_pricing.update_vendor_pricing(
            "unknown", current_data, verbose=False
        )
        
        assert success is False
        captured = capsys.readouterr()
        assert "Unknown vendor" in captured.out
    
    @pytest.mark.unit
    def test_update_vendor_with_exception(self, monkeypatch, capsys):
        """Test handling of exceptions during update."""
        def raise_error(verbose):
            raise RuntimeError("Test error")
        
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", raise_error)
        
        current_data = {"vendors": {"claude": {"models": {}}}}
        success, pricing = update_pricing.update_vendor_pricing(
            "claude", current_data, verbose=False
        )
        
        assert success is False
        captured = capsys.readouterr()
        assert "Error fetching" in captured.out
    
    @pytest.mark.unit
    def test_update_vendor_verbose_mode(self, monkeypatch, sample_claude_pricing, capsys):
        """Test verbose mode during vendor update."""
        mock_fetch = Mock(return_value=sample_claude_pricing)
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", mock_fetch)
        
        current_data = {"vendors": {}}
        success, pricing = update_pricing.update_vendor_pricing(
            "claude", current_data, verbose=True
        )
        
        captured = capsys.readouterr()
        assert "Fetching CLAUDE pricing" in captured.out
        assert "Models fetched" in captured.out


# ============================================================================
# Tests for main function
# ============================================================================

class TestMain:
    """Test suite for main function."""
    
    @pytest.mark.integration
    def test_main_update_all_vendors(self, monkeypatch, temp_pricing_file, 
                                     sample_claude_pricing, sample_openai_pricing, 
                                     sample_gemini_pricing):
        """Test main function updating all vendors."""
        # Mock command line arguments
        test_args = ['update_pricing.py', '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)
        
        # Mock fetchers
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", 
                           Mock(return_value=sample_claude_pricing))
        monkeypatch.setattr("update_pricing.fetch_openai_pricing", 
                           Mock(return_value=sample_openai_pricing))
        monkeypatch.setattr("update_pricing.fetch_gemini_pricing", 
                           Mock(return_value=sample_gemini_pricing))
        
        # Run main
        with pytest.raises(SystemExit) as exc_info:
            update_pricing.main()
        
        assert exc_info.value.code == 0
        assert temp_pricing_file.exists()
        
        # Verify saved data
        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        
        assert "vendors" in saved_data
        assert "claude" in saved_data["vendors"]
        assert "openai" in saved_data["vendors"]
        assert "gemini" in saved_data["vendors"]
    
    @pytest.mark.integration
    def test_main_update_single_vendor(self, monkeypatch, temp_pricing_file, 
                                       sample_claude_pricing):
        """Test main function updating single vendor."""
        test_args = ['update_pricing.py', '--vendor', 'claude', 
                    '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)
        
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", 
                           Mock(return_value=sample_claude_pricing))
        
        with pytest.raises(SystemExit) as exc_info:
            update_pricing.main()
        
        assert exc_info.value.code == 0
    
    @pytest.mark.integration
    def test_main_with_failures(self, monkeypatch, temp_pricing_file):
        """Test main function when all fetches fail."""
        test_args = ['update_pricing.py', '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)

        for fetcher_name in [
            "fetch_claude_pricing",
            "fetch_openai_pricing",
            "fetch_gemini_pricing",
            "fetch_deepseek_pricing",
            "fetch_github_copilot_pricing",
            "fetch_cursor_pricing",
            "fetch_tabnine_pricing",
            "fetch_replit_pricing",
            "fetch_amazon_q_pricing",
            "fetch_ibm_granite_pricing",
        ]:
            monkeypatch.setattr(f"update_pricing.{fetcher_name}", Mock(return_value=None))

        with pytest.raises(SystemExit) as exc_info:
            update_pricing.main()

        assert exc_info.value.code == 1
    
    @pytest.mark.integration
    def test_main_verbose_mode(self, monkeypatch, temp_pricing_file, 
                               sample_claude_pricing, capsys):
        """Test main function with verbose flag."""
        test_args = ['update_pricing.py', '--verbose', '--vendor', 'claude',
                    '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)
        
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", 
                           Mock(return_value=sample_claude_pricing))
        
        with pytest.raises(SystemExit):
            update_pricing.main()
        
        captured = capsys.readouterr()
        assert "Fetching CLAUDE pricing" in captured.out
    
    @pytest.mark.integration
    def test_main_preserves_other_vendors(self, monkeypatch, temp_pricing_file,
                                          sample_claude_pricing, sample_openai_pricing):
        """Test that updating one vendor preserves others."""
        # Create initial file with all vendors
        initial_data = {
            "vendors": {
                "claude": {"models": {"old-claude": {}}},
                "openai": {"models": {"old-openai": {}}},
                "gemini": {"models": {"old-gemini": {}}}
            }
        }
        with open(temp_pricing_file, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f)
        
        # Update only Claude
        test_args = ['update_pricing.py', '--vendor', 'claude',
                    '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)
        
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", 
                           Mock(return_value=sample_claude_pricing))
        
        with pytest.raises(SystemExit):
            update_pricing.main()
        
        # Verify other vendors preserved
        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        
        assert "openai" in saved_data["vendors"]
        assert "gemini" in saved_data["vendors"]
        assert "old-openai" in saved_data["vendors"]["openai"]["models"]


# ============================================================================
# Edge Case Tests
# ============================================================================

class TestUpdatePricingEdgeCases:
    """Test edge cases and boundary conditions."""
    
    @pytest.mark.unit
    def test_save_to_readonly_directory(self, tmp_path):
        """Test saving to read-only directory."""
        readonly_dir = tmp_path / "readonly"
        readonly_dir.mkdir()
        readonly_file = readonly_dir / "pricing.json"
        
        # Make directory read-only (platform-specific)
        import os
        if os.name != 'nt':  # Unix-like systems
            readonly_dir.chmod(0o444)
            
            with pytest.raises(PermissionError):
                update_pricing.save_pricing({"test": "data"}, readonly_file)
            
            # Restore permissions for cleanup
            readonly_dir.chmod(0o755)
    
    @pytest.mark.unit
    def test_update_with_empty_current_data(self, monkeypatch, sample_claude_pricing):
        """Test update when current_data has no vendors key."""
        mock_fetch = Mock(return_value=sample_claude_pricing)
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", mock_fetch)
        
        current_data = {}  # No 'vendors' key
        success, pricing = update_pricing.update_vendor_pricing(
            "claude", current_data, verbose=False
        )
        
        assert success is True
        assert pricing == sample_claude_pricing
    
    @pytest.mark.unit
    def test_timestamp_format(self, monkeypatch, temp_pricing_file, sample_claude_pricing):
        """Test that timestamp is in ISO 8601 format."""
        test_args = ['update_pricing.py', '--vendor', 'claude',
                    '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)
        
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", 
                           Mock(return_value=sample_claude_pricing))
        
        with pytest.raises(SystemExit):
            update_pricing.main()
        
        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        
        # Verify timestamp format
        timestamp = saved_data["last_updated"]
        # Should be parseable as ISO 8601
        datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    
    @pytest.mark.unit
    def test_update_summary_accuracy(self, monkeypatch, temp_pricing_file,
                                     sample_claude_pricing):
        """Test that update summary reflects actual results."""
        test_args = ['update_pricing.py', '--output', str(temp_pricing_file)]
        monkeypatch.setattr('sys.argv', test_args)
        
        # Mock: Claude succeeds, others fail
        monkeypatch.setattr("update_pricing.fetch_claude_pricing", 
                           Mock(return_value=sample_claude_pricing))
        for fetcher_name in [
            "fetch_openai_pricing",
            "fetch_gemini_pricing",
            "fetch_deepseek_pricing",
            "fetch_github_copilot_pricing",
            "fetch_cursor_pricing",
            "fetch_tabnine_pricing",
            "fetch_replit_pricing",
            "fetch_amazon_q_pricing",
            "fetch_ibm_granite_pricing",
        ]:
            monkeypatch.setattr(f"update_pricing.{fetcher_name}", Mock(return_value=None))

        with pytest.raises(SystemExit):
            update_pricing.main()

        with open(temp_pricing_file, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)

        summary = saved_data["update_summary"]
        assert summary["vendors_attempted"] == 10
        assert summary["vendors_successful"] == 1
        assert summary["vendors_failed"] == 9

# Made with Bob
