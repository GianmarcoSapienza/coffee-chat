"""Tests for the summarizer, with a pretend Ollama."""

from datetime import datetime
from types import SimpleNamespace

import ollama
import pytest

from src import summarizer
from src.models import Email

EMAIL = Email(id="1", sender_name="Marco", sender_address="marco@example.com",
              subject="Fattura", body="raw", received_at=datetime(2026, 12, 10))


def use_answer(monkeypatch, answer):
    """Replace the Ollama client: return the text, or raise the error."""

    class FakeClient:
        def __init__(self, **_):
            pass

        def chat(self, **_):
            if isinstance(answer, Exception):
                raise answer
            return SimpleNamespace(message=SimpleNamespace(content=answer))

    monkeypatch.setattr(summarizer.ollama, "Client", FakeClient)


def test_good_answer(monkeypatch):
    use_answer(monkeypatch, '{"sender": "Marco", "request": "Vuole la fattura.", '
                            '"deadline_quote": null, "priority": "important"}')
    assert summarizer.summarize(EMAIL, "text", "m", "Italian").priority == "important"


@pytest.mark.parametrize(
    "answer",
    ["", "not json", '{"sender": "x"}', ConnectionError(), ollama.ResponseError("boom")],
)
def test_bad_answer_gives_none(monkeypatch, answer):
    use_answer(monkeypatch, answer)
    assert summarizer.summarize(EMAIL, "text", "m", "Italian") is None


def test_email_goes_in_the_user_message_and_language_in_the_rules():
    system, user = summarizer.build_messages(EMAIL, "", "Italian")
    assert "Italian" in system["content"] and "Marco" not in system["content"]
    assert "Fattura" in user["content"] and "only the subject" in user["content"]


@pytest.mark.parametrize(
    ("error", "text"),
    [(ConnectionError(), "non è acceso"), (ollama.ResponseError("x", 404), "ollama pull m")],
)
def test_clear_message_when_ollama_is_not_ready(monkeypatch, error, text):
    def fail(_):
        raise error

    monkeypatch.setattr(summarizer.ollama, "show", fail)
    with pytest.raises(summarizer.OllamaNotReady, match=text):
        summarizer.check_ollama("m")
