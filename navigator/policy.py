"""A university's AI-use guidelines, encoded as data the rest of the app uses.

The wording paraphrases the public AI guidelines of a Finnish university of
applied sciences (read 2026-12-04). They follow the traffic-light model from
Arene's recommendations for universities of applied sciences. Keeping the
policy in one module means the prompts, the demo classifier and the UI all
agree on the same rules. To adapt the app to another institution, edit this
file.
"""

POLICY_NOTE = ("Paraphrased from the published AI guidelines of a Finnish "
               "university of applied sciences, based on Arene's traffic-light "
               "recommendations. Read on 4 December 2026.")

# The four colours of the traffic-light model.
CATEGORIES = {
    "blue": {
        "label": "Blue",
        "name": "Required",
        "meaning": "AI must be used, and its use must be reported.",
        "use_allowed": True,
        "must_report": True,
        "fi": "Tekoälyn käyttö on tässä tehtävässä pakollista, ja käyttö on raportoitava.",
    },
    "yellow": {
        "label": "Yellow",
        "name": "Allowed, report",
        "meaning": "AI may be used, but its use must be reported.",
        "use_allowed": True,
        "must_report": True,
        "fi": "Tekoälyä saa käyttää tässä tehtävässä, mutta käyttö on raportoitava.",
    },
    "green": {
        "label": "Green",
        "name": "Allowed",
        "meaning": "AI may be used, and its use does not need to be reported.",
        "use_allowed": True,
        "must_report": False,
        "fi": "Tekoälyä saa käyttää tässä tehtävässä, eikä käyttöä tarvitse raportoida.",
    },
    "red": {
        "label": "Red",
        "name": "Prohibited",
        "meaning": "AI must not be used.",
        "use_allowed": False,
        "must_report": False,
        "fi": "Tekoälyn käyttö on tässä tehtävässä kielletty.",
    },
}

CATEGORY_KEYS = list(CATEGORIES)

POLICY_TEXT = """\
UNIVERSITY GUIDELINES FOR THE USE OF AI (paraphrased summary)

1. Traffic-light model (based on Arene's recommendations):
   - BLUE: required. AI must be used, and the use must be reported.
   - YELLOW: allowed. AI may be used, and the use must be reported.
   - GREEN: allowed. AI may be used, and the use does not need to be reported.
   - RED: prohibited. AI must not be used.

2. Precedence: courses may have different instructions. The course or teacher
   instruction governs where it exists; the general guideline is the default.
   An explicit prohibition in course instructions overrides general allowances.
   When in doubt, the student should consult the teacher.

3. Generally allowed unless the course says otherwise:
   - discussing topics with AI and asking for additional information,
     approaching the output critically;
   - using AI as a tutor or sparring partner (posing subject questions);
   - asking AI for feedback on one's own ideas and developing them further;
   - asking AI for ideas that support teamwork in group assignments;
   - polishing the language of, summarising or translating text the student
     wrote themselves (unless specifically prohibited).

4. Generally not allowed:
   - using AI where it is explicitly prohibited, for example the maturity
     test; this is academic misconduct and the assessment is rejected;
   - having AI produce complete texts or other outputs on the student's
     behalf (not permitted as a rule);
   - entering sensitive information, including personal data, into AI tools.

5. Conditions for all use: follow good study practice; describe AI use clearly
   when required; verify AI output from reliable sources because it can be
   fabricated, misleading or biased; read the terms of use of the tool.

6. Thesis: AI can support the work but cannot be the author. Allowed: idea
   generation, starting the information search, visuals and diagrams, editing
   the student's own text, translating the student's own abstract. AI output
   cannot be cited as a scientific or authoritative source; it may only be
   analysed as research material and then needs a precise citation. Students
   describe how and at which stages they used AI (after the abstract or in an
   appendix), list tools under "AI Tools Used" with tool name, version/year
   and the exact prompt, and state that they are responsible for all content.
   AI is prohibited in the maturity test.

7. Personal data: never enter names, email addresses, identity codes, health
   information or other identifying data, nor unpublished material created by
   others without their consent, into AI tools that store data.
"""
