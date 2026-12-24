"""Entry point: python main.py --source fake"""

import argparse
import sys

from src import config
from src.cleaner import clean_body
from src.mail_source import load_json_emails
from src.models import Email
from src.page import open_page, render_page, save_page
from src.summarizer import OllamaNotReady, check_ollama, summarize


def summarize_all(emails: list[Email]) -> dict[str, str]:
    """Summarise the emails one by one. The failed ones are simply missing."""
    summaries = {}
    for number, email in enumerate(emails, start=1):
        print(f"\rReading emails: {number}/{len(emails)}", end="", flush=True)
        body = clean_body(email.body, config.MAX_BODY_CHARS)
        summary = summarize(email, body, config.MODEL, config.SUMMARY_LANGUAGE)
        if summary:
            summaries[email.id] = summary
    print()
    return summaries


def main() -> None:
    """Read the command line and run the steps in order."""
    parser = argparse.ArgumentParser(description="Before Coffee")
    parser.add_argument("--source", choices=list(config.SOURCES), default="fake")
    parser.add_argument("--limit", type=int, help="read only the first N emails")
    parser.add_argument("--list", action="store_true", help="only print senders and subjects")
    args = parser.parse_args()

    # The Windows console is not always UTF-8 and would crash on some characters.
    sys.stdout.reconfigure(encoding="utf-8")

    emails = load_json_emails(config.SOURCES[args.source])[: args.limit]

    if args.list:
        for email in emails:
            print(f"{email.sender_name:<28} {email.subject}")
        return

    summaries: dict[str, str] = {}
    notice = None
    try:
        check_ollama(config.MODEL)
        summaries = summarize_all(emails)
    except OllamaNotReady as error:
        # The page still opens, so the emails are listed even without the AI.
        notice = str(error)
        print(notice)

    save_page(render_page(emails, summaries, config.TEMPLATE_PATH, notice), config.OUTPUT_PATH)
    if not open_page(config.OUTPUT_PATH):
        print(f"Open this page in the browser: {config.OUTPUT_PATH}")


if __name__ == "__main__":
    main()
