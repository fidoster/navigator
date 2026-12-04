"""The four features. Each one: redact -> call engine -> return data + meta."""

from . import demo, prompts, schemas
from .llm import make_client, provider
from .personas import PERSONAS, persona_brief
from .privacy import redact

MAX_CHARS = 12000


class InputError(ValueError):
    """Invalid user input; the message is shown in the UI."""


def _clean(value, name, required=True, limit=MAX_CHARS) -> str:
    text = (value or "").strip()
    if required and not text:
        raise InputError(f"Please fill in {name}.")
    if len(text) > limit:
        raise InputError(f"{name.capitalize()} is too long (max {limit} characters).")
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
    def analyze_assignment(self, assignment: str, course: str = "") -> dict:
        assignment = _clean(assignment, "the assignment text")
        course = _clean(course, "the course name", required=False, limit=200)
        red = redact(f"Course: {course or 'not given'}\n\nAssignment:\n{assignment}")
        if self.live:
            data, meta = self._model.generate(
                prompts.TEACHER_SYSTEM, red.text, schemas.ASSIGNMENT_ANALYSIS
            )
        else:
            data, meta = demo.analyze_assignment(assignment, course)
        return {"result": data, "meta": meta, "privacy": red.summary()}

    # Student mode ---------------------------------------------------------
    def check_use(self, task: str, intended_use: str, course_colour: str = "") -> dict:
        task = _clean(task, "the task")
        intended_use = _clean(intended_use, "how you want to use AI", limit=3000)
        if course_colour and course_colour not in ("blue", "yellow", "green", "red"):
            raise InputError("Unknown course colour.")
        colour_line = (
            f"The teacher has set this course/task to {course_colour.upper()}."
            if course_colour else "The student does not know the colour the teacher set."
        )
        red = redact(f"{colour_line}\n\nTask:\n{task}\n\nIntended AI use:\n{intended_use}")
        if self.live:
            data, meta = self._model.generate(
                prompts.STUDENT_SYSTEM, red.text, schemas.STUDENT_CHECK, effort="low"
            )
        else:
            data, meta = demo.check_use(task, intended_use, course_colour)
        return {"result": data, "meta": meta, "privacy": red.summary()}

    # Persona review -------------------------------------------------------
    def persona_review(self, instructions: str) -> dict:
        instructions = _clean(instructions, "the instructions", limit=6000)
        red = redact(instructions)
        prompt = (
            f"Personas:\n{persona_brief()}\n\n"
            f"Instructions given to students:\n\"\"\"\n{red.text}\n\"\"\""
        )
        if self.live:
            data, meta = self._model.generate(
                prompts.PERSONA_SYSTEM, prompt, schemas.PERSONA_REVIEW
            )
        else:
            data, meta = demo.persona_review(instructions)
        # Keep persona order stable and drop anything unexpected.
        by_id = {r["persona_id"]: r for r in data.get("reviews", [])}
        data["reviews"] = [
            {**p, **by_id[p["id"]]} for p in PERSONAS if p["id"] in by_id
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
