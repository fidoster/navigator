# Code walkthrough

A file-by-file guide for reviewers, and for interview questions about the code.

## Backend (`navigator/`)

| File | What it does | Things worth knowing |
|---|---|---|
| `policy.py` | The four colours and a paraphrase of a university's AI guidelines. | Single source of truth. The prompts, the demo rules and the legend in the UI all read from here. |
| `privacy.py` | `redact(text)` replaces identity codes, IBANs, emails and phone numbers with placeholders and counts them. | Runs before every model call. Order matters: identity codes and IBANs are removed before the phone pattern runs, so their digits are not misread as phone numbers. Tested in `tests/test_privacy.py`. |
| `schemas.py` | JSON schemas for each kind of answer. | Every object sets `additionalProperties: false` and lists all fields as required. Colours are an `enum`. |
| `prompts.py` | System prompts for the teacher, student, classifier and persona calls. | All share the same policy text and a short guide for choosing a colour when the teacher has not stated one. |
| `llm.py` | `provider()` picks DeepSeek, OpenAI, Anthropic or demo from the environment. `DeepSeekJSON`, `OpenAIJSON` and `ClaudeJSON` each have `generate()`, which returns `(data, meta)`. | DeepSeek and OpenAI share `_ChatJSON` (call, local schema check, one retry). OpenAI: Structured Outputs with `strict` schema, `max_completion_tokens`, `reasoning_effort` low by default, falls back to JSON mode if the schema is rejected. DeepSeek: OpenAI-compatible client, JSON mode, schema in the system prompt, one retry when the answer fails the check, 402 mapped to "out of credit". Claude: `output_config` with `effort` and a `json_schema` format, server-side refusal fallback with a plain-call fallback for accounts without the beta, `stop_reason` checks. Both map SDK errors to a plain `LLMError` message. |
| `validate.py` | `validate(data, schema)` returns a list of problems. | Covers the subset of JSON Schema the app uses (objects, arrays, enums, strings, integers). Every answer passes through it, whichever provider wrote it. |
| `services.py` | `Navigator` class with one method per feature. | Each method: validate, redact, call the live or demo engine, return `{result, meta, privacy}`. Raises `InputError` for bad input. |
| `demo.py` | Rule-based engine used without an API key. | Returns the same JSON shapes as the model. Also the baseline in the evaluation (69% on the current set, against 98% for `gpt-6-luna`). |
| `personas.py` | The four synthetic students. | Each persona has a "lens" (time pressure, low AI experience, loophole seeking, translation) chosen to surface a different kind of problem. |
| `i18n.py` | English and Finnish interface text, Finnish colour names and personas, and the example texts. | English wording is the key, so a missing entry falls back to English. `FI_JS` is the part sent to the browser as `window.I18N`. `tests/test_i18n.py` checks that every `_()` call in the templates and every `t()` call in the scripts has a Finnish entry. |
| `evaluation.py` | Loads cases and published results, scores predictions, and `run_blocking()` for the command line. | `build_result()` takes reference labels from the server's case file, so a client cannot inflate the score. Computes accuracy, confusion matrix, recall per colour, average latency and consistency over repeated runs. |

## Web layer

| File | What it does |
|---|---|
| `app.py` | `create_app()` builds the Flask app; the module-level `app` is what Vercel serves. Page routes render templates; `/api/*` routes return JSON. A `before_request` guard checks the access code and the rate limit on live AI calls. Errors become HTTP 400 (bad input), 401 (no code), 429 (too many calls) or 502 (AI service problem) with a message the UI shows. |
| `templates/base.html` | Layout, sidebar, engine status. Passes the colour definitions to JavaScript. |
| `templates/*.html` | One template per screen. `_legend.html` is the shared colour legend. |
| `static/css/app.css` | Design tokens at the top (colours, radius, font), then components. Neutral palette; the four policy colours are the only colours used. |
| `static/js/app.js` | Shared helpers: `h()` builds DOM nodes, `postJSON()` handles errors and sends the access code, `chip()`, `copyButton()`, `privacyNotice()`, `skeleton()`. Saves a `?code=` from the link and removes it from the address bar. |
| `static/js/teacher.js` etc. | One script per screen: read the form, call the API, render the result. `evaluation.js` runs the cases four at a time and then asks the server for the metrics. |

## Security points

- Model output is inserted with `textContent`, never `innerHTML`, so it cannot inject markup or scripts.
- Personal identifiers are removed on the server before any external call.
- The API key is read from the environment and never sent to the browser.
- Live AI calls need the access code (compared in constant time) and are rate-limited per visitor.
- Inputs have length limits on both the client and the server.

## Tests (`tests/`)

- `test_privacy.py`: each identifier type, both identity-code century formats, and a check that dates and word counts are left alone.
- `test_app.py`: every page renders; each API returns the expected shape in demo mode; bad input gets HTTP 400; complete-work requests are refused; personas come back in a fixed order; the evaluation runs case by case and reports 16 cases; the summary ignores labels sent by the client; live calls need the access code and stop at the rate limit.
- `test_llm.py`: provider selection, the schema checker, the DeepSeek client's retry and error paths, and the OpenAI client's structured-output parameters, refusal handling and JSON-mode fallback, all with a fake API (no network).
- `test_i18n.py`: every template and script string has a Finnish entry, Finnish is the default, the language switch only redirects locally, and the API answers and errors come back in Finnish.

Run them with `pytest`. They need no API key.

## Likely interview questions

**Why a schema for every answer?** The UI needs fields such as `category` and `allowed_examples`. Claude's and OpenAI's structured output return JSON in that exact shape. DeepSeek's JSON mode only promises valid JSON, so the app checks the shape itself and asks once more if it is wrong. Either way the UI never sees an invalid colour.

**Why no admin panel?** The app keeps no accounts or submissions. Settings are environment variables, and cost is capped by the access code, the rate limit and the provider's prepaid balance.

**What happens if the model is wrong?** The teacher always decides, and every colour comes with a reason and a guideline basis to check. The evaluation page measures how often the model matches the reference labels.

**Why a demo engine?** So reviewers can run the app without a key, so tests do not spend money, and so the evaluation has a simple baseline to compare against.

**How would you scale this for a university?** Put it behind the university's single sign-on, store anonymised evaluation data, replace the paraphrased policy with the official text maintained by the guideline owners, and add the teachers' real colour decisions to the evaluation set.
