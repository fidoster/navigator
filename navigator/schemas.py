"""JSON schemas for structured model output.

Every model call uses `output_config.format` with one of these schemas, so the
API guarantees valid JSON in exactly this shape and the UI never has to parse
free text. Colours are enums, so a label outside the policy is impossible.
"""

from .policy import CATEGORY_KEYS

_STR = {"type": "string"}
_STR_LIST = {"type": "array", "items": {"type": "string"}}


def _obj(properties: dict) -> dict:
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


CATEGORY = {"type": "string", "enum": CATEGORY_KEYS}

ASSIGNMENT_ANALYSIS = _obj(
    {
        "assignment_title": _STR,
        "summary": _STR,
        "tasks": {
            "type": "array",
            "items": _obj(
                {
                    "title": _STR,
                    "description": _STR,
                    "category": CATEGORY,
                    "rationale": _STR,
                    "policy_basis": _STR,
                    "allowed_examples": _STR_LIST,
                    "not_allowed_examples": _STR_LIST,
                }
            ),
        },
        "student_instructions_en": _STR,
        "student_instructions_fi": _STR,
        "declaration_template": _STR,
        "teacher_notes": _STR_LIST,
    }
)

STUDENT_CHECK = _obj(
    {
        "verdict": {
            "type": "string",
            "enum": ["required", "allowed_report", "allowed", "not_allowed", "ask_teacher"],
        },
        "category": {"type": "string", "enum": CATEGORY_KEYS + ["unclear"]},
        "headline": _STR,
        "explanation": _STR,
        "conditions": _STR_LIST,
        "better_ways_to_use_ai": _STR_LIST,
        "disclosure_statement": _STR,
    }
)

TASK_CLASSIFICATION = _obj(
    {
        "category": CATEGORY,
        "rationale": _STR,
    }
)

_SCORE = {"type": "integer", "enum": [1, 2, 3, 4, 5]}

PERSONA_REVIEW = _obj(
    {
        "reviews": {
            "type": "array",
            "items": _obj(
                {
                    "persona_id": _STR,
                    "understood_as": _STR,
                    "confusions": _STR_LIST,
                    "loopholes": _STR_LIST,
                    "question_for_teacher": _STR,
                    "clarity_score": _SCORE,
                }
            ),
        },
        "overall_clarity": _SCORE,
        "top_issues": _STR_LIST,
        "suggested_rewrites": {
            "type": "array",
            "items": _obj({"original": _STR, "improved": _STR}),
        },
    }
)
