"""Tests for the page."""

from datetime import datetime

from src import config, page
from src.models import Email


def make_email(number: int, **changes) -> Email:
    fields = {"id": str(number), "sender_name": f"Sender{number}", "body": "",
              "sender_address": "a@example.com", "subject": f"Subject{number}",
              "received_at": datetime(2026, 12, number, 9)}
    return Email(**(fields | changes))


def render(emails, summaries=None, notice=None):
    return page.render_page(emails, summaries or {}, config.TEMPLATE_PATH, notice)


def test_every_email_is_on_the_page_once_even_without_summary():
    html = render([make_email(1), make_email(2)], {"1": "Anna moves the meeting."})
    assert html.count("Sender1") == html.count("Sender2") == 1
    assert "Anna moves the meeting." in html
    assert html.count("Not summarised") == 1


def test_emails_are_grouped_by_day_newest_first():
    same_day = make_email(3, received_at=datetime(2026, 12, 2, 18))
    html = render([make_email(1), make_email(2), same_day])
    assert html.count("<h2>") == 2
    places = [html.index(text) for text in
              ("Wednesday 2 December 2026", "Sender3", "Sender2", "Tuesday 1 December", "Sender1")]
    assert places == sorted(places)


def test_notice_is_shown():
    assert "Ollama is not running." in render([], notice="Ollama is not running.")


def test_html_inside_an_email_or_summary_is_escaped():
    html = render([make_email(1, subject="<script>x</script>")], {"1": "<img src=y>"})
    assert "<script" not in html and "<img" not in html


def test_greeting():
    assert page.greeting(0) == "Good morning, no new emails."
    assert page.greeting(1) == "Good morning, 1 new email."
    assert page.greeting(7) == "Good morning, 7 new emails."


def test_page_is_saved_and_opened(tmp_path, monkeypatch):
    opened = []
    monkeypatch.setattr(page.webbrowser, "open", lambda url: opened.append(url) or True)
    path = tmp_path / "output" / "today.html"
    page.save_page("è ok", path)
    assert path.read_text(encoding="utf-8") == "è ok"
    assert page.open_page(path) and opened[0].startswith("file://")
