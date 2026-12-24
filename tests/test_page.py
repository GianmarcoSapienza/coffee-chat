"""Tests for the page."""

from datetime import date, datetime

import pytest

from src import config, page
from src.models import Email, MailSummary


def make_pair(number: int, priority: str | None, quote: str | None = None, **changes):
    """One email with its summary, or without if priority is None."""
    fields = {"id": str(number), "sender_name": f"Sender{number}", "body": "",
              "sender_address": "a@example.com", "subject": f"Subject{number}",
              "received_at": datetime(2026, 12, 10, number)}
    email = Email(**(fields | changes))
    if priority is None:
        return email, None
    return email, MailSummary(sender="x", request=f"Request{number}", deadline_quote=quote,
                              priority=priority)


def render(pairs, notice=None):
    return page.render_page(pairs, config.TEMPLATE_PATH, date(2026, 12, 24), notice)


def test_every_email_is_on_the_page_once():
    kinds = ["important", "reply", "info", "skip", None]
    html = render([make_pair(i, kind) for i, kind in enumerate(kinds)])
    assert all(html.count(f"Sender{i}") == 1 for i in range(5))
    assert "Non riassunta" in html


def test_groups_are_always_there_in_order():
    html = render([])
    places = [html.index(f"{title} (0)") for _, title in page.GROUPS]
    assert places == sorted(places)


def test_newest_email_comes_first():
    html = render([make_pair(1, "info"), make_pair(2, "info")])
    assert html.index("Sender2") < html.index("Sender1")


def test_deadline_notice_and_date_are_shown():
    html = render([make_pair(1, "important", "entro domani")], "Ollama non è acceso.")
    assert "entro domani" in html and "Ollama non è acceso." in html
    assert "giovedì 24 dicembre" in html


def test_html_inside_an_email_is_escaped():
    html = render([make_pair(1, "info", subject="<script>x</script>", sender_name="<img src=y>")])
    assert "<script" not in html and "<img" not in html


@pytest.mark.parametrize(
    ("total", "important", "unread", "text"),
    [
        (0, 0, 0, "Buongiorno, nessuna mail nuova."),
        (1, 1, 0, "Buongiorno, 1 mail nuova. 1 è importante."),
        (7, 2, 1, "Buongiorno, 7 mail nuove. 2 sono importanti."),
        (3, 0, 0, "Buongiorno, 3 mail nuove. Nessuna importante."),
        (3, 0, 2, "Buongiorno, 3 mail nuove. 2 da aprire."),
    ],
)
def test_greeting(total, important, unread, text):
    assert page.greeting(total, important, unread) == text


def test_page_is_saved_and_opened(tmp_path, monkeypatch):
    opened = []
    monkeypatch.setattr(page.webbrowser, "open", lambda url: opened.append(url) or True)
    path = tmp_path / "output" / "today.html"
    page.save_page("è ok", path)
    assert path.read_text(encoding="utf-8") == "è ok"
    assert page.open_page(path) and opened[0].startswith("file://")
