"""Tests for the checks on the LLM answers."""

from datetime import datetime

import pytest

from src.checks import drop_invented_deadline, pair_all, quote_is_in_email
from src.models import Email, MailSummary


def make_summary(quote: str | None) -> MailSummary:
    return MailSummary(sender="Marco", request="Vuole la fattura.", deadline_quote=quote,
                       priority="important")


@pytest.mark.parametrize(
    ("quote", "found"),
    [
        ("entro domani", True),
        ("Entro  Domani", True),
        ("entro\ndomani", True),
        ("entro venerdì", False),
        ("entro dom", False),
        ("", False),
    ],
)
def test_quote_must_be_word_for_word(quote, found):
    assert quote_is_in_email(quote, "Fattura", "Mandala entro domani, grazie") is found


def test_quote_can_be_in_the_subject():
    assert quote_is_in_email("entro oggi", "Firma entro oggi", "")


def test_invented_deadline_is_dropped_and_the_rest_is_kept():
    checked = drop_invented_deadline(make_summary("entro lunedì"), "Fattura", "entro domani")
    assert checked == make_summary(None)


def test_real_deadline_is_kept():
    summary = make_summary("entro domani")
    assert drop_invented_deadline(summary, "Fattura", "entro domani") == summary


def test_email_without_summary_is_not_lost():
    emails = [
        Email(id=i, sender_name="A", sender_address="a@example.com", subject="S", body="",
              received_at=datetime(2026, 12, 10))
        for i in ("1", "2")
    ]
    pairs = pair_all(emails, {"1": make_summary(None)})
    assert [(email.id, summary is None) for email, summary in pairs] == [("1", False), ("2", True)]
