"""Save a small random sample of the Podesta and DNC emails, text only.

Attachments are never written to disk: some of them may contain malware.
"""

import email
import json
import random
import sys
import time
from email import policy
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config

OUTPUT = config.ROOT / "data" / "public" / "wikileaks.json"
LAST_ID = {"podesta": 50000, "dnc": 40000}
HOW_MANY = 20
PAUSE_SECONDS = 1.0
MAX_SECONDS = 240


def read_text_only(raw: bytes) -> dict | None:
    """Keep sender, subject, date and the text part. None if there is no text."""
    message = email.message_from_bytes(raw, policy=policy.default)
    part = message.get_body(preferencelist=("plain", "html"))
    if part is None or message["Date"] is None or message["From"] is None:
        return None
    sender = message["From"].addresses[0]
    return {
        "sender_name": sender.display_name or sender.addr_spec,
        "sender_address": sender.addr_spec,
        "subject": str(message["Subject"] or ""),
        "body": part.get_content(),
        "received_at": message["Date"].datetime.isoformat(),
    }


def main() -> None:
    """Download slowly, one email at a time, and save what was collected."""
    chosen = random.Random(7)
    mails = []
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        for source, last in LAST_ID.items():
            count, start = 0, time.monotonic()
            while count < HOW_MANY and time.monotonic() - start < MAX_SECONDS / 2:
                number = chosen.randint(1, last)
                try:
                    reply = client.get(f"https://wikileaks.org/{source}-emails/get/{number}")
                    mail = read_text_only(reply.content) if reply.status_code == 200 else None
                except (httpx.HTTPError, LookupError, ValueError, AttributeError):
                    mail = None
                if mail:
                    count += 1
                    mails.append({"id": f"{source}-{count:02d}", **mail})
                time.sleep(PAUSE_SECONDS)
            print(f"{source}: {count} emails")
    OUTPUT.write_text(json.dumps(mails, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
