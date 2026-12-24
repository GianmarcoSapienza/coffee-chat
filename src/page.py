"""Build the HTML page, save it and open it."""

import webbrowser
from datetime import date
from itertools import groupby
from pathlib import Path

from jinja2 import Environment

from src.models import Email

# Written here because Python's own names depend on the computer's language.
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def day_title(day: date) -> str:
    """For example: Thursday 10 December 2026."""
    return f"{DAYS[day.weekday()]} {day.day} {MONTHS[day.month - 1]} {day.year}"


def greeting(total: int) -> str:
    """The first line of the page."""
    if total == 0:
        return "Good morning, no new emails."
    return f"Good morning, {total} new email{'' if total == 1 else 's'}."


def render_page(
    emails: list[Email],
    summaries: dict[str, str],
    template_path: Path,
    notice: str | None = None,
) -> str:
    """Return the full HTML: every email once, by day, newest first."""
    newest_first = sorted(emails, key=lambda email: email.received_at, reverse=True)
    days = [
        (day_title(day), list(group))
        for day, group in groupby(newest_first, key=lambda email: email.received_at.date())
    ]
    # autoescape: an email must never be able to add its own HTML to the page.
    template = Environment(autoescape=True).from_string(template_path.read_text(encoding="utf-8"))
    return template.render(
        greeting=greeting(len(emails)), notice=notice, days=days, summaries=summaries
    )


def save_page(html: str, path: Path) -> None:
    """Write the page, replacing the one of the last run."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def open_page(path: Path) -> bool:
    """Open the page in the default browser. False if there is none."""
    return webbrowser.open(path.resolve().as_uri())
