import re
from datetime import datetime, timedelta
from config import DATE_FORMAT, ENABLE_COLORS, PRIORITIES, ALL_STATES


COLORS = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
}

PRIORITY_COLORS = {
    "low": "dim",
    "medium": "blue",
    "high": "yellow",
    "critical": "red",
}

STATE_COLORS = {
    "todo": "blue",
    "in_progress": "yellow",
    "blocked": "red",
    "done": "green",
    "archived": "dim",
}


def colorize(text, color_name):
    if not ENABLE_COLORS or color_name not in COLORS:
        return text
    return f"{COLORS[color_name]}{text}{COLORS['reset']}"


def format_priority(priority):
    color = PRIORITY_COLORS.get(priority, "reset")
    symbol = {"low": "-", "medium": "~", "high": "!", "critical": "!!!"}
    return colorize(f"[{symbol.get(priority, '?')}]", color)


def format_state(state):
    color = STATE_COLORS.get(state, "reset")
    icons = {"todo": "[ ]", "in_progress": "[~]", "blocked": "[x]", "done": "[v]", "archived": "[.]"}
    return colorize(icons.get(state, "[?]"), color)


def format_task_line(task):
    parts = [
        f"#{task.id:<4}",
        format_state(task.state),
        format_priority(task.priority),
        task.title,
    ]
    if task.tags:
        tag_str = " ".join(f"@{t}" for t in task.tags)
        parts.append(colorize(tag_str, "magenta"))
    return " ".join(parts)


def parse_relative_date(text):
    text = text.lower().strip()
    now = datetime.now()

    patterns = {
        r"today": timedelta(days=0),
        r"yesterday": timedelta(days=-1),
        r"tomorrow": timedelta(days=1),
        r"(\d+)\s*d(?:ays?)?\s*ago": lambda m: timedelta(days=-int(m.group(1))),
        r"(\d+)\s*w(?:eeks?)?\s*ago": lambda m: timedelta(weeks=-int(m.group(1))),
        r"last\s*week": timedelta(weeks=-1),
    }

    for pattern, delta in patterns.items():
        match = re.match(pattern, text)
        if match:
            if callable(delta):
                delta = delta(match)
            return now + delta

    try:
        return datetime.strptime(text, DATE_FORMAT)
    except ValueError:
        pass

    try:
        return datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise ValueError(f"Cannot parse date: {text}")


def validate_filters(filters):
    errors = []
    if "priority" in filters and filters["priority"] not in PRIORITIES:
        errors.append(f"Invalid priority filter: {filters['priority']}")
    if "state" in filters and filters["state"] not in ALL_STATES:
        errors.append(f"Invalid state filter: {filters['state']}")
    return errors


def truncate(text, max_len=50, suffix="..."):
    if len(text) <= max_len:
        return text
    return text[: max_len - len(suffix)] + suffix


def format_duration(start, end=None):
    """Format elapsed time between two datetimes (label-repro multi-file)."""
    end = end or datetime.now()
    delta = end - start
    days = delta.days
    hours = delta.seconds // 3600
    if days > 0:
        return f"{days}d {hours}h"
    if hours > 0:
        minutes = (delta.seconds % 3600) // 60
        return f"{hours}h {minutes}m"
    minutes = delta.seconds // 60
    return f"{minutes}m"
