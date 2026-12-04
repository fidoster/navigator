"""Synthetic student personas used to stress-test AI-use instructions.

They are deliberately different in language level, time, experience and
motivation, because those are the differences that make the same sentence
read differently. The approach follows persona-based evaluation research:
personas are a lens for finding problems, not a stand-in for real students.
"""

PERSONAS = [
    {
        "id": "amira",
        "name": "Amira",
        "initials": "AM",
        "profile": "International degree student. Works 25 hours a week, reads "
                   "instructions on her phone between shifts. English is her third language.",
        "lens": "Time pressure and second-language reading",
    },
    {
        "id": "jukka",
        "name": "Jukka",
        "initials": "JK",
        "profile": "Career changer, 41, back in school after 15 years. Has barely "
                   "used AI tools and is anxious about breaking a rule by accident.",
        "lens": "Low AI experience, fear of misconduct",
    },
    {
        "id": "leo",
        "name": "Leo",
        "initials": "LE",
        "profile": "High achiever who optimises every assignment. Uses several AI "
                   "tools daily and looks for the edge of what the wording allows.",
        "lens": "Finds loopholes",
    },
    {
        "id": "mai",
        "name": "Mai",
        "initials": "MA",
        "profile": "Exchange student for one semester. Relies on translation tools "
                   "and is unsure whether translating counts as using AI.",
        "lens": "Translation and tool boundaries",
    },
]

PERSONA_IDS = [p["id"] for p in PERSONAS]


def persona_brief() -> str:
    return "\n".join(
        f"- id: {p['id']} | {p['name']}: {p['profile']}" for p in PERSONAS
    )
