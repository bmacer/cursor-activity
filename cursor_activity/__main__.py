"""
Entry point for running cursor-activity as a module.
Allows: python -m cursor_activity
"""

from .cli import main

if __name__ == '__main__':
    exit(main())

