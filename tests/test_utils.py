"""
Tests for cursor_activity.utils module.
"""

import pytest
from datetime import datetime, timezone
from cursor_activity.utils import Colors, format_timestamp, parse_timestamp, format_relative_time


class TestColors:
    """Test the Colors class."""
    
    def test_colors_exist(self):
        """Test that all color codes are defined."""
        assert hasattr(Colors, 'CYAN')
        assert hasattr(Colors, 'GREEN')
        assert hasattr(Colors, 'YELLOW')
        assert hasattr(Colors, 'RED')
        assert hasattr(Colors, 'DIM')
        assert hasattr(Colors, 'RESET')
        assert hasattr(Colors, 'BOLD')
    
    def test_color_values(self):
        """Test that color codes are strings."""
        assert isinstance(Colors.CYAN, str)
        assert isinstance(Colors.GREEN, str)
        assert isinstance(Colors.RESET, str)


class TestFormatTimestamp:
    """Test the format_timestamp function."""
    
    def test_format_timestamp_valid(self):
        """Test formatting a valid ISO timestamp."""
        ts = "2024-01-15T10:30:00Z"
        result = format_timestamp(ts)
        assert "2024-01-15" in result
        assert ":" in result
    
    def test_format_timestamp_none(self):
        """Test formatting None returns 'unknown'."""
        result = format_timestamp(None)
        assert result == "unknown"
    
    def test_format_timestamp_empty(self):
        """Test formatting empty string returns 'unknown'."""
        result = format_timestamp("")
        assert result == "unknown"
    
    def test_format_timestamp_invalid(self):
        """Test formatting invalid timestamp returns original."""
        invalid = "not-a-timestamp"
        result = format_timestamp(invalid)
        assert result == invalid


class TestParseTimestamp:
    """Test the parse_timestamp function."""
    
    def test_parse_timestamp_valid(self):
        """Test parsing a valid ISO timestamp."""
        ts = "2024-01-15T10:30:00Z"
        result = parse_timestamp(ts)
        assert isinstance(result, datetime)
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
    
    def test_parse_timestamp_none(self):
        """Test parsing None returns None."""
        result = parse_timestamp(None)
        assert result is None
    
    def test_parse_timestamp_empty(self):
        """Test parsing empty string returns None."""
        result = parse_timestamp("")
        assert result is None
    
    def test_parse_timestamp_invalid(self):
        """Test parsing invalid timestamp returns None."""
        result = parse_timestamp("not-a-timestamp")
        assert result is None


class TestFormatRelativeTime:
    """Test the format_relative_time function."""
    
    def test_format_relative_time_none(self):
        """Test formatting None returns 'unknown'."""
        result = format_relative_time(None)
        assert result == "unknown"
    
    def test_format_relative_time_seconds(self):
        """Test formatting time in seconds."""
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        dt = now - timedelta(seconds=30)
        result = format_relative_time(dt)
        assert "second" in result
        assert "ago" in result
    
    def test_format_relative_time_future(self):
        """Test formatting future time."""
        future = datetime.now(timezone.utc)
        future = future.replace(year=future.year + 1)
        result = format_relative_time(future)
        assert result == "in the future"
    
    def test_format_relative_time_days(self):
        """Test formatting time in days."""
        from datetime import timedelta
        now = datetime.now(timezone.utc)
        dt = now - timedelta(days=5)
        result = format_relative_time(dt)
        assert "day" in result
        assert "ago" in result

