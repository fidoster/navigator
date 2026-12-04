"""Rule-based demo engine.

Runs when no API key is configured, so anyone can open the app and click
through every screen. It returns the same JSON shapes as the live model, but
its judgements come from keyword rules, and the UI labels them as demo output.
It also serves as the baseline the evaluation page compares the model against.
The cue lists hold English and Finnish words, and every text it writes exists
in both languages (see TEXT).
"""

import re
import time

from .i18n import categories, personas

_RED = [
    "maturity test", "exam", "invigilated", "closed-book", "closed book",
    "without ai", "without the use of ai", "no ai", "ai is not allowed",
    "ai is prohibited", "must not use ai", "do not use ai", "unaided",
    "language proficiency", "handwritten", "on paper", "without notes",
    "supervised", "speaking level",
    # Finnish
    "kypsyysnäyte", "kypsyysnäyt", "tentti", "tentissä", "kokeessa", "valvottu",
    "ilman tekoälyä", "ilman muistiinpanoja", "tekoäly on kielletty",
    "tekoälyä ei saa", "älä käytä tekoälyä", "käsin kirjoitettu", "paperille",
    "kielitaidon",
]
_BLUE = [
    "must use ai", "must use an ai", "required to use ai", "use an ai tool to",
    "use chatgpt to", "use copilot to", "use generative ai to", "use a generative ai",
    "critically evaluate the ai", "evaluate the ai", "compare the ai",
    "ai-generated", "prompting", "prompt engineering",
    # Finnish
    "tekoälyä on käytettävä", "käytä tekoälyä", "käytä tekoälytyökalua",
    "arvioi tekoäly", "vertaa tekoäly", "tekoälyn tuottama", "kehottei",
]
_GREEN = [
    "grammar", "proofread", "spell", "language check", "polish the language",
    "translate your own", "translate the abstract", "summarise your own",
    "summarize your own", "feedback on your own", "tutor", "practice questions",
    "self-study", "revise for",
    # Finnish
    "kielioppi", "kieliopin", "oikoluku", "oikolue", "oikeinkirjoitus",
    "kielentarkistu", "käännä oma", "palautetta omasta", "harjoituskysymy", "itseopiskelu",
]
_COMPLETE_WORK = [
    "write the whole", "write my whole", "write the entire", "write my entire",
    "write the complete", "write my essay", "write the essay for me",
    "do the assignment", "do my assignment", "write the report for me",
    "write it for me", "generate the whole", "write the report", "write my report",
    "write the essay",
    # Finnish
    "kirjoittaa raportin", "kirjoittaa esseen", "kirjoittaa koko", "kirjoita koko",
    "kirjoittaa tehtävän", "tekee tehtävän", "tehdä tehtävän", "puolestani",
]

