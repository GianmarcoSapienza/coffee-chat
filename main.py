"""Entry point: python main.py --source fake"""

import argparse
import sys

from src import config
from src.mail_source import load_fake_emails


def main() -> None:
    """Read the command line and run the steps in order."""
    parser = argparse.ArgumentParser(description="Before Coffee")
    parser.add_argument("--source", choices=["fake"], default="fake")
    parser.add_argument("--list", action="store_true", help="only print senders and subjects")
    args = parser.parse_args()

    # The Windows console is not always UTF-8 and would crash on some characters.
    sys.stdout.reconfigure(encoding="utf-8")

    emails = load_fake_emails(config.FAKE_EMAILS_PATH)

    if args.list:
        for email in emails:
            print(f"{email.sender_name:<28} {email.subject}")


if __name__ == "__main__":
    main()
