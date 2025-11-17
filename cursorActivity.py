#!/usr/bin/env python3
"""
Backward-compatible wrapper for cursor-activity package.
This script provides the same interface as the original cursorHistory.py
"""

from cursor_activity.cli import main

if __name__ == '__main__':
    exit(main())

