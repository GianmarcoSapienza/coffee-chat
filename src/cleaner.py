"""Turn a raw email body into short plain text."""

import re

from bs4 import BeautifulSoup

HTML_TAG = re.compile(r"<(html|body|div|p|br|table|span)\b", re.IGNORECASE)

# The line that mail programs write above the quoted message.
# It can be split over two lines, but never contains an empty one: without this
# limit a message that starts with "On Monday..." would be cut from its first word.
REPLY_HEADER = re.compile(
    r"^(On [^\n]{5,200}(\n[^\n]{0,100})? ?wrote:"
    r"|Il [^\n]{5,200}(\n[^\n]{0,100})? ?ha scritto:"
    r"|Am [^\n]{5,200}(\n[^\n]{0,100})? ?schrieb[^\n]{0,100}:"
    r"|Op [^\n]{5,200}(\n[^\n]{0,100})? ?schreef[^\n]{0,100}:)[ \t]*$",
    re.MULTILINE,
)

# Below these lines everything is an older message.
OLDER_MESSAGE = re.compile(
    r"^[ \t]*(-{2,} ?(Original Message|Messaggio originale|Ursprüngliche Nachricht"
    r"|Oorspronkelijk bericht|Forwarded by|Forwarded message)"
    r"|(From|Da|Von|Van): [^\n]+\n(Sent|Date|Inviato|Data|Gesendet|Datum|Verzonden): )",
    re.MULTILINE | re.IGNORECASE,
)

EARLIER_MARK = "[Earlier message]"
# "Can you look at this?" means nothing alone, so short emails keep some context.
SHORT_TEXT = 200
EARLIER_CHARS = 1000


def html_to_text(body: str) -> str:
    """Remove the tags, and the parts that are never shown to the reader."""
    soup = BeautifulSoup(body, "html.parser")
    for tag in soup(["style", "script", "head"]):
        tag.decompose()
    # Only blocks start a new line: a bold word must not split its sentence.
    for tag in soup(["p", "div", "br", "li", "tr", "h1", "h2", "h3"]):
        tag.append("\n") if tag.name != "br" else tag.replace_with("\n")
    return soup.get_text()


def split_older_text(text: str) -> tuple[str, str]:
    """Separate what the sender wrote now from the older messages."""
    older = []
    if match := OLDER_MESSAGE.search(text):
        text, rest = text[: match.start()], text[match.start():]
        older.append(rest)
    if match := REPLY_HEADER.search(text):
        after = text[match.end():]
        if any(line.startswith(">") for line in after.splitlines()):
            # The answer can also be written below or between the quoted lines.
            text = text[: match.start()] + after
        else:
            text = text[: match.start()]
            older.insert(0, after)
    lines = text.splitlines()
    quoted = [line.lstrip("> ") for line in lines if line.startswith(">")]
    new = [line for line in lines if not line.startswith(">")]
    return "\n".join(new), "\n".join(["\n".join(quoted), *older])


def tidy(text: str) -> str:
    """Remove useless spaces and empty lines."""
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    return re.sub(r"\s*\n\s*\n\s*", "\n\n", text).strip()


def clean_body(body: str, max_chars: int) -> str:
    """Return the text of an email, ready for the LLM."""
    text = html_to_text(body) if HTML_TAG.search(body) else body
    new, older = (tidy(part) for part in split_older_text(text))
    if len(new) < SHORT_TEXT and older:
        new = f"{new}\n\n{EARLIER_MARK}\n{older[:EARLIER_CHARS]}".strip()
    return new[:max_chars]
