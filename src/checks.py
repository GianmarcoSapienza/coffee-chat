"""Plain-code checks on the LLM answers."""

import re

from src.models import Email, MailSummary


def _normalise(text: str) -> str:
    """Same words, same result: line breaks and capitals do not count."""
    return re.sub(r"\s+", " ", text).strip().casefold()


def quote_is_in_email(quote: str, subject: str, body: str) -> bool:
    """Tell whether the exact words are in the subject or in the body."""
    words = _normalise(quote)
    if not words:
        return False
    # Whole words only: "oggi" must not be accepted because of "poggia".
    pattern = rf"(?<!\w){re.escape(words)}(?!\w)"
    return any(re.search(pattern, _normalise(part)) for part in (subject, body))


def drop_invented_deadline(summary: MailSummary, subject: str, body: str) -> MailSummary:
    """Remove the deadline when its words are not in the email."""
    quote = summary.deadline_quote
    if quote is None or quote_is_in_email(quote, subject, body):
        return summary
    return summary.model_copy(update={"deadline_quote": None})


def pair_all(
    emails: list[Email], summaries: dict[str, MailSummary]
) -> list[tuple[Email, MailSummary | None]]:
    """Give every email its summary, or None: no email can get lost here."""
    return [(email, summaries.get(email.id)) for email in emails]
