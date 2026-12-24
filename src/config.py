"""Settings, all in one place."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAKE_EMAILS_PATH = ROOT / "data" / "fake" / "emails.json"
