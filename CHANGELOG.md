# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-11-17

### Added

- **Modular Package Structure** - Refactored from 1582-line monolith into focused modules:
  - `cli.py` - Main CLI logic and argument parsing
  - `utils.py` - Formatting utilities and helpers
  - `db.py` - Database access and workspace extraction
  - `parser.py` - Bubble and tool data parsing
  - `display.py` - Display and output formatting
  - `summarize.py` - AI-powered summarization
  
- **Comprehensive Test Suite** - 24 unit tests with strong coverage:
  - 81% coverage on parser module
  - 75% coverage on utils module
  - Integration tests for CLI functionality
  
- **Modern Python Packaging** - Using `pyproject.toml` for configuration:
  - Package installable via pip
  - Entry point script: `cursor-activity`
  - Support for Python 3.8+
  
- **Multiple Usage Methods**:
  - Direct module execution: `python -m cursor_activity`
  - Installed command: `cursor-activity`
  - Backward-compatible wrapper: `cursorActivity.py`
  
- **AI Summarization** - Generate insights about coding sessions:
  - Workspace-grouped analysis
  - User sentiment tracking
  - Technology and tool usage summary
  - Export summaries to markdown
  
- **Enhanced Filtering Options**:
  - `--user-messages` - User prompts only
  - `--user-messages-and-responses` - Clean conversation view
  - `--tools` - Tool calls only
  - `--workspace` - Filter by project directory
  - `--search` - Text search across messages
  - `--tool-name` - Filter by specific tool
  
- **Professional Documentation**:
  - Comprehensive README with examples
  - Contributing guidelines
  - Full test coverage reports

### Changed

- Improved code organization and maintainability
- Better separation of concerns across modules
- More efficient workspace filtering with caching
- Progress bars for large dataset processing

### Maintained

- Full backward compatibility with original functionality
- All original CLI flags and options preserved
- Same database access patterns

## [Unreleased]

### Planned

- Windows and Linux database path support
- Additional output formats (JSON, CSV)
- Configuration file support
- More AI summarization options

---

[1.0.0]: https://github.com/bmacer/cursor-watcher/releases/tag/v1.0.0

