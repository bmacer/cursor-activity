"""
Utility functions and classes for cursor activity parsing.
"""

from datetime import datetime, timezone


class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    DIM = '\033[2m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def format_timestamp(ts):
    """Format ISO timestamp to readable format"""
    if not ts:
        return "unknown"
    try:
        dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return ts


def parse_timestamp(ts):
    """Parse ISO timestamp to datetime object"""
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace('Z', '+00:00'))
    except:
        return None


def format_relative_time(dt):
    """Format datetime as relative time (e.g., '2 months 3 days ago')"""
    if not dt:
        return "unknown"
    
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    
    diff = now - dt
    
    if diff.total_seconds() < 0:
        return "in the future"
    
    seconds = int(diff.total_seconds())
    
    if seconds < 60:
        return f"{seconds} second{'s' if seconds != 1 else ''} ago"
    
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    
    days = hours // 24
    if days < 30:
        return f"{days} day{'s' if days != 1 else ''} ago"
    
    months = days // 30
    remaining_days = days % 30
    
    if months < 12:
        if remaining_days > 0:
            return f"{months} month{'s' if months != 1 else ''} {remaining_days} day{'s' if remaining_days != 1 else ''} ago"
        return f"{months} month{'s' if months != 1 else ''} ago"
    
    years = months // 12
    remaining_months = months % 12
    
    if remaining_months > 0:
        return f"{years} year{'s' if years != 1 else ''} {remaining_months} month{'s' if remaining_months != 1 else ''} ago"
    return f"{years} year{'s' if years != 1 else ''} ago"

