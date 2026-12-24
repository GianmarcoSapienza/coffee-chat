"""Tests for the JSON mail source and its data files."""

import json
from collections import Counter

from src import config
from src.mail_source import load_json_emails

EXPECTED_PATH = config.FAKE_EMAILS_PATH.with_name("expected.json")


def test_loads_twenty_emails_with_unique_ids():
    emails = load_json_emails(config.FAKE_EMAILS_PATH)
    assert len(emails) == 20
    assert len({email.id for email in emails}) == 20


def test_every_email_has_one_label_and_groups_are_balanced():
    emails = load_json_emails(config.FAKE_EMAILS_PATH)
    expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
    assert set(expected) == {email.id for email in emails}
    assert Counter(expected.values()) == {"important": 5, "reply": 5, "info": 5, "skip": 5}


def test_labels_are_not_stored_with_the_emails():
    items = json.loads(config.FAKE_EMAILS_PATH.read_text(encoding="utf-8"))
    allowed = {"id", "sender_name", "sender_address", "subject", "body", "received_at"}
    assert all(set(item) == allowed for item in items)


def test_only_example_addresses():
    emails = load_json_emails(config.FAKE_EMAILS_PATH)
    assert all(email.sender_address.endswith("example.com") for email in emails)
