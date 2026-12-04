"""Provider selection, schema validation and the DeepSeek/OpenAI request paths (no network)."""

import json
from types import SimpleNamespace

import pytest

from navigator import llm, schemas
from navigator.validate import validate

ENV = ["NAVIGATOR_MODE", "NAVIGATOR_PROVIDER", "DEEPSEEK_API_KEY", "OPENAI_API_KEY",
       "OPENAI_MODEL", "OPENAI_REASONING_EFFORT", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"]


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


# OpenAI ---------------------------------------------------------------------
def _openai(monkeypatch, replies):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    client = llm.OpenAIJSON()
    fake = FakeCompletions(replies)
    client.client = SimpleNamespace(chat=SimpleNamespace(completions=fake))
    return client, fake


def test_provider_picks_openai_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "y")
    assert llm.provider() == "openai"
    monkeypatch.setenv("DEEPSEEK_API_KEY", "z")
    assert llm.provider() == "deepseek"
    monkeypatch.setenv("NAVIGATOR_PROVIDER", "openai")
    assert llm.provider() == "openai"


def test_openai_uses_structured_outputs(monkeypatch):
    good = json.dumps({"category": "red", "rationale": "Exam."})
    client, fake = _openai(monkeypatch, [_response(good)])
    data, meta = client.generate("sys", "task", schemas.TASK_CLASSIFICATION)
    call = fake.calls[0]
    assert data["category"] == "red"
    assert meta["provider"] == "openai" and meta["model"] == "gpt-6-luna"
    assert call["model"] == "gpt-6-luna"
    assert call["response_format"]["type"] == "json_schema"
    assert call["response_format"]["json_schema"]["strict"] is True
    assert call["reasoning_effort"] == "low"
    assert "max_completion_tokens" in call and "max_tokens" not in call


def test_openai_model_and_effort_can_be_changed(monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.6-luna")
    monkeypatch.setenv("OPENAI_REASONING_EFFORT", "none")
    good = json.dumps({"category": "red", "rationale": "Exam."})
    client, fake = _openai(monkeypatch, [_response(good)])
    client.generate("sys", "task", schemas.TASK_CLASSIFICATION)
    assert fake.calls[0]["model"] == "gpt-5.6-luna"
    assert fake.calls[0]["reasoning_effort"] == "none"


def test_openai_refusal_is_reported(monkeypatch):
    refusal = SimpleNamespace(
        choices=[SimpleNamespace(finish_reason="stop",
                                 message=SimpleNamespace(content=None, refusal="I can't help with that."))],
        usage=SimpleNamespace(prompt_tokens=1, completion_tokens=1))
    client, _ = _openai(monkeypatch, [refusal])
    with pytest.raises(llm.LLMError, match="declined"):
        client.generate("sys", "task", schemas.TASK_CLASSIFICATION)


def test_openai_falls_back_to_json_mode_when_schema_is_rejected(monkeypatch):
    import openai
    try:
        import httpx2 as httpx  # newer openai releases depend on httpx2
    except ImportError:
        import httpx

    good = json.dumps({"category": "green", "rationale": "Grammar."})
    client, _ = _openai(monkeypatch, [])
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        if kwargs["response_format"]["type"] == "json_schema":
            raise openai.BadRequestError(
                "Invalid schema for response_format 'answer'",
                response=httpx.Response(400, request=httpx.Request("POST", "https://api.openai.com")),
                body=None)
        return _response(good)

    client.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    data, _ = client.generate("sys", "task", schemas.TASK_CLASSIFICATION)
    assert data["category"] == "green"
    assert [c["response_format"]["type"] for c in calls] == ["json_schema", "json_object"]
