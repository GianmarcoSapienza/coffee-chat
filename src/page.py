"""Build the HTML page, save it and open it."""

import webbrowser
from datetime import date
from pathlib import Path

from jinja2 import Environment

from src.models import Email, MailSummary

GROUPS = [
    ("important", "Importanti"),
    ("reply", "Da rispondere"),
    ("info", "Da sapere"),
    ("skip", "Non necessarie"),
]

# Written here because Python's own names depend on the computer's language.
DAYS = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MONTHS = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio",
          "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def greeting(total: int, important: int, unread: int) -> str:
    """The first line of the page."""
    if total == 0:
        return "Buongiorno, nessuna mail nuova."
    mails = "1 mail nuova" if total == 1 else f"{total} mail nuove"
    if important == 0 and unread:
        # Nobody judged these emails, so "none is important" could be false.
        return f"Buongiorno, {mails}. {unread} da aprire."
    if important == 0:
        return f"Buongiorno, {mails}. Nessuna importante."
    verb = "è importante" if important == 1 else "sono importanti"
    return f"Buongiorno, {mails}. {important} {verb}."


def render_page(
    pairs: list[tuple[Email, MailSummary | None]],
    template_path: Path,
    today: date,
    notice: str | None = None,
) -> str:
    """Return the full HTML, with every email in exactly one place."""
    newest_first = sorted(pairs, key=lambda pair: pair[0].received_at, reverse=True)
    groups = [
        (key, title, [(e, s) for e, s in newest_first if s and s.priority == key])
        for key, title in GROUPS
    ]
    unread = [e for e, s in newest_first if s is None]
    # autoescape: an email must never be able to add its own HTML to the page.
    template = Environment(autoescape=True).from_string(template_path.read_text(encoding="utf-8"))
    return template.render(
        greeting=greeting(len(pairs), len(groups[0][2]), len(unread)),
        today=f"{DAYS[today.weekday()]} {today.day} {MONTHS[today.month - 1]}",
        notice=notice,
        unread=unread,
        groups=groups,
    )


def save_page(html: str, path: Path) -> None:
    """Write the page, replacing the one of the last run."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def open_page(path: Path) -> bool:
    """Open the page in the default browser. False if there is none."""
    return webbrowser.open(path.resolve().as_uri())
