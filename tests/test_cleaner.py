"""Tests for the cleaner."""

import pytest

from src.cleaner import EARLIER_MARK, clean_body

LONG = "Il collaudo della linea due è finito e il certificato è pronto. " * 5


def test_html_becomes_text_without_style():
    body = "<html><head><style>p{color:red}</style></head><p>Ciao <b>Anna</b>,</p><p>a domani</p></html>"
    assert clean_body(body, 100) == "Ciao Anna,\na domani"


def test_plain_text_with_angle_brackets_is_kept():
    assert clean_body("Scrivi a <anna@example.com>", 100) == "Scrivi a <anna@example.com>"


@pytest.mark.parametrize(
    "header",
    [
        "On Wed, 9 Dec 2026 at 17:22, Tom <tom@example.com> wrote:",
        "Il giorno mer 9 dic 2026 alle ore 17:22 Tom <tom@example.com>\nha scritto:",
        "Am Mi., 9. Dez. 2026 um 17:22 Uhr schrieb Tom <tom@example.com>:",
        "Op wo 9 dec 2026 om 17:22 schreef Tom <tom@example.com>:",
        "-----Original Message-----",
        "---------------------- Forwarded by Tom on 12/09/2026 ------",
        "From: Tom\nSent: Wednesday",
    ],
)
def test_older_messages_are_cut_in_every_language(header):
    assert clean_body(f"{LONG}\n\n{header}\n> vecchio testo", 2000) == LONG.strip()


def test_answer_below_the_quoted_text_is_kept():
    body = f"Hi,\n\nOn Wed, 9 Dec 2026, Tom wrote:\n> old question\n\n{LONG}"
    cleaned = clean_body(body, 2000)
    assert LONG.strip() in cleaned and "old question" not in cleaned


def test_short_email_keeps_the_earlier_message_as_context():
    cleaned = clean_body("Puoi vedere tu?\n\n-----Original Message-----\nServe la fattura", 500)
    new, earlier = cleaned.split(EARLIER_MARK)
    assert new.strip() == "Puoi vedere tu?" and "Serve la fattura" in earlier


def test_text_that_starts_like_a_reply_header_is_kept():
    body = f"Il cliente aspetta.\n\n{LONG}\n\nIl giorno 9 dic 2026 Tom ha scritto:\n> vecchio testo"
    assert clean_body(body, 2000) == f"Il cliente aspetta.\n\n{LONG.strip()}"


def test_message_made_only_of_quotes_is_not_emptied():
    assert "importante" in clean_body("> importante", 100)


def test_length_limit_and_empty_body():
    assert len(clean_body("a" * 5000, 4000)) == 4000
    assert clean_body("", 4000) == ""