TEXT = {
    "en": {
        "examples": {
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
        },
        "basis": {
            "red": "Tasks that measure unaided skill; prohibition overrides allowances",
            "blue": "Using or evaluating AI is the learning goal",
            "yellow": "AI may contribute content; report so the teacher can assess",
            "green": "Generally allowed support for learning and own text",
        },
        "cue": 'The text mentions "{cue}", which points to {colour}.',
        "default": "AI could contribute content to graded work, so use is allowed but should be reported.",
        "summary": "{n} sub-task(s) found. Colours come from keyword rules in demo mode.",
        "declaration": ("AI use declaration\n"
                        "Tool and version: [tool, version]\n"
                        "Sub-tasks where I used AI: [sub-task names]\n"
                        "What I used it for: [purpose]\n"
                        "How I checked the output: [sources or method]\n"
                        "I am responsible for all content of this work."),
        "teacher_note": ("Demo engine: colours come from keyword rules. Set an API key "
                         "for a full AI analysis with reasons tied to the learning goals."),
        "headline": {
            "required": "Yes. AI is required here, and you must report how you used it.",
            "allowed_report": "Yes, you can, but you must report how you used AI.",
            "allowed": "Yes, you can use AI like this without reporting it.",
            "not_allowed": "No. AI is not allowed for this task.",
        },
        "complete_headline": "No. AI may not produce the complete work for you.",
        "complete_explanation": ("The guidelines do not allow having AI produce complete "
                                 "texts or outputs on your behalf, even when AI use is otherwise allowed."),
        "precedence": " Your teacher's course instructions take precedence, so check them.",
        "conditions": ["Check facts from AI against reliable sources.",
                       "Do not enter personal data into the AI tool.",
                       "Read the tool's terms of use."],
        "report": "Report your AI use as the course instructs.",
        "better": ["Ask AI to explain a concept you find difficult.",
                   "Ask for feedback on an outline you wrote yourself."],
        "disclosure": ("I used [tool, version] in this assignment to [purpose]. I used it in "
                       "[which parts]. I checked the output by [method]. I am responsible for "
                       "all content of this work."),
        "persona": {
            "colour": "The colours are not named, so I cannot quickly see what is allowed.",
            "report": "It does not say whether or how I must report AI use.",
            "draft": "Nothing stops me from generating a full draft and rewording it.",
            "translate": "I do not know if a translation tool counts as AI.",
            "understood": "Demo engine: a rule-based reading of the instructions.",
            "question": "Could you give one example of allowed and not allowed AI use?",
            "none": "No issues found by the demo rules.",
        },
    },
    "fi": {
        "examples": {
            "blue": (["Käytä tehtävässä nimettyä tekoälytyökalua ohjeen mukaan",
                      "Vertaa tekoälyn tuotosta kurssin lähteisiin ja selitä erot"],
                     ["Tekoälyvaiheen ohittaminen",
                      "Tekoälyn tuotoksen palauttaminen ilman omaa arviota"]),
            "yellow": (["Ideoi tai hahmottele vaihtoehtoja tekoälyn kanssa",
                        "Pyydä tekoälyä selittämään koodisi virhe"],
                       ["Tekoälyn tuottaman tekstin tai koodin palauttaminen omana ilman raportointia",
                        "Koko vastauksen kirjoittaminen tekoälyllä"]),
            "green": (["Pyydä tekoälyä tarkistamaan oman tekstisi kielioppi",
                       "Kysy tekoälyltä aiheesta kuin tuutorilta"],
                      ["Uuden sisällön lisääminen vastaukseen tekoälyllä",
                       "Henkilötietojen syöttäminen työkaluun"]),
            "red": (["Opiskele omien muistiinpanojen ja kurssimateriaalien avulla"],
                    ["Mikä tahansa tekoälytyökalu, myös chatbotit, kirjoitusavustajat ja kääntäjät",
                     "Vastausten valmistelu tekoälyllä tehtävän aikana"]),
        },
        "basis": {
            "red": "Tehtävä mittaa omaa osaamista ilman apuvälineitä; kielto ohittaa sallitut käytöt",
            "blue": "Tekoälyn käyttö tai arviointi on oppimistavoite",
            "yellow": "Tekoäly voi tuottaa sisältöä; raportointi auttaa opettajaa arvioimaan",
            "green": "Yleisesti sallittu tuki oppimiselle ja omalle tekstille",
        },
        "cue": 'Tekstissä mainitaan "{cue}", joten väri on {colour}.',
        "default": ("Tekoäly voisi tuottaa sisältöä arvioitavaan työhön, joten käyttö on "
                    "sallittua, mutta se on raportoitava."),
        "summary": "Osatehtäviä löytyi {n}. Demotilassa värit tulevat avainsanasäännöistä.",
        "declaration": ("Tekoälyn käyttöilmoitus\n"
                        "Työkalu ja versio: [työkalu, versio]\n"
                        "Osatehtävät, joissa käytin tekoälyä: [osatehtävät]\n"
                        "Mihin käytin sitä: [tarkoitus]\n"
                        "Miten tarkistin tuotoksen: [lähteet tai menetelmä]\n"
                        "Vastaan itse työn koko sisällöstä."),
        "teacher_note": ("Demomoottori: värit tulevat avainsanasäännöistä. Aseta API-avain, "
                         "niin saat täyden tekoälyanalyysin ja oppimistavoitteisiin sidotut perustelut."),
        "headline": {
            "required": "Kyllä. Tekoäly on tässä pakollinen, ja sinun on raportoitava, miten käytit sitä.",
            "allowed_report": "Kyllä saat, mutta sinun on raportoitava, miten käytit tekoälyä.",
            "allowed": "Kyllä, saat käyttää tekoälyä näin ilman raportointia.",
            "not_allowed": "Ei. Tekoälyä ei saa käyttää tässä tehtävässä.",
        },
        "complete_headline": "Ei. Tekoäly ei saa tehdä koko työtä puolestasi.",
        "complete_explanation": ("Ohjeet eivät salli valmiiden tekstien tai tuotosten teettämistä "
                                 "tekoälyllä, vaikka tekoälyn käyttö olisi muuten sallittua."),
        "precedence": " Opettajasi kurssiohjeet menevät edelle, joten tarkista ne.",
        "conditions": ["Tarkista tekoälyn antamat tiedot luotettavista lähteistä.",
                       "Älä syötä henkilötietoja tekoälytyökaluun.",
                       "Lue työkalun käyttöehdot."],
        "report": "Raportoi tekoälyn käyttö kurssin ohjeen mukaan.",
        "better": ["Pyydä tekoälyä selittämään käsite, joka tuntuu vaikealta.",
                   "Pyydä palautetta itse kirjoittamastasi jäsennyksestä."],
        "disclosure": ("Käytin tässä tehtävässä työkalua [työkalu, versio] [tarkoitus]. Käytin sitä "
                       "[missä osissa]. Tarkistin tuotoksen [menetelmä]. Vastaan itse työn koko sisällöstä."),
        "persona": {
            "colour": "Värejä ei mainita, joten en näe nopeasti, mikä on sallittua.",
            "report": "Ohjeessa ei kerrota, pitääkö tekoälyn käyttö raportoida ja miten.",
            "draft": "Mikään ei estä minua teettämästä koko luonnosta tekoälyllä ja muotoilemasta sitä uudelleen.",
            "translate": "En tiedä, lasketaanko käännöstyökalu tekoälyksi.",
            "understood": "Demomoottori: ohjeiden sääntöpohjainen tulkinta.",
            "question": "Voisitko antaa yhden esimerkin sallitusta ja kielletystä tekoälyn käytöstä?",
            "none": "Demosäännöt eivät löytäneet ongelmia.",
        },
    },
}


