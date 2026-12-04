"""The four features. Each one: redact -> call engine -> return data + meta."""

from . import demo, prompts, schemas
from .i18n import personas, translate
from .llm import make_client, provider
from .personas import persona_brief
from .privacy import redact

MAX_CHARS = 12000


class InputError(ValueError):
    """Invalid user input; the message is shown in the UI."""


def _clean(value, name, lang="en", required=True, limit=MAX_CHARS) -> str:
    text = (value or "").strip()
    local = translate(name, lang)
    if required and not text:
        raise InputError(translate("Please fill in {name}.", lang, name=local))
    if len(text) > limit:
        raise InputError(translate("{Name} is too long (max {limit} characters).", lang,
                                   Name=local[:1].upper() + local[1:], limit=limit))
    return text


class Navigator:
    def __init__(self, live: bool | None = None):
        if live is False:
            self.provider, self._model = "demo", None
        else:
            self.provider = provider()
            self._model = make_client()
        self.live = self._model is not None

    @property
    def engine_label(self) -> str:
        return self._model.model if self.live else "demo engine"

    @property
    def result_key(self) -> str:
        """Name used for saved evaluation results: 'deepseek', 'anthropic' or 'demo'."""
        return self.provider

    # Teacher mode ---------------------------------------------------------
    def analyze_assignment(self, assignment: str, course: str = "", lang: str = "en") -> dict:
        assignment = _clean(assignment, "the assignment text", lang)
        course = _clean(course, "the course name", lang, required=False, limit=200)
        red = redact(f"Course: {course or 'not given'}\n\nAssignment:\n{assignment}")
        if self.live:
            data, meta = self._model.generate(
                prompts.system("teacher", lang), red.text, schemas.ASSIGNMENT_ANALYSIS
            )
        else:
            data, meta = demo.analyze_assignment(assignment, course, lang)
        return {"result": data, "meta": meta, "privacy": red.summary()}

    # Student mode ---------------------------------------------------------
    def check_use(self, task: str, intended_use: str, course_colour: str = "",
                  lang: str = "en") -> dict:
        task = _clean(task, "the task", lang)
        intended_use = _clean(intended_use, "how you want to use AI", lang, limit=3000)
        if course_colour and course_colour not in ("blue", "yellow", "green", "red"):
            raise InputError(translate("Unknown course colour.", lang))
        colour_line = (
            f"The teacher has set this course/task to {course_colour.upper()}."
            if course_colour else "The student does not know the colour the teacher set."
        )
        red = redact(f"{colour_line}\n\nTask:\n{task}\n\nIntended AI use:\n{intended_use}")
        if self.live:
            data, meta = self._model.generate(
                prompts.system("student", lang), red.text, schemas.STUDENT_CHECK, effort="low"
            )
        else:
            data, meta = demo.check_use(task, intended_use, course_colour, lang)
        return {"result": data, "meta": meta, "privacy": red.summary()}

    # Persona review -------------------------------------------------------
    def persona_review(self, instructions: str, lang: str = "en") -> dict:
        instructions = _clean(instructions, "the instructions", lang, limit=6000)
        red = redact(instructions)
        prompt = (
            f"Personas:\n{persona_brief()}\n\n"
            f"Instructions given to students:\n\"\"\"\n{red.text}\n\"\"\""
        )
        if self.live:
            data, meta = self._model.generate(
                prompts.system("persona", lang), prompt, schemas.PERSONA_REVIEW
            )
        else:
            data, meta = demo.persona_review(instructions, lang)
        # Keep persona order stable and drop anything unexpected.
        by_id = {r["persona_id"]: r for r in data.get("reviews", [])}
        data["reviews"] = [
            {**p, **by_id[p["id"]]} for p in personas(lang) if p["id"] in by_id
        ]
        return {"result": data, "meta": meta, "privacy": red.summary()}

    # Evaluation -----------------------------------------------------------
    def classify_task(self, text: str) -> tuple[dict, dict]:
        red = redact(text)
        if self.live:
            return self._model.generate(
                prompts.CLASSIFY_SYSTEM, red.text, schemas.TASK_CLASSIFICATION,
                max_tokens=4000,
            )
        return demo.classify_task(text)
