"""The data shapes shared by every module."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

Priority = Literal["important", "reply", "info", "skip"]


class Email(BaseModel):
    """One received email, whatever mailbox it comes from."""

    id: str
    sender_name: str
    sender_address: str
    subject: str
    body: str
    received_at: datetime


class MailSummary(BaseModel):
    """What the local LLM answers about one email."""

    sender: str
    request: str
    deadline_quote: str | None
    priority: Priority