def _text(lang: str) -> dict:
    return TEXT.get(lang, TEXT["en"])


def _meta() -> dict:
    return {"engine": "demo", "model": "rule-based demo", "seconds": 0.0,
            "input_tokens": 0, "output_tokens": 0}


def _has(text: str, cues) -> str | None:
    for cue in cues:
        if cue in text:
            return cue
    return None


def _category(text: str, lang: str = "en") -> tuple[str, str]:
    low = text.lower()
    tx = _text(lang)
    for key, cues in (("red", _RED), ("blue", _BLUE), ("green", _GREEN)):
        cue = _has(low, cues)
        if cue:
            colour = categories(lang)[key]["label"].lower()
            return key, tx["cue"].format(cue=cue, colour=colour)
    return "yellow", tx["default"]


def classify_task(text: str, lang: str = "en"):
    started = time.perf_counter()
    category, rationale = _category(text, lang)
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


def analyze_assignment(assignment: str, course: str = "", lang: str = "en"):
    tx = _text(lang)
    cats_en, cats = categories("en"), categories(lang)
    tasks = []
    for part in _split_tasks(assignment):
        category, rationale = _category(part, lang)
        allowed, not_allowed = tx["examples"][category]
        tasks.append({
            "title": _title(part),
            "description": part,
            "category": category,
            "rationale": rationale,
            "policy_basis": tx["basis"][category],
            "allowed_examples": allowed,
            "not_allowed_examples": not_allowed,
        })
    en = ["AI use in this assignment:"] + [
        f"- {t['title']}: {cats_en[t['category']]['label']} "
        f"({cats_en[t['category']]['name'].lower()}). {cats_en[t['category']]['meaning']}"
        for t in tasks
    ] + ["Never enter personal data into AI tools, and check AI output against reliable sources."]
    fi = ["Tekoälyn käyttö tässä tehtävässä:"] + [
        f"- {t['title']}: {cats[t['category']]['fi']}" for t in tasks
    ] + ["Älä syötä henkilötietoja tekoälysovelluksiin, ja tarkista tekoälyn tuottama tieto luotettavista lähteistä."]
    data = {
        "assignment_title": course or _title(assignment),
        "summary": tx["summary"].format(n=len(tasks)),
        "tasks": tasks,
        "student_instructions_en": "\n".join(en),
        "student_instructions_fi": "\n".join(fi),
        "declaration_template": tx["declaration"],
        "teacher_notes": [tx["teacher_note"]],
    }
    return data, _meta()


