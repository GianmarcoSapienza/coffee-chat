"""Where emails come from. Every source returns the same list of Email."""

import json
from pathlib import Path

from src.models import Email


def load_fake_emails(path: Path) -> list[Email]:
    """Read the invented emails from a JSON file."""
    items = json.loads(path.read_text(encoding="utf-8"))
    return [Email.model_validate(item) for item in items]
