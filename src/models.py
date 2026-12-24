"""The data shape shared by every module."""

from datetime import datetime

from pydantic import BaseModel


class Email(BaseModel):
    """One received email, whatever mailbox it comes from."""

    id: str
    sender_name: str
    sender_address: str
    subject: str
    body: str
    received_at: datetime
