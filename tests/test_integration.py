"""
Integration tests for cursor-activity.
"""

import pytest
import sys
from io import StringIO
from cursor_activity.cli import main


class TestCLIIntegration:
    """Integration tests for the CLI."""
    
    def test_main_no_args_shows_help(self, monkeypatch, capsys):
        """Test that running with no args shows help."""
        # Mock sys.argv to have only the program name
        monkeypatch.setattr(sys, 'argv', ['cursor-activity'])
        
        result = main()
        
        captured = capsys.readouterr()
        assert result == 0
        assert "Parse Cursor conversation history" in captured.out or "usage:" in captured.out
    
    def test_main_with_invalid_db_path(self, monkeypatch, tmpdir, capsys):
        """Test that invalid database path returns error."""
        # Mock the STATE_DB to point to non-existent location
        import pathlib
        from cursor_activity import cli
        
        fake_db = pathlib.Path(tmpdir) / "nonexistent.db"
        
        # Patch STATE_DB in the cli module where it's imported
        monkeypatch.setattr(cli, 'STATE_DB', fake_db)
        monkeypatch.setattr(sys, 'argv', ['cursor-activity', '--last', '1'])
        
        result = main()
        captured = capsys.readouterr()
        
        assert result == 1
        assert "Error: Database not found" in captured.err

