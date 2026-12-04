# Architecture

```mermaid
flowchart LR
    UI[Browser<br/>templates + vanilla JS] -->|JSON POST| GUARD[Access code + rate limit<br/>app.py]
    GUARD --> API[Flask routes<br/>app.py]
    API --> SVC[Navigator<br/>services.py]
    SVC --> VAL[Input checks<br/>length, required fields]
    VAL --> PRIV[Privacy filter<br/>privacy.py]
    PRIV -->|API key set| LLM[DeepSeekJSON, OpenAIJSON<br/>or ClaudeJSON, llm.py]
    PRIV -->|no key| DEMO[Rule-based engine<br/>demo.py]
    POL[(Policy text<br/>policy.py)] --> PROMPTS[System prompts<br/>prompts.py]
    PROMPTS --> LLM
    SCH[(JSON schemas<br/>schemas.py)] --> LLM
    LLM --> CHECK[Schema check<br/>validate.py]
    CHECK -->|valid JSON| SVC
    DEMO -->|same JSON shape| SVC
    SVC --> API --> UI
    UI -->|one case per request| EVAL[Evaluation<br/>evaluation.py]
    EVAL --> SVC
    CASES[(eval_cases.json)] --> EVAL
    RES[(eval_results_*.json<br/>published run)] --> EVAL
```

## Request flow (Assignment check)

1. `teacher.js` posts `{assignment, course}` to `/api/analyze`.
2. `Navigator.analyze_assignment` checks the input (required, at most 12,000 characters).
3. `privacy.redact` replaces identity codes, IBANs, emails and phone numbers with placeholders and counts them.
4. The model client sends the teacher system prompt, the redacted text and the `ASSIGNMENT_ANALYSIS` schema. `DeepSeekJSON` puts the schema in the system prompt and uses JSON mode; `OpenAIJSON` and `ClaudeJSON` pass it as structured output. All three check the answer with `validate.py`, and the DeepSeek and OpenAI clients retry once with the problem explained if the check fails.
5. The route returns `{result, meta, privacy}`. `meta` has the model, time and token counts; `privacy` lists what was removed.
6. `teacher.js` builds the result with DOM nodes and `textContent`.

## Error handling

| Where | What happens |
|---|---|
| Empty or too long input | `InputError` → HTTP 400 → message under the form |
| Missing or wrong access code | HTTP 401 → "This demo needs an access code" |
| Too many calls from one visitor | HTTP 429 → "Too many requests" |
| Bad key, provider busy, no credit (402), network | `LLMError` with a plain message → HTTP 502 → message in the results area |
| DeepSeek or OpenAI answer fails the schema check | One retry with the problem explained; a second failure becomes `LLMError` |
| Claude refuses | Server-side fallback retries on a fallback model; if the whole chain refuses, `LLMError` |
| Answer cut off at `max_tokens` | `LLMError` asking for a shorter text |
| Account without the fallback beta | `ClaudeJSON` retries once as a plain request and stops using the beta |

## Evaluation

The design has to work on serverless hosting, where a request has a time limit, background threads stop when the response is sent, and the filesystem is read-only.

1. On load, the page calls `GET /api/eval/results`. It gets the case ids and the published run for the active provider (`data/eval_results_openai.json`, made with `scripts/run_eval.py` and committed), or the demo baseline if there is none.
2. **Run evaluation** sends `POST /api/eval/case {id}` for every case, four at a time, and updates the progress bar. Each request classifies one case and takes a few seconds.
3. The page posts the collected predictions to `POST /api/eval/summary`. The server takes the reference labels from its own case file (never from the client), computes the metrics and returns them.

Nothing is written on the server during a browser run.

## Why these choices

- **Flask with server-rendered pages and small JS files**: the brief asked for Flask; no build step keeps the repo easy to run and review.
- **One policy module**: the prompts, the demo rules and the UI legend read the same data, so they cannot drift apart.
- **Schema-checked JSON instead of parsing text**: removes a whole class of parsing bugs and makes the colour labels reliable, with either provider.
- **No database or admin panel**: the app keeps no user data, so configuration lives in environment variables and there is nothing to administer.
- **Demo engine with identical output shape**: the UI and tests run without a key, and the engine doubles as the evaluation baseline.
