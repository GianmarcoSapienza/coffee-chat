"""Tests for the JSON mail source and the invented emails."""

from src import config
from src.mail_source import load_json_emails


def test_loads_twenty_emails_with_unique_ids_and_example_addresses():
    emails = load_json_emails(config.SOURCES["fake"])
    assert len({email.id for email in emails}) == len(emails) == 20
    assert all(email.sender_address.endswith("example.com") for email in emails)
