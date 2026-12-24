"""Pick real business emails from the public datasets in data/public/.

The choice is random but repeatable: files are ordered by the hash of their name.
The emails stay in data/public/, which git ignores: they were written by real people.
"""

import email
import hashlib
import json
import re
import sys
import tarfile
from datetime import datetime, timezone
from email import policy
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.models import Email

PUBLIC = config.ROOT / "data" / "public"
SAMPLE_PATH = PUBLIC / "sample.json"
HOW_MANY = {"enron": 60, "berkeley": 20, "w3c": 40}

# Truly urgent emails are rare, so these were picked by hand from a second random
# group of Enron inbox emails. They only measure how many important ones are missed.
URGENT = {
    "00540a5a1e07", "00854ef31980", "008f06050a36", "00979e232595",
    "00a97eef75f9", "00d1f3c5f5eb", "00f8133a38e4", "028c38915bad",
    "02b93159cdc4",
}


def rank(name: str) -> str:
    """A random-looking but always equal position for a file."""
    return hashlib.sha256(name.encode("utf-8")).hexdigest()


def parse_message(raw: bytes) -> dict:
    """Read one classic email file."""
    message = email.message_from_bytes(raw, policy=policy.compat32)
    address = parseaddr(message.get("From", ""))[1]
    name = re.sub(r"\s*[<\[(].*|\"|</O=.*", "", message.get("X-From", "") or "").strip()
    payload = message.get_payload(decode=True) or b""
    return {
        "sender_name": name or address,
        "sender_address": address,
        "subject": str(message.get("Subject", "")).replace("\n", " "),
        "body": payload.decode("utf-8", errors="replace"),
        "received_at": parsedate_to_datetime(message["Date"]).isoformat(),
    }


def read_enron() -> tuple[list[dict], list[dict]]:
    """One inbox email per employee, so that nobody dominates, plus the urgent ones."""
    best: dict[str, tuple[str, bytes]] = {}
    urgent: dict[str, bytes] = {}
    with tarfile.open(PUBLIC / "enron.tar.gz", "r|gz") as archive:
        for member in archive:
            parts = member.name.split("/")
            if not (member.isfile() and len(parts) == 4 and parts[2] == "inbox"):
                continue
            user, position = parts[1], rank(member.name)
            if position[:12] in URGENT:
                urgent[position] = archive.extractfile(member).read()
            elif user not in best or position < best[user][0]:
                best[user] = (position, archive.extractfile(member).read())
    chosen = sorted(best.values())[: HOW_MANY["enron"]]
    return (
        [parse_message(raw) for _, raw in chosen],
        [parse_message(urgent[key]) for key in sorted(urgent)],
    )


def read_berkeley() -> list[dict]:
    """Emails from the set that Berkeley students annotated by topic."""
    with tarfile.open(PUBLIC / "enron_berkeley.tar.gz") as archive:
        names = [n for n in archive.getnames() if re.search(r"/\d+/\d+\.txt$", n)]
        chosen = sorted(names, key=rank)[: HOW_MANY["berkeley"]]
        return [parse_message(archive.extractfile(name).read()) for name in chosen]


def read_w3c() -> list[dict]:
    """Messages saved from the public W3C mailing list pages."""
    mails = []
    paths = sorted((PUBLIC / "w3c").glob("*.html"), key=lambda path: rank(path.name))
    for path in paths[: HOW_MANY["w3c"]]:
        page = path.read_text(encoding="utf-8")
        soup = BeautifulSoup(page, "html.parser")
        sent = re.search(r'<!-- isosent="(\d{8})(\d{6})" -->', page)
        mails.append({
            "sender_name": re.search(r'<!-- name="(.*?)" -->', page).group(1),
            "sender_address": path.name.split("_")[0] + "@w3.org",
            "subject": soup.h1.get_text(),
            "body": soup.find(class_="body").get_text(),
            "received_at": datetime.strptime("".join(sent.groups()), "%Y%m%d%H%M%S").replace(
                tzinfo=timezone.utc).isoformat(),
        })
    return mails


def main() -> None:
    """Write data/public/sample.json."""
    sys.stdout.reconfigure(encoding="utf-8")
    sample = []
    enron, urgent = read_enron()
    groups = {"enron": enron, "berkeley": read_berkeley(), "w3c": read_w3c(), "urgent": urgent}
    for source, mails in groups.items():
        print(f"{source}: {len(mails)} emails")
        for number, mail in enumerate(mails, start=1):
            sample.append(Email(id=f"{source}-{number:02d}", **mail).model_dump(mode="json"))
    SAMPLE_PATH.write_text(json.dumps(sample, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
