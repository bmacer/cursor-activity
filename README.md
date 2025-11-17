# Cursor Activity

A Python package for analyzing and monitoring Cursor AI conversation history. Parse messages, track tool calls, filter by workspace, and generate AI-powered summaries of your coding sessions.

## Features

- 📊 **Comprehensive History Parsing** - View all conversations, user prompts, and AI responses
- 🔧 **Tool Call Analysis** - Track all commands, file edits, and tool usage
- 🗂️ **Workspace Filtering** - Organize history by project directory
- 🔍 **Search & Filter** - Find specific messages, commands, or patterns
- 🤖 **AI Summarization** - Generate insights using cursor-agent
- 📈 **Token Tracking** - Monitor API usage and costs
- ✅ **Well-Tested** - 24 unit tests with 81% coverage on core modules

## Installation

### Option 1: Direct Use (No Installation)

```bash
# Clone or download the repository
cd cursor-watcher

# Run as a module
python3 -m cursor_activity --last 10
```

### Option 2: Install as Package

```bash
# Install in development mode
pip install -e .

# Now use anywhere
cursor-activity --last 10
```

### Option 3: Backward-Compatible Wrapper

```bash
python3 cursorActivity.py --last 10
```

## Quick Start

### View Recent Messages

```bash
# Last 10 messages
python3 -m cursor_activity --last 10

# User prompts only
python3 -m cursor_activity --user-messages --last 50

# Clean conversation view (user + assistant)
python3 -m cursor_activity --user-messages-and-responses --last 20

# With full details
python3 -m cursor_activity --last 5 --verbose
```

### Filter by Workspace

```bash
# List all workspaces you've worked in
python3 -m cursor_activity --get-workspaces

# Filter by workspace name
python3 -m cursor_activity --workspace my-project --last 50

# Specific workspace with user messages
python3 -m cursor_activity --user-messages --workspace cursor-watcher --last 100
```

### Search & Tool Calls

```bash
# Search all content
python3 -m cursor_activity --search "error" --last 50

# View tool calls only
python3 -m cursor_activity --tools --last 20

# Filter by specific tool
python3 -m cursor_activity --tool-name run_terminal_cmd --last 30
```

### AI Summarization

Generate AI-powered summaries of your work (requires `cursor-agent`):

```bash
# Summarize last 100 user messages
python3 -m cursor_activity --user-messages --last 100 --summarize

# Summarize full conversation (user + assistant)
python3 -m cursor_activity --last 50 --summarize

# Summarize specific workspace
python3 -m cursor_activity --user-messages --workspace my-project --summarize

# Export summary to file
python3 -m cursor_activity --user-messages --last 100 --summarize --export summary.md
```

Summaries include:
- Overview of activities per workspace
- User sentiment analysis (tone, confidence, frustration)
- Technologies and tools used
- Notable patterns and workflow observations
- Grouped by project directory

## Command Reference

### Display Modes

| Flag | Description |
|------|-------------|
| `--user-messages` | Show only user prompts |
| `--user-messages-and-responses` | Clean view of user + assistant |
| `--tools` | Show only tool calls |
| `--messages` | Show messages without inline tool calls |
| `--get-workspaces` | List all unique workspaces |

### Filtering

| Flag | Description |
|------|-------------|
| `--last N` | Show last N items |
| `--type {1,2}` | Filter by type (1=user, 2=assistant) |
| `--workspace NAME` | Filter by workspace/directory name |
| `--search TEXT` | Search for text in messages |
| `--tool-name NAME` | Filter by tool name |
| `--tokens` | Only show entries with token counts |
| `--skip-empty` | Skip bubbles with no content |

### Display Options

| Flag | Description |
|------|-------------|
| `--verbose`, `-v` | Show full output with all details |
| `--extremely-verbose` | Show everything including IDs and metadata |
| `--summarize` | Generate AI summary with cursor-agent |
| `--export FILE` | Export summary to markdown file |

## Common Use Cases

### Daily Standup - What Did I Work On?

```bash
python3 -m cursor_activity --user-messages --last 100 --summarize --export daily.md
```

### Debug a Specific Project

```bash
python3 -m cursor_activity --workspace my-project --search "error" --last 50
```

### Review Recent Tool Usage

```bash
python3 -m cursor_activity --tools --last 50
```

### Compare Activity Across Projects

