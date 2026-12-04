# AI Use Navigator

A Flask app that turns a university's published AI guidelines into a working tool for teachers and students.

Many Finnish universities of applied sciences follow Arene's traffic-light model for AI use: blue (required, report it), yellow (allowed, report it), green (allowed, no report) and red (prohibited). Each course can set its own rules, so every teacher has to apply the model to every assignment by hand, and students keep asking the same question: can I use AI for this? AI Use Navigator answers that question for both sides and measures how reliable its answers are.

![Assignment check: one colour per sub-task, with the reason and the guideline basis](screenshots/en-02-assignment-check-result.png)

Live demo: https://ai-use-navigator.vercel.app (Finnish by default, [English version](https://ai-use-navigator.vercel.app/?lang=en)).

## Features

| Screen | Who it is for | What it does |
|---|---|---|
| **Assignment check** | Teachers | Splits an assignment into sub-tasks and proposes a colour for each, with the reason and the guideline point it rests on. Writes student instructions in English and Finnish and an AI-use declaration template. |
| **Can I use AI?** | Students | Takes the task, the intended AI use and (if known) the course colour. Returns a clear verdict, what the student still has to do, and a ready-to-edit disclosure statement when reporting is required. |
| **Persona review** | Teachers, learning designers | Four synthetic students with different language levels, AI experience and motives read the instructions. They report what confuses them and which loopholes they see, and the app suggests rewrites. |
| **Evaluation** | Developers, the project team | Runs 16 realistic tasks from different study fields with reference labels and reports accuracy, a confusion matrix, recall per colour, latency and consistency across repeated runs. |

| | |
|---|---|
| ![Can I use AI? A red verdict in Finnish](screenshots/fi-03-student-check.png) | ![Persona review in English](screenshots/en-04-persona-review.png) |
| ![Evaluation in Finnish: 98% accuracy](screenshots/fi-05-evaluation.png) | ![How it works](screenshots/en-06-how-it-works.png) |

Every screen also works on a phone:

<p>
  <img src="screenshots/fi-phone-student-check.png" alt="Student check on a phone, in Finnish" width="260">
  <img src="screenshots/en-phone-assignment-check.png" alt="Assignment check on a phone, in English" width="260">
</p>

`screenshots/` holds all six screens in both languages (`en-…` and `fi-…`).

## Quick start

Requires Python 3.10+.

```bash
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt

copy .env.example .env          # then put your key in .env (git-ignored)
python app.py                   # open http://127.0.0.1:5000
```

Without an API key the app starts in **demo mode**: a rule-based engine returns the same JSON shapes, so every screen works without credentials. The sidebar always shows which engine is active.

Other commands:

```bash
pytest                                   # 55 tests, no key needed, no network calls
python scripts/run_eval.py --runs 3      # evaluation from the command line, saves the results
python scripts/take_screenshots.py       # regenerate the screenshots in English and Finnish
                                         # (app must be running; --url points it at a deployment)
```

## English and Finnish

Every screen works in English and Finnish. The EN | FI switch sits in the sidebar (and in the top bar on phones) and stores the choice in a cookie. Finnish is the default for a first visit; a link with `?lang=en` opens the English version directly, for example `https://your-app.vercel.app/?lang=en`.

The language also reaches the answers. In Finnish the model writes its explanations, examples, declarations and persona feedback in Finnish, while the colour and verdict values stay fixed English codes so the schema check still applies. The demo engine has Finnish versions of all its texts and recognises Finnish keywords such as *kypsyysnäyte* and *kielioppi*. The evaluation's 16 test tasks stay in English.

All interface text lives in `navigator/i18n.py`, keyed by the English wording. `tests/test_i18n.py` fails if a template or script uses a string that has no Finnish entry. The Finnish wording was written for this prototype and should be reviewed by a native speaker before wider use.

## Model providers

The app supports three providers and picks one from the keys it finds:

| Provider | Key | Default model | How the JSON shape is enforced |
|---|---|---|---|
| DeepSeek | `DEEPSEEK_API_KEY` | `deepseek-flash` | JSON mode, then a local schema check; one automatic retry that tells the model what was wrong |
| OpenAI | `OPENAI_API_KEY` | `gpt-6-luna` (change with `OPENAI_MODEL`) | Structured Outputs with the JSON schema, plus the same local check; falls back to JSON mode if a model rejects the schema |
| Anthropic | `ANTHROPIC_API_KEY` | `claude-opus-5-5` | Structured output with the JSON schema, plus the same local check |

With several keys the order is DeepSeek, OpenAI, Anthropic; `NAVIGATOR_PROVIDER=openai` (or `deepseek`, `anthropic`) picks one explicitly. `gpt-6-luna` is OpenAI's cheapest current GPT model ($0.10 input and $0.50 output per million tokens in December 2026, half the price of `gpt-5.6-luna`), and the app runs it with low reasoning effort to keep answers fast. All options are listed in `.env.example`.

## Deploying on Vercel

