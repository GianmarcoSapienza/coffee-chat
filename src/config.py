"""Settings, all in one place."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAKE_EMAILS_PATH = ROOT / "data" / "fake" / "emails.json"

MODEL = "qwen3.5:4b"
PAGE_LANGUAGE = "Italian"
MAX_BODY_CHARS = 4000

TEMPLATE_PATH = ROOT / "templates" / "today.html"
OUTPUT_PATH = ROOT / "output" / "today.html"