```bash
python3 -m cursor_activity --get-workspaces
```

### Export Conversation for Documentation

```bash
python3 -m cursor_activity --workspace my-api --last 200 --summarize --export api-session.md
```

### Track Token Usage

```bash
python3 -m cursor_activity --tokens --last 100
```

## Package Structure

The package is organized into focused modules:

```
cursor_activity/
├── __init__.py          # Package initialization
├── __main__.py          # Entry point for: python -m cursor_activity
├── cli.py              # Main CLI logic and argument parsing (~630 lines)
├── utils.py            # Formatting utilities and helpers (~90 lines)
├── db.py               # Database access and workspace extraction (~230 lines)
├── parser.py           # Bubble and tool data parsing (~200 lines)
├── display.py          # Display and output formatting (~360 lines)
└── summarize.py        # AI-powered summarization (~200 lines)
```

### For Developers

Import and use individual modules in your own code:

```python
from cursor_activity.parser import parse_bubble
from cursor_activity.utils import format_timestamp
from cursor_activity.db import get_workspace_for_bubble
```

## Testing

The package includes a comprehensive test suite:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=cursor_activity --cov-report=term-missing

# Run specific test file
pytest tests/test_parser.py -v
```

Test coverage:
- ✅ 24 tests passing
- ✅ 81% coverage on parser module
- ✅ 75% coverage on utils module
- ✅ Integration tests for CLI

## Configuration

### Summary Prompt Template

Customize the AI summary format by editing `SUMMARY_PROMPT.md` in the project root.

### Database Location

All tools read from: `~/Library/Application Support/Cursor/User/globalStorage/state.vscdb`

## Legacy Tools (in `t/` directory)

The original standalone scripts are preserved in the `t/` directory:

- `parseCursor.py` - Basic parser for quick inspection
- `parseToolCalls.py` - Dedicated tool call analyzer
- `prompt-watcher.py` - Real-time conversation monitor

These are kept for backward compatibility but the main `cursor_activity` package is recommended.

## Requirements

- **Python 3.8+** - Core functionality
- **cursor-agent** - Required for `--summarize` feature (optional)
- **pytest** - For running tests (optional, dev dependency)
- **macOS** - Database path is macOS-specific (Linux/Windows paths differ)

## Development

### Setup Development Environment

```bash
# Clone the repository
git clone <repo-url>
cd cursor-watcher

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install development dependencies
pip install pytest pytest-cov

# Install package in editable mode
pip install -e .
```

### Run Tests

```bash
# Activate virtual environment
source .venv/bin/activate

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=cursor_activity --cov-report=html
```

### Add New Features

1. Implement in appropriate module (`parser.py`, `display.py`, etc.)
2. Add tests in `tests/test_<module>.py`
3. Run tests to ensure nothing breaks
4. Update this README if adding new CLI flags

## Tips & Best Practices

- **Use `--last`** to limit results for faster processing
- **Workspace filtering** uses caching for better performance
- **Progress bars** show automatically for large datasets (>100 items)
- **Combine filters** for precise results: `--workspace X --search Y --last Z`
- **Use `--verbose`** when debugging or investigating specific issues
- **Export summaries** to track your progress over time
- **Regular summaries** help with documentation and time tracking

## Troubleshooting

### Database Not Found

If you get "Database not found", verify the path:
```bash
ls -la ~/Library/Application\ Support/Cursor/User/globalStorage/state.vscdb
```

### Module Import Errors

Make sure you're in the project directory or have installed the package:
```bash
# Run from project directory
cd cursor-watcher
python3 -m cursor_activity

# Or install it
pip install -e .
```

### Slow Performance

- Use `--last` to limit the number of records processed
- Workspace filtering is faster than searching all records
- Consider exporting summaries instead of re-processing large datasets

## Contributing

Contributions are welcome! Please:

1. Add tests for new features
2. Ensure all tests pass (`pytest tests/ -v`)
3. Follow the existing code style
4. Update README for new CLI options

## License

MIT License - See LICENSE file for details

## Changelog

### Version 1.0.0 (Current)

- ✅ Refactored from 1582-line monolith to modular package
- ✅ Added comprehensive test suite (24 tests)
- ✅ Modern Python packaging with pyproject.toml
- ✅ Multiple usage methods (module, script, installed)
- ✅ Improved code organization and maintainability
- ✅ Full backward compatibility maintained
