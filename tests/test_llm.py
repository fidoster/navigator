"""Provider selection, schema validation and the DeepSeek retry path (no network)."""

import json
from types import SimpleNamespace

import pytest

from navigator import llm, schemas
from navigator.validate import validate

ENV = ["NAVIGATOR_MODE", "NAVIGATOR_PROVIDER", "DEEPSEEK_API_KEY",
       "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in ENV:
        monkeypatch.delenv(key, raising=False)


def test_provider_defaults_to_demo():
    assert llm.provider() == "demo"


def test_provider_prefers_deepseek_key(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "x")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "y")
    assert llm.provider() == "deepseek"


def test_provider_can_be_forced(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "x")
    monkeypatch.setenv("NAVIGATOR_PROVIDER", "anthropic")
    assert llm.provider() == "anthropic"
    monkeypatch.setenv("NAVIGATOR_MODE", "demo")
    assert llm.provider() == "demo"


def test_validate_accepts_and_rejects():
    schema = schemas.TASK_CLASSIFICATION
    assert validate({"category": "red", "rationale": "x"}, schema) == []
    problems = validate({"category": "purple", "extra": 1}, schema)
    assert any("must be one of" in p for p in problems)
    assert any("rationale is missing" in p for p in problems)
    assert any("extra is not allowed" in p for p in problems)


def test_validate_integer_excludes_bool():
    assert validate(True, {"type": "integer"}) == ["$ must be an integer"]
    assert validate(3, {"type": "integer"}) == []


def _response(content, finish="stop"):
    return SimpleNamespace(
        choices=[SimpleNamespace(finish_reason=finish, message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5))


class FakeCompletions:
    def __init__(self, replies):
        self.replies, self.calls = list(replies), []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.replies.pop(0)


def _deepseek(monkeypatch, replies):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    client = llm.DeepSeekJSON()
    fake = FakeCompletions(replies)
    client.client = SimpleNamespace(chat=SimpleNamespace(completions=fake))
    return client, fake


def test_deepseek_retries_once_on_bad_json(monkeypatch):
    good = json.dumps({"category": "green", "rationale": "Grammar check."})
    client, fake = _deepseek(monkeypatch, [_response("not json"), _response(good)])
    data, meta = client.generate("sys", "task", schemas.TASK_CLASSIFICATION)
    assert data["category"] == "green"
    assert meta["attempts"] == 2 and meta["provider"] == "deepseek"
    assert fake.calls[0]["response_format"] == {"type": "json_object"}
    assert "not valid JSON" in fake.calls[1]["messages"][-1]["content"]


def test_deepseek_gives_up_after_two_bad_answers(monkeypatch):
    bad = json.dumps({"category": "purple", "rationale": "?"})
    client, _ = _deepseek(monkeypatch, [_response(bad), _response(bad)])
    with pytest.raises(llm.LLMError):
        client.generate("sys", "task", schemas.TASK_CLASSIFICATION)


def test_deepseek_length_cutoff_is_reported(monkeypatch):
    client, _ = _deepseek(monkeypatch, [_response("{", finish="length")])
    with pytest.raises(llm.LLMError, match="too long"):
        client.generate("sys", "task", schemas.TASK_CLASSIFICATION)
