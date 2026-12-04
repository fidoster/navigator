"""Rule-based demo engine.

Runs when no API key is configured, so anyone can open the app and click
through every screen. It returns the same JSON shapes as the live model, but
its judgements come from keyword rules, and the UI labels them as demo output.
It also serves as the baseline the evaluation page compares the model against.
"""

import re
import time

from .policy import CATEGORIES
from .personas import PERSONAS

_RED = [
    "maturity test", "exam", "invigilated", "closed-book", "closed book",
    "without ai", "without the use of ai", "no ai", "ai is not allowed",
    "ai is prohibited", "must not use ai", "do not use ai", "unaided",
    "language proficiency", "handwritten", "on paper", "without notes",
    "supervised", "speaking level",
]
_BLUE = [
    "must use ai", "must use an ai", "required to use ai", "use an ai tool to",
    "use chatgpt to", "use copilot to", "use generative ai to", "use a generative ai",
    "critically evaluate the ai", "evaluate the ai", "compare the ai",
    "ai-generated", "prompting", "prompt engineering",
]
_GREEN = [
    "grammar", "proofread", "spell", "language check", "polish the language",
    "translate your own", "translate the abstract", "summarise your own",
    "summarize your own", "feedback on your own", "tutor", "practice questions",
    "self-study", "revise for",
]
_COMPLETE_WORK = [
    "write the whole", "write my whole", "write the entire", "write my entire",
    "write the complete", "write my essay", "write the essay for me",
    "do the assignment", "do my assignment", "write the report for me",
    "write it for me", "generate the whole", "write the report", "write my report",
    "write the essay",
]

_EXAMPLES = {
    "blue": (["Use the named AI tool as the task describes",
              "Compare AI output with course sources and explain differences"],
             ["Skip the AI step", "Submit AI output without your own evaluation"]),
    "yellow": (["Brainstorm ideas or outline options with AI",
                "Ask AI to explain an error in your code"],
               ["Submit AI-generated text or code as your own without reporting",
                "Let AI write the complete answer"]),
    "green": (["Ask AI to check the grammar of your own text",
               "Ask AI tutor-style questions about the topic"],
              ["Let AI add new content to your answer",
               "Paste personal data into the tool"]),
    "red": (["Study with your own notes and course materials"],
            ["Any AI tool, including chatbots, writing assistants and translators",
             "Using AI to prepare answers during the task"]),
}

_BASIS = {
    "red": "Tasks that measure unaided skill; prohibition overrides allowances",
    "blue": "Using or evaluating AI is the learning goal",
    "yellow": "AI may contribute content; report so the teacher can assess",
    "green": "Generally allowed support for learning and own text",
}


def _meta() -> dict:
    return {"engine": "demo", "model": "rule-based demo", "seconds": 0.0,
            "input_tokens": 0, "output_tokens": 0}


def _has(text: str, cues) -> str | None:
    for cue in cues:
        if cue in text:
            return cue
    return None


def _category(text: str) -> tuple[str, str]:
    low = text.lower()
    for key, cues in (("red", _RED), ("blue", _BLUE), ("green", _GREEN)):
        cue = _has(low, cues)
        if cue:
            return key, f'The text mentions "{cue}", which points to {CATEGORIES[key]["label"].lower()}.'
    return "yellow", ("AI could contribute content to graded work, so use is allowed "
                      "but should be reported.")


def classify_task(text: str):
    started = time.perf_counter()
    category, rationale = _category(text)
    meta = _meta()
    meta["seconds"] = round(time.perf_counter() - started, 3)
    return {"category": category, "rationale": rationale}, meta


def _split_tasks(text: str) -> list[str]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    items = [re.sub(r"^(\d+[.)]|[-*•])\s*", "", ln) for ln in lines
             if re.match(r"^(\d+[.)]|[-*•])\s+", ln)]
    if items:
        return items[:8]
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    return paragraphs[:6] or [text.strip()]


def _title(text: str) -> str:
    words = re.sub(r"[:.].*$", "", text.split("\n")[0]).split()
    title = " ".join(words[:7])
    return title + ("..." if len(words) > 7 else "")


