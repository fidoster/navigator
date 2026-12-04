"""Model clients. Each returns (data, meta) where data matches the given schema.

Two providers are supported, chosen with NAVIGATOR_PROVIDER or, if unset, by
which API key is present:
  - deepseek  : DeepSeek API (OpenAI-compatible), JSON mode + local validation
  - anthropic : Claude API, structured output with a JSON schema
Without a key the app uses the rule-based demo engine instead (demo.py).
"""

import json
import os
import time

from .validate import validate


class LLMError(Exception):
    """An error that is safe to show to the user."""


def provider() -> str:
    """Return 'deepseek', 'anthropic' or 'demo'."""
    if os.environ.get("NAVIGATOR_MODE", "").lower() == "demo":
        return "demo"
    chosen = os.environ.get("NAVIGATOR_PROVIDER", "").lower()
    if chosen in ("deepseek", "anthropic"):
        return chosen
    if os.environ.get("DEEPSEEK_API_KEY"):
        return "deepseek"
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        return "anthropic"
    return "demo"


def live_mode_available() -> bool:
    return provider() != "demo"


def make_client():
    name = provider()
    if name == "deepseek":
        return DeepSeekJSON()
    if name == "anthropic":
        return ClaudeJSON()
    return None


def _parse_and_check(text: str, schema: dict) -> tuple[dict | None, str]:
    """Parse model text as JSON and validate it. Returns (data, problem)."""
    if not text or not text.strip():
        return None, "The answer was empty."
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None, "The answer was not valid JSON."
    problems = validate(data, schema)
    if problems:
        return None, "The JSON did not match the schema: " + "; ".join(problems[:5])
    return data, ""


class DeepSeekJSON:
    """DeepSeek through its OpenAI-compatible API, in JSON output mode."""

    BASE_URL = "https://api.deepseek.com"

    def __init__(self):
        from openai import OpenAI  # imported here so the demo needs no extra package

        self.client = OpenAI(api_key=os.environ.get("DEEPSEEK_API_KEY"),
                             base_url=self.BASE_URL, timeout=120, max_retries=2)
        self.model = os.environ.get("NAVIGATOR_MODEL", "deepseek-flash")
        thinking = os.environ.get("NAVIGATOR_THINKING", "").lower()
        self.extra_body = {"thinking": {"type": thinking}} if thinking in ("enabled", "disabled") else None

    def _call(self, messages, max_tokens):
        import openai

        try:
            return self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                max_tokens=max_tokens,
                extra_body=self.extra_body,
            )
        except openai.AuthenticationError:
            raise LLMError("The API key was rejected. Check DEEPSEEK_API_KEY.")
        except openai.RateLimitError:
            raise LLMError("The AI service is busy right now. Try again in a minute.")
        except openai.APIStatusError as err:
            if err.status_code == 402:
                raise LLMError("The AI service account has run out of credit.")
            if err.status_code in (400, 422):
                raise LLMError(f"The request was rejected: {err.message}")
            raise LLMError(f"The AI service returned an error ({err.status_code}). Try again.")
        except openai.APITimeoutError:
            raise LLMError("The AI service took too long to answer. Try again.")
        except openai.APIConnectionError:
            raise LLMError("Could not reach the AI service. Check the internet connection.")

    def generate(self, system: str, prompt: str, schema: dict,
                 effort: str = "medium", max_tokens: int = 8000):
        started = time.perf_counter()
        system_json = (
            f"{system}\n\nOutput format: reply with one json object only, no prose. "
            f"It must match this JSON Schema exactly (all fields required, no extra fields):\n"
            f"{json.dumps(schema, ensure_ascii=False)}"
        )
        messages = [{"role": "system", "content": system_json},
                    {"role": "user", "content": prompt}]
        usage_in = usage_out = 0
        problem = ""
        for attempt in range(2):  # one retry with the problem explained
            response = self._call(messages, max_tokens)
            usage_in += getattr(response.usage, "prompt_tokens", 0) or 0
            usage_out += getattr(response.usage, "completion_tokens", 0) or 0
            choice = response.choices[0]
            if choice.finish_reason == "length":
                raise LLMError("The answer was too long. Try a shorter text.")
            text = choice.message.content or ""
            data, problem = _parse_and_check(text, schema)
            if data is not None:
                return data, {
                    "engine": "live", "provider": "deepseek", "model": self.model,
                    "seconds": round(time.perf_counter() - started, 1),
                    "input_tokens": usage_in, "output_tokens": usage_out,
                    "attempts": attempt + 1,
                }
            messages += [{"role": "assistant", "content": text or "(empty)"},
                         {"role": "user", "content": f"{problem} Reply again with the corrected json object only."}]
        raise LLMError("The model returned an answer in the wrong format. Please try again.")


class ClaudeJSON:
    """Claude through the Anthropic API, with structured output."""

    FALLBACK_BETA = "server-side-fallback-2026-07-01"

    def __init__(self):
        import anthropic

        self.anthropic = anthropic
        self.client = anthropic.Anthropic()
        self.model = os.environ.get("NAVIGATOR_MODEL", "claude-opus-5-5")
        self.use_fallbacks = os.environ.get("NAVIGATOR_FALLBACKS", "on") != "off"

    def _create(self, **params):
        if self.use_fallbacks:
            try:
                # On a policy refusal the API re-runs the request on a fallback
                # model inside the same call.
                return self.client.beta.messages.create(
                    betas=[self.FALLBACK_BETA], fallbacks="default", **params)
            except self.anthropic.BadRequestError as err:
                if "fallback" not in str(err).lower():
                    raise
                self.use_fallbacks = False  # account without the beta: plain call
        return self.client.messages.create(**params)

    def generate(self, system: str, prompt: str, schema: dict,
                 effort: str = "medium", max_tokens: int = 16000):
        a = self.anthropic
        started = time.perf_counter()
        try:
            response = self._create(
                model=self.model, max_tokens=max_tokens, system=system,
                messages=[{"role": "user", "content": prompt}],
                output_config={"effort": effort,
                               "format": {"type": "json_schema", "schema": schema}},
            )
        except a.AuthenticationError:
            raise LLMError("The API key was rejected. Check ANTHROPIC_API_KEY.")
        except a.PermissionDeniedError:
            raise LLMError("The API key does not have access to this model.")
        except a.RateLimitError:
            raise LLMError("The AI service is busy right now. Try again in a minute.")
        except a.BadRequestError as err:
            raise LLMError(f"The request was rejected: {err.message}")
        except a.APIStatusError as err:
            raise LLMError(f"The AI service returned an error ({err.status_code}).")
        except a.APIConnectionError:
            raise LLMError("Could not reach the AI service. Check the internet connection.")

        if response.stop_reason == "refusal":
            raise LLMError("The model declined this request. Try rephrasing the text.")
        if response.stop_reason == "max_tokens":
            raise LLMError("The answer was too long. Try a shorter text.")
        text = next((b.text for b in response.content if b.type == "text"), "")
        data, problem = _parse_and_check(text, schema)
        if data is None:
            raise LLMError("The model returned an unreadable answer. Please try again.")
        return data, {
            "engine": "live", "provider": "anthropic",
            "model": getattr(response, "model", self.model),
            "seconds": round(time.perf_counter() - started, 1),
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
