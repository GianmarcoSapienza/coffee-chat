"""Tests for the cleaner."""

from src.cleaner import clean_body


def test_html_becomes_text_without_style():
    body = "<html><head><style>p{color:red}</style></head><p>Ciao <b>Anna</b>,</p><p>a domani</p></html>"
    assert clean_body(body, 100) == "Ciao Anna,\na domani"


def test_plain_text_with_angle_brackets_is_kept():
    assert clean_body("Scrivi a <anna@example.com>", 100) == "Scrivi a <anna@example.com>"


def test_quoted_replies_are_cut_in_every_language():
    headers = [
        "On Wed, 9 Dec 2026 at 17:22, Tom <tom@example.com> wrote:",
        "Il giorno mer 9 dic 2026 alle ore 17:22 Tom <tom@example.com>\nha scritto:",
        "Am Mi., 9. Dez. 2026 um 17:22 Uhr schrieb Tom <tom@example.com>:",
        "Op wo 9 dec 2026 om 17:22 schreef Tom <tom@example.com>:",
        "-----Original Message-----",
    ]
    for header in headers:
        assert clean_body(f"Va bene.\n\n{header}\n> vecchio testo", 500) == "Va bene."


def test_text_that_starts_like_a_reply_header_is_kept():
    body = "Il cliente aspetta.\n\nIl giorno 9 dic 2026 Tom ha scritto:\n> vecchio testo"
    assert clean_body(body, 500) == "Il cliente aspetta."


def test_message_made_only_of_quotes_is_not_emptied():
    assert "importante" in clean_body("> importante", 100)


def test_length_limit_and_empty_body():
    assert len(clean_body("a" * 5000, 4000)) == 4000
    assert clean_body("", 4000) == ""
