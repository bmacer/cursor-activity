"""
Tests for cursor_activity.parser module.
"""

import pytest
import json
from cursor_activity.parser import parse_bubble, parse_tool_former_data


class TestParseBubble:
    """Test the parse_bubble function."""
    
    def test_parse_bubble_valid_user_message(self):
        """Test parsing a valid user message bubble."""
        data = {
            "type": 1,
            "text": "Hello, world!",
            "createdAt": "2024-01-15T10:30:00Z",
            "tokenCount": {"inputTokens": 100, "outputTokens": 0}
        }
        value_json = json.dumps(data)
        
        result = parse_bubble(1, "bubbleId:conv123:bubble456", value_json)
        
        assert result is not None
        assert result['type'] == 1
        assert result['text'] == "Hello, world!"
        assert result['input_tokens'] == 100
        assert result['bubble_id'] == "bubble456"
    
    def test_parse_bubble_valid_assistant_message(self):
        """Test parsing a valid assistant message bubble."""
        data = {
            "type": 2,
            "text": "Here's the answer",
            "thinking": {"text": "Let me think..."},
            "createdAt": "2024-01-15T10:30:00Z",
            "tokenCount": {"inputTokens": 100, "outputTokens": 50}
        }
        value_json = json.dumps(data)
        
        result = parse_bubble(2, "bubbleId:conv123:bubble789", value_json)
        
        assert result is not None
        assert result['type'] == 2
        assert result['text'] == "Here's the answer"
        assert result['thinking'] == "Let me think..."
        assert result['input_tokens'] == 100
        assert result['output_tokens'] == 50
    
    def test_parse_bubble_none_value(self):
        """Test parsing None returns None."""
        result = parse_bubble(1, "bubbleId:conv123:bubble456", None)
        assert result is None
    
    def test_parse_bubble_invalid_json(self):
        """Test parsing invalid JSON returns None."""
        result = parse_bubble(1, "bubbleId:conv123:bubble456", "not valid json")
        assert result is None
    
    def test_parse_bubble_with_tool_call(self):
        """Test parsing a bubble with a tool call."""
        data = {
            "type": 2,
            "text": "Running command",
            "createdAt": "2024-01-15T10:30:00Z",
            "toolFormerData": {
                "name": "run_terminal_cmd",
                "toolCallId": "tool123",
                "status": "success",
                "rawArgs": json.dumps({"command": "ls -la"}),
                "result": json.dumps({"output": "file1.txt\nfile2.txt", "exitCode": 0})
            }
        }
        value_json = json.dumps(data)
        
        result = parse_bubble(3, "bubbleId:conv123:bubble999", value_json)
        
        assert result is not None
        assert result['has_tool_call'] is True
        assert result['tool_call'] is not None
        assert result['tool_call']['name'] == "run_terminal_cmd"
        assert result['tool_call']['command'] == "ls -la"
        assert result['tool_call']['exit_code'] == 0


class TestParseToolFormerData:
    """Test the parse_tool_former_data function."""
    
    def test_parse_tool_former_data_valid(self):
        """Test parsing valid tool former data."""
        tool_data = {
            "name": "run_terminal_cmd",
            "toolCallId": "tool123",
            "status": "success",
            "rawArgs": json.dumps({"command": "echo hello"}),
            "result": json.dumps({"output": "hello\n", "exitCode": 0})
        }
        
        result = parse_tool_former_data(tool_data)
        
        assert result is not None
        assert result['name'] == "run_terminal_cmd"
        assert result['tool_call_id'] == "tool123"
        assert result['status'] == "success"
        assert result['command'] == "echo hello"
        assert result['output'] == "hello\n"
        assert result['exit_code'] == 0
    
    def test_parse_tool_former_data_error_placeholder(self):
        """Test parsing error placeholder returns None."""
        tool_data = {
            "additionalData": {"status": "error"}
        }
        
        result = parse_tool_former_data(tool_data)
        assert result is None
    
    def test_parse_tool_former_data_with_file_path(self):
        """Test parsing tool data with file path."""
        tool_data = {
            "name": "search_replace",
            "toolCallId": "tool456",
            "status": "success",
            "rawArgs": json.dumps({
                "file_path": "/path/to/file.py",
                "old_string": "old",
                "new_string": "new"
            }),
            "result": json.dumps({"output": "Success"})
        }
        
        result = parse_tool_former_data(tool_data)
        
        assert result is not None
        assert result['name'] == "search_replace"
        assert result['file_path'] == "/path/to/file.py"
        assert result['old_string'] == "old"
        assert result['new_string'] == "new"

