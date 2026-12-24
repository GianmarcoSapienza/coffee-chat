"""Print the numbers of PROJECT.md section 6.

python experiments/run_eval.py                      the 20 invented emails
python experiments/run_eval.py --data public --part dev    real emails, to improve the prompt
python experiments/run_eval.py --data public --part test   real emails, for the final numbers
python experiments/run_eval.py --data public --part wikileaks   the Podesta and DNC emails
"""

import argparse
import json
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

# Lets this file find src/ when it is started from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.checks import drop_invented_deadline, pair_all, quote_is_in_email
from src.cleaner import clean_body
from src.mail_source import load_json_emails
from src.models import Email, MailSummary, Priority
from src.page import render_page, save_page
from src.summarizer import OllamaNotReady, check_ollama, summarize

FAKE_LABELS = config.FAKE_EMAILS_PATH.with_name("expected.json")
PUBLIC_EMAILS = config.ROOT / "data" / "public" / "sample.json"
WIKILEAKS_EMAILS = PUBLIC_EMAILS.with_name("wikileaks.json")
PUBLIC_LABELS = config.ROOT / "data" / "public_labels.json"
GROUPS = ["important", "reply", "info", "skip"]

URGENT_WORDS = [
    "urgente", "entro", "scadenza", "scade",
    "urgent", "deadline", "by tomorrow", "by today", "expires", "asap",
    "as soon as possible", "immediately", "overdue",
    "dringend", "frist", "bis morgen", "bis heute",
    "spoed", "uiterlijk", "vandaag",
]
SKIP_WORDS = ["newsletter", "nieuwsbrief", "sconto", "offerta", "korting", "rabatt",
              "discount", "unsubscribe", "annulla iscrizione", "digest"]


def keyword_priority(email: Email, body: str) -> Priority:
    """The baseline: urgent words first, then ad words, then a question mark."""
    text = f"{email.subject}\n{body}".casefold()

    def has(words: list[str]) -> bool:
        return any(re.search(rf"(?<!\w){re.escape(word)}(?!\w)", text) for word in words)

    if has(URGENT_WORDS):
        return "important"
    if has(SKIP_WORDS):
        return "skip"
    return "reply" if "?" in text else "info"


def in_part(mail_id: str, part: str) -> bool:
    """One email out of three is for improving the prompt, the others for the final test."""
    source = mail_id.split("-")[0]
    if source in ("podesta", "dnc"):
        return part in ("wikileaks", "all")
    is_dev = int(mail_id.split("-")[1]) % 3 == 0
    return part == "all" or part == ("dev" if is_dev else "test")


def score(predicted: dict[str, str | None], expected: dict[str, str]) -> list[str]:
    """The rows of the table that both systems can fill."""
    # The hand-picked urgent emails would change the natural mix, so they count
    # only for the important ones.
    natural = [i for i in expected if not i.startswith("urgent")]
    important = [i for i in expected if expected[i] == "important"]
    called = [i for i in natural if predicted[i] == "important"]
    return [
        f"{sum(predicted[i] in ('info', 'skip') for i in important)}/{len(important)}",
        f"{sum(predicted[i] == 'important' for i in important)}/{len(important)}",
        f"{sum(expected[i] != 'important' for i in called)}/{len(called)}",
        f"{sum(predicted[i] == expected[i] for i in natural)}/{len(natural)}",
    ]


def print_report(emails: list[Email], expected: dict[str, str],
                 answers: dict[str, MailSummary | None], bodies: dict[str, str],
                 seconds: list[float]) -> None:
    """Print the table and the mistakes. Ids only: real emails are never printed."""
    llm = {i: answer.priority if answer else None for i, answer in answers.items()}
    keywords = {e.id: keyword_priority(e, bodies[e.id]) for e in emails}
    names = ["Important missed (info or skip)", "Important recognised",
             "False alarms among 'important'", "Correct priority"]
    print(f"\n{'Metric':<34}{config.MODEL:<14}keywords")
    for name, a, b in zip(names, score(llm, expected), score(keywords, expected)):
        print(f"{name:<34}{a:<14}{b}")

    before = after = shown = 0
    for email in emails:
        answer = answers[email.id]
        if answer and answer.deadline_quote:
            shown += 1
            before += not quote_is_in_email(answer.deadline_quote, email.subject, bodies[email.id])
            checked = drop_invented_deadline(answer, email.subject, bodies[email.id])
            after += checked.deadline_quote is not None and not quote_is_in_email(
                checked.deadline_quote, email.subject, bodies[email.id])
    print(f"{'Emails without a summary':<34}{sum(a is None for a in answers.values())}")
    print(f"{'Invented deadlines, before check':<34}{before}/{shown}")
    print(f"{'Invented deadlines, after check':<34}{after}")
    print(f"{'Seconds per email, average / max':<34}"
          f"{sum(seconds) / len(seconds):.1f} / {max(seconds):.1f}")

    print("\nRight label -> LLM label")
    pairs = Counter((expected[i], llm[i]) for i in expected)
    print(f"{'':<12}" + "".join(f"{group:>11}" for group in GROUPS))
    for right in GROUPS:
        print(f"{right:<12}" + "".join(f"{pairs[(right, said)]:>11}" for said in GROUPS))
    print("\nWrong:", ", ".join(f"{i} ({expected[i]}->{llm[i]})"
                                for i in expected if llm[i] != expected[i]) or "none")


def main() -> None:
    """Run LLM and baseline on the chosen emails and print the table."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", choices=["fake", "public"], default="fake")
    parser.add_argument("--part", choices=["dev", "test", "wikileaks", "all"], default="all")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        check_ollama(config.MODEL)
    except OllamaNotReady as error:
        sys.exit(str(error))

    is_public = args.data == "public"
    if is_public and not PUBLIC_EMAILS.exists():
        sys.exit("First run: python experiments/build_public_sample.py")
    labels = json.loads((PUBLIC_LABELS if is_public else FAKE_LABELS).read_text(encoding="utf-8"))
    emails = load_json_emails(PUBLIC_EMAILS if is_public else config.FAKE_EMAILS_PATH)
    if is_public and WIKILEAKS_EMAILS.exists():
        emails += load_json_emails(WIKILEAKS_EMAILS)
    emails = [email for email in emails if in_part(email.id, args.part)]
    expected = {email.id: labels[email.id] for email in emails}

    bodies, answers, seconds = {}, {}, []
    for number, email in enumerate(emails, start=1):
        print(f"\r{number}/{len(emails)}", end="", file=sys.stderr, flush=True)
        bodies[email.id] = clean_body(email.body, config.MAX_BODY_CHARS)
        start = time.perf_counter()
        answers[email.id] = summarize(email, bodies[email.id], config.MODEL, config.PAGE_LANGUAGE)
        seconds.append(time.perf_counter() - start)
    print_report(emails, expected, answers, bodies, seconds)

    if is_public:
        # output/ is ignored by git: here the owner can read the summaries.
        checked = {e.id: drop_invented_deadline(answers[e.id], e.subject, bodies[e.id])
                   for e in emails if answers[e.id]}
        html = render_page(pair_all(emails, checked), config.TEMPLATE_PATH, date.today(),
                           f"Prova su email pubbliche ({args.part}), non sulla tua posta.")
        path = config.OUTPUT_PATH.with_name(f"public-{args.part}.html")
        save_page(html, path)
        path.with_suffix(".json").write_text(json.dumps(
            {i: a.model_dump() if a else None for i, a in answers.items()},
            ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nSummaries to read: {path}")


if __name__ == "__main__":
    main()
