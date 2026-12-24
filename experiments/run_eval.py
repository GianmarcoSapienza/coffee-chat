"""Print the numbers of PROJECT.md section 6: python experiments/run_eval.py"""

import json
import re
import sys
import time
from pathlib import Path

# Lets this file find src/ when it is started from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.checks import drop_invented_deadline, quote_is_in_email
from src.cleaner import clean_body
from src.mail_source import load_fake_emails
from src.models import Email, Priority
from src.summarizer import OllamaNotReady, check_ollama, summarize

EXPECTED_PATH = config.FAKE_EMAILS_PATH.with_name("expected.json")

URGENT_WORDS = [
    "urgente", "entro", "scadenza", "scade",
    "urgent", "deadline", "by tomorrow", "by today", "expires",
    "dringend", "frist", "bis morgen", "bis heute",
    "spoed", "uiterlijk", "vandaag",
]
AD_WORDS = ["newsletter", "nieuwsbrief", "sconto", "offerta", "korting", "rabatt",
            "discount", "unsubscribe", "annulla iscrizione"]


def keyword_priority(email: Email, body: str) -> Priority:
    """The baseline: urgent words first, then ad words, then a question mark."""
    text = f"{email.subject}\n{body}".casefold()

    def has(words: list[str]) -> bool:
        return any(re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text) for word in words)

    if has(URGENT_WORDS):
        return "important"
    if has(AD_WORDS):
        return "ads"
    return "reply" if "?" in text else "info"


def count_missed(predicted: dict[str, str | None], expected: dict[str, str]) -> int:
    """Count important emails that ended up in info or ads."""
    return sum(
        label == "important" and predicted[mail_id] in ("info", "ads")
        for mail_id, label in expected.items()
    )


def main() -> None:
    """Run LLM and baseline on the fake emails and print the table."""
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        check_ollama(config.MODEL)
    except OllamaNotReady as error:
        sys.exit(str(error))

    emails = load_fake_emails(config.FAKE_EMAILS_PATH)
    expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
    llm: dict[str, str | None] = {}
    baseline: dict[str, str | None] = {}
    seconds: list[float] = []
    invented_before = invented_after = 0

    for email in emails:
        body = clean_body(email.body, config.MAX_BODY_CHARS)
        baseline[email.id] = keyword_priority(email, body)
        start = time.perf_counter()
        raw = summarize(email, body, config.MODEL, config.PAGE_LANGUAGE)
        seconds.append(time.perf_counter() - start)
        llm[email.id] = raw.priority if raw else None
        if raw is None:
            print(f"{email.id}  NO SUMMARY")
            continue
        checked = drop_invented_deadline(raw, email.subject, body)
        for summary, is_raw in ((raw, True), (checked, False)):
            quote = summary.deadline_quote
            invented = quote is not None and not quote_is_in_email(quote, email.subject, body)
            invented_before += invented and is_raw
            invented_after += invented and not is_raw
        print(f"{email.id}  {raw.priority:<9} {raw.sender} | {raw.request} | {raw.deadline_quote!r}")

    def correct(predicted: dict[str, str | None]) -> str:
        return f"{sum(predicted[i] == expected[i] for i in expected)}/{len(expected)}"

    first, rest = seconds[0], seconds[1:]
    rows = [
        ("Important emails missed", count_missed(llm, expected), count_missed(baseline, expected)),
        ("Correct priority", correct(llm), correct(baseline)),
        ("Emails without a summary", sum(p is None for p in llm.values()), "-"),
        ("Invented deadlines, before check", invented_before, "-"),
        ("Invented deadlines, after check", invented_after, "-"),
        ("Seconds per email (average)", f"{sum(rest) / len(rest):.1f}", "0.0"),
        ("Seconds for the first email", f"{first:.1f}", "-"),
    ]
    print(f"\n{'Metric':<34}{config.MODEL:<14}keywords")
    for name, llm_value, baseline_value in rows:
        print(f"{name:<34}{llm_value!s:<14}{baseline_value}")

    for title, predicted in ((config.MODEL, llm), ("keywords", baseline)):
        print(f"\nWrong with {title}:")
        for email in emails:
            if predicted[email.id] != expected[email.id]:
                print(f"  {email.id}  {email.subject}: said {predicted[email.id]}, "
                      f"expected {expected[email.id]}")


if __name__ == "__main__":
    main()