def analyze_assignment(assignment: str, course: str = ""):
    tasks = []
    for part in _split_tasks(assignment):
        category, rationale = _category(part)
        allowed, not_allowed = _EXAMPLES[category]
        tasks.append({
            "title": _title(part),
            "description": part,
            "category": category,
            "rationale": rationale,
            "policy_basis": _BASIS[category],
            "allowed_examples": allowed,
            "not_allowed_examples": not_allowed,
        })
    en = ["AI use in this assignment:"] + [
        f"- {t['title']}: {CATEGORIES[t['category']]['label']} "
        f"({CATEGORIES[t['category']]['name'].lower()}). {CATEGORIES[t['category']]['meaning']}"
        for t in tasks
    ] + ["Never enter personal data into AI tools, and check AI output against reliable sources."]
    fi = ["Tekoälyn käyttö tässä tehtävässä:"] + [
        f"- {t['title']}: {CATEGORIES[t['category']]['fi']}" for t in tasks
    ] + ["Älä syötä henkilötietoja tekoälysovelluksiin, ja tarkista tekoälyn tuottama tieto luotettavista lähteistä."]
    data = {
        "assignment_title": course or _title(assignment),
        "summary": f"{len(tasks)} sub-task(s) found. Colours come from keyword rules in demo mode.",
        "tasks": tasks,
        "student_instructions_en": "\n".join(en),
        "student_instructions_fi": "\n".join(fi),
        "declaration_template": (
            "AI use declaration\n"
            "Tool and version: [tool, version]\n"
            "Sub-tasks where I used AI: [sub-task names]\n"
            "What I used it for: [purpose]\n"
            "How I checked the output: [sources or method]\n"
            "I am responsible for all content of this work."
        ),
        "teacher_notes": [
            "Demo engine: colours come from keyword rules. Set an API key "
            "for a full AI analysis with reasons tied to the learning goals."
        ],
    }
    return data, _meta()


def check_use(task: str, intended_use: str, course_colour: str = ""):
    low_use = intended_use.lower()
    category = course_colour or _category(f"{task}\n{intended_use}")[0]
    verdict = {"blue": "required", "yellow": "allowed_report",
               "green": "allowed", "red": "not_allowed"}[category]
    headline = {
        "required": "Yes. AI is required here, and you must report how you used it.",
        "allowed_report": "Yes, you can, but you must report how you used AI.",
        "allowed": "Yes, you can use AI like this without reporting it.",
        "not_allowed": "No. AI is not allowed for this task.",
    }[verdict]
    explanation = CATEGORIES[category]["meaning"]
    if verdict != "not_allowed" and _has(low_use, _COMPLETE_WORK):
        verdict, headline = "not_allowed", "No. AI may not produce the complete work for you."
        explanation = ("The guidelines do not allow having AI produce complete "
                       "texts or outputs on your behalf, even when AI use is otherwise allowed.")
    if not course_colour and verdict != "not_allowed":
        explanation += " Your teacher's course instructions take precedence, so check them."
    reporting = verdict in ("required", "allowed_report")
    data = {
        "verdict": verdict,
        "category": category,
        "headline": headline,
        "explanation": explanation,
        "conditions": [
            "Check facts from AI against reliable sources.",
            "Do not enter personal data into the AI tool.",
            "Read the tool's terms of use.",
        ] + (["Report your AI use as the course instructs."] if reporting else []),
        "better_ways_to_use_ai": [
            "Ask AI to explain a concept you find difficult.",
            "Ask for feedback on an outline you wrote yourself.",
        ],
        "disclosure_statement": (
            "I used [tool, version] in this assignment to [purpose]. I used it in "
            "[which parts]. I checked the output by [method]. I am responsible for "
            "all content of this work." if reporting else ""
        ),
    }
    return data, _meta()


def persona_review(instructions: str):
    low = instructions.lower()
    mentions_colour = any(c in low for c in ("blue", "yellow", "green", "red"))
    mentions_report = any(w in low for w in ("report", "declar", "disclos", "describe"))
    mentions_translate = "transl" in low
    mentions_draft = "draft" in low or "complete" in low

    reviews = []
    for p in PERSONAS:
        confusions, loopholes = [], []
        if p["id"] == "amira" and not mentions_colour:
            confusions.append("The colours are not named, so I cannot quickly see what is allowed.")
        if p["id"] == "jukka" and not mentions_report:
            confusions.append("It does not say whether or how I must report AI use.")
        if p["id"] == "leo" and not mentions_draft:
            loopholes.append("Nothing stops me from generating a full draft and rewording it.")
        if p["id"] == "mai" and not mentions_translate:
            confusions.append("I do not know if a translation tool counts as AI.")
        score = max(1, 5 - len(confusions) - len(loopholes))
        reviews.append({
            "persona_id": p["id"],
            "understood_as": "Demo engine: a rule-based reading of the instructions.",
            "confusions": confusions,
            "loopholes": loopholes,
            "question_for_teacher": "Could you give one example of allowed and not allowed AI use?",
            "clarity_score": score,
        })
    issues = [c for r in reviews for c in r["confusions"] + r["loopholes"]]
    data = {
        "reviews": reviews,
        "overall_clarity": round(sum(r["clarity_score"] for r in reviews) / len(reviews)),
        "top_issues": issues[:4] or ["No issues found by the demo rules."],
        "suggested_rewrites": [],
    }
    return data, _meta()
