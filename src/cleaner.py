"""Turn a raw email body into short plain text."""

import re

from bs4 import BeautifulSoup

HTML_TAG = re.compile(r"<(html|body|div|p|br|table|span)\b", re.IGNORECASE)

# The line that mail programs write above the quoted message.
# It can be split over two lines, but never contains an empty one: without this
# limit a message that starts with "On Monday..." would be cut from its first word.
REPLY_HEADERS = [
    re.compile(r"^On [^\n]{5,200}(\n[^\n]{0,100})? ?wrote:\s*$", re.MULTILINE),
    re.compile(r"^Il [^\n]{5,200}(\n[^\n]{0,100})? ?ha scritto:\s*$", re.MULTILINE),
    re.compile(r"^Am [^\n]{5,200}(\n[^\n]{0,100})? ?schrieb[^\n]{0,100}:\s*$", re.MULTILINE),
    re.compile(r"^Op [^\n]{5,200}(\n[^\n]{0,100})? ?schreef[^\n]{0,100}:\s*$", re.MULTILINE),
    re.compile(r"^-{2,} ?(Original Message|Messaggio originale|"
               r"Ursprüngliche Nachricht|Oorspronkelijk bericht) ?-{2,}", re.MULTILINE),
]


def html_to_text(body: str) -> str:
    """Remove the tags, and the parts that are never shown to the reader."""
    soup = BeautifulSoup(body, "html.parser")
    for tag in soup(["style", "script", "head"]):
        tag.decompose()
    # Only blocks start a new line: a bold word must not split its sentence.
    for tag in soup(["p", "div", "br", "li", "tr", "h1", "h2", "h3"]):
        tag.append("\n") if tag.name != "br" else tag.replace_with("\n")
    return soup.get_text()


def cut_quoted_replies(text: str) -> str:
    """Keep only what the sender wrote now, not the older messages below."""
    starts = [match.start() for pattern in REPLY_HEADERS if (match := pattern.search(text))]
    kept = text[: min(starts)] if starts else text
    kept = "\n".join(line for line in kept.splitlines() if not line.startswith(">"))
    # A forwarded message can be all quote: better the full text than nothing.
    return kept if kept.strip() else text


def clean_body(body: str, max_chars: int) -> str:
    """Return the text of an email, ready for the LLM."""
    text = html_to_text(body) if HTML_TAG.search(body) else body
    text = cut_quoted_replies(text)
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\s*\n\s*\n\s*", "\n\n", text)
    return text.strip()[:max_chars]
