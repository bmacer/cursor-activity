# Contributing to Cursor Activity

Thank you for your interest in contributing to Cursor Activity! This document provides guidelines and instructions for contributing to the project.

## Development Setup

### Prerequisites

- Python 3.8 or higher
- Git

### Setting Up Your Development Environment

1. **Fork and clone the repository**

```bash
git clone https://github.com/bmacer/cursor-watcher.git
cd cursor-watcher
```

2. **Create a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install development dependencies**

```bash
pip install pytest pytest-cov
```

4. **Install the package in editable mode**

```bash
pip install -e .
```

## Development Workflow

### Running Tests

Before submitting any changes, ensure all tests pass:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=cursor_activity --cov-report=term-missing

# Run specific test file
pytest tests/test_parser.py -v

# Generate HTML coverage report
pytest tests/ --cov=cursor_activity --cov-report=html
```

### Code Style Guidelines

- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and single-purpose
- Limit line length to 100 characters where reasonable

### Testing Requirements

- **All new features must include tests**
- Aim for at least 80% code coverage on new code
- Tests should be clear, focused, and test one thing at a time
- Use descriptive test names that explain what is being tested

### Making Changes

1. **Create a new branch**

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bugfix-name
```

2. **Make your changes**
   - Write clear, focused commits
   - Include tests for new functionality
   - Update documentation as needed

3. **Run tests**

```bash
pytest tests/ -v
```

4. **Commit your changes**

```bash
git add .
git commit -m "feat: add new feature description"
# or
git commit -m "fix: fix bug description"
```

Use conventional commit prefixes:
- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `test:` - Test additions or modifications
- `refactor:` - Code refactoring
- `style:` - Code style changes (formatting, etc.)
- `chore:` - Maintenance tasks

## Submitting Changes

### Pull Request Process

1. **Update documentation**
   - Update README.md if adding new features or CLI flags
   - Add docstrings to new functions
   - Update CHANGELOG.md with your changes

2. **Ensure tests pass**
   - All existing tests must pass
   - New tests should be included for new features
   - Coverage should not decrease

3. **Push your branch**

```bash
git push origin feature/your-feature-name
```

4. **Create a Pull Request**
   - Go to the GitHub repository
   - Click "New Pull Request"
   - Select your branch
   - Fill out the PR template with:
     - Clear description of changes
     - Related issue numbers (if applicable)
     - Testing performed
     - Any breaking changes

5. **Address review feedback**
   - Respond to code review comments
   - Make requested changes
   - Push updates to your branch

## Reporting Issues

### Bug Reports

When reporting bugs, please include:

- Clear, descriptive title
- Steps to reproduce the issue
- Expected behavior
- Actual behavior
- Python version and OS
- Error messages or stack traces
- Minimal code example if applicable

### Feature Requests

When requesting features, please include:

- Clear description of the feature
- Use case and motivation
- Proposed implementation (if you have ideas)
- Any alternatives you've considered

## Project Structure

```
cursor_activity/
├── __init__.py          # Package initialization
├── __main__.py          # Entry point for: python -m cursor_activity
├── cli.py              # Main CLI logic and argument parsing
├── utils.py            # Formatting utilities and helpers
├── db.py               # Database access and workspace extraction
├── parser.py           # Bubble and tool data parsing
├── display.py          # Display and output formatting
└── summarize.py        # AI-powered summarization

tests/
├── test_parser.py      # Parser module tests
├── test_utils.py       # Utilities tests
└── test_integration.py # End-to-end integration tests
```

## Code Review Criteria

Pull requests will be evaluated on:

- **Functionality** - Does it work as intended?
- **Tests** - Are there adequate tests?
- **Code Quality** - Is the code clean and maintainable?
- **Documentation** - Is it well documented?
- **Compatibility** - Does it maintain backward compatibility?

## Questions?

If you have questions about contributing, feel free to:

- Open an issue with the question label
- Reach out to the maintainers

## License

By contributing to Cursor Activity, you agree that your contributions will be licensed under the MIT License.