The app runs on Vercel's Python runtime without extra configuration: Vercel finds the module-level `app` in `app.py` and installs `requirements.txt`.

1. Push the folder to a GitHub repository. `.env` is git-ignored, so the key stays on your machine.
2. In Vercel, choose **Add New → Project** and import the repository.
3. Under **Settings → Environment Variables**, add:
   - `DEEPSEEK_API_KEY` or `OPENAI_API_KEY`: your key (with both, add `NAVIGATOR_PROVIDER=openai` to use OpenAI)
   - `NAVIGATOR_ACCESS_CODE`: any passphrase, for example `navigator-2026`
4. Deploy, then share the link with the code attached: `https://your-app.vercel.app/?code=navigator-2026`

The page saves the code in the visitor's browser and removes it from the address bar. Anyone without the code can still open every page and read the published evaluation, but cannot make AI calls.

### No admin panel

The app stores no accounts, submissions or settings, so there is nothing to administer. Configuration lives in the environment variables above, and three limits protect the API budget:

1. **Access code.** AI calls need the code from the shared link.
2. **Rate limit.** 120 AI calls per visitor per 10 minutes (`NAVIGATOR_RATE_LIMIT`). Each serverless instance counts on its own, so this stops runaway scripts; the prepaid balance below is the hard cap.
3. **Prepaid balance.** DeepSeek and OpenAI API accounts run on prepaid credit. When it runs out, the app shows "The AI service account has run out of credit." Top up a small amount and keep auto-recharge off, and that is the most the demo can ever cost.

To change the code or the provider, edit the variable in Vercel and redeploy.

## How it works

```
browser ──► Flask route ──► access code + rate limit ──► validate input ──► privacy filter
                                                                                   │
        UI renders text ◄── JSON ◄── schema check ◄── DeepSeek / OpenAI / Claude ◄─┤
                                                                                   └─► demo engine (no key)
```

1. **Policy as data.** `navigator/policy.py` holds a close paraphrase of the guidelines. Every prompt embeds the same text, so the teacher view, the student view and the evaluation all apply one set of rules.
2. **Privacy filter first.** `navigator/privacy.py` removes Finnish identity codes, emails, phone numbers and IBANs before any text leaves the app, because the guidelines forbid entering personal data into AI tools. The UI shows what was removed.
3. **Checked JSON.** Every answer is validated against the schema in `navigator/schemas.py` before the UI sees it. Colours are an enum, so a label outside the policy cannot appear.
4. **Safe rendering.** The front end inserts model output with `textContent` only. Nothing the model writes can run as HTML or script in the page.
5. **Short requests.** The evaluation runs one case per request from the browser, four at a time, so no request comes near a serverless time limit and nothing depends on a background thread.

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). A file-by-file guide: [CODE_WALKTHROUGH.md](CODE_WALKTHROUGH.md).

## Evaluation

The evaluation set (`data/eval_cases.json`) has four cases per colour, drawn from nursing, ICT, business, design, language studies and other fields. Some cases state the rule outright ("without notes"), others only imply it through the learning goal ("so the teacher can assess your own speaking level").

| Engine | Accuracy | Same answer in all 3 runs | Time per call |
|---|---|---|---|
| Rule-based demo engine (baseline) | 69% | n/a | under 0.01 s |
| `gpt-6-luna`, low reasoning effort | 98% (47 of 48) | 94% (15 of 16 cases) | 1.3 s |

The demo engine misses the implicit cases. `gpt-6-luna` labelled every case correctly at least twice out of three; its one miss was case G4 (green), which it called yellow in one run. The published run is in `data/eval_results_openai.json`.

To publish a new score, run `python scripts/run_eval.py --runs 3` with a key set locally, or `python scripts/run_eval.py --runs 3 --url https://your-app.vercel.app` to classify through a deployed app so the key never leaves Vercel. Either way the script writes `data/eval_results_<provider>.json`; commit that file and the deployed page shows the run when it opens. Visitors with the access code can start a fresh run in the browser.

The reference labels were written by the author from the guidelines. They are a starting point and should be reviewed by teachers before the numbers are used for any decision.

## Design decisions

- **The teacher decides.** The app proposes colours and explains them. Course rules stay a teacher's call, which matches the guideline's own precedence rule.
- **Colour carries meaning only.** The interface is neutral grey and black; the four policy colours are the only colours on screen, so a coloured element always means a category.
- **Bilingual output.** Student instructions come in English and Finnish because Finnish universities of applied sciences teach in both.
- **Runs without a key.** Demo mode lets anyone try the app and keeps the test suite free of API calls.

## Limitations

- Names cannot be detected reliably with patterns, so users are asked not to paste them.
- The policy text is a paraphrase read on 4 December 2026 and has to be updated when the guidelines change.
- Persona feedback is a design aid for finding problems early. It does not replace asking real students.
- Independent prototype. It is not an official university service.

## Use of AI in building this app

I built this app with an AI coding assistant (Claude) and reviewed, ran and tested every part. The structure, the evaluation design and the persona method come from my doctoral research on LLM chatbots and AI personas in education.