def check_use(task: str, intended_use: str, course_colour: str = "", lang: str = "en"):
    tx = _text(lang)
    low_use = intended_use.lower()
    category = course_colour or _category(f"{task}\n{intended_use}")[0]
    verdict = {"blue": "required", "yellow": "allowed_report",
               "green": "allowed", "red": "not_allowed"}[category]
    headline = tx["headline"][verdict]
    explanation = categories(lang)[category]["meaning"]
    if verdict != "not_allowed" and _has(low_use, _COMPLETE_WORK):
        verdict, headline = "not_allowed", tx["complete_headline"]
        explanation = tx["complete_explanation"]
    if not course_colour and verdict != "not_allowed":
        explanation += tx["precedence"]
    reporting = verdict in ("required", "allowed_report")
    data = {
        "verdict": verdict,
        "category": category,
        "headline": headline,
        "explanation": explanation,
        "conditions": list(tx["conditions"]) + ([tx["report"]] if reporting else []),
        "better_ways_to_use_ai": list(tx["better"]),
        "disclosure_statement": tx["disclosure"] if reporting else "",
    }
    return data, _meta()


def persona_review(instructions: str, lang: str = "en"):
    px = _text(lang)["persona"]
    low = instructions.lower()
    mentions_colour = any(c in low for c in ("blue", "yellow", "green", "red",
                                             "sinin", "keltai", "vihre", "punai"))
    mentions_report = any(w in low for w in ("report", "declar", "disclos", "describe",
                                             "raportoi", "ilmoit", "kuvaile", "kerro"))
    mentions_translate = "transl" in low or "kään" in low
    mentions_draft = any(w in low for w in ("draft", "complete", "luonnos", "valmi", "kokonaan"))

    reviews = []
    for p in personas(lang):
        confusions, loopholes = [], []
        if p["id"] == "amira" and not mentions_colour:
            confusions.append(px["colour"])
        if p["id"] == "jukka" and not mentions_report:
            confusions.append(px["report"])
        if p["id"] == "leo" and not mentions_draft:
            loopholes.append(px["draft"])
        if p["id"] == "mai" and not mentions_translate:
            confusions.append(px["translate"])
        score = max(1, 5 - len(confusions) - len(loopholes))
        reviews.append({
            "persona_id": p["id"],
            "understood_as": px["understood"],
            "confusions": confusions,
            "loopholes": loopholes,
            "question_for_teacher": px["question"],
            "clarity_score": score,
        })
    issues = [c for r in reviews for c in r["confusions"] + r["loopholes"]]
    data = {
        "reviews": reviews,
        "overall_clarity": round(sum(r["clarity_score"] for r in reviews) / len(reviews)),
        "top_issues": issues[:4] or [px["none"]],
        "suggested_rewrites": [],
    }
    return data, _meta()
