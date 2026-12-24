"""Settings, all in one place."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {
    "fake": ROOT / "data" / "fake" / "emails.json",
    "public": ROOT / "data" / "public" / "emails.json",
}
TEMPLATE_PATH = ROOT / "templates" / "today.html"
OUTPUT_PATH = ROOT / "output" / "today.html"

MODEL = "qwen3.5:4b"
SUMMARY_LANGUAGE = "English"
MAX_BODY_CHARS = 4000
