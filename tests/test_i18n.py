"""Finnish interface: every visible string has a translation, and the language
choice reaches the pages, the API answers and the error messages."""

import re
from pathlib import Path

import pytest

from app import create_app
from navigator import i18n
from navigator.services import Navigator

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_KEY = re.compile(r"""\b_\(\s*(["'])(.*?)(?<!\\)\1""", re.S)
SCRIPT_KEY = re.compile(r"""\bt\(\s*(["'])(.*?)(?<!\\)\1""", re.S)


def _keys(pattern, files):
    found = set()
    for f in files:
        for m in pattern.finditer(f.read_text(encoding="utf-8")):
            found.add(m.group(2).replace("\\'", "'"))
    return found


def test_every_template_string_has_finnish():
    keys = _keys(TEMPLATE_KEY, (ROOT / "templates").glob("*.html"))
    missing = sorted(k for k in keys if k not in i18n.FI and k not in i18n.FI_JS)
    assert len(keys) > 150
    assert not missing, missing


def test_every_script_string_is_sent_to_the_browser():
    files = list((ROOT / "static" / "js").glob("*.js")) + [ROOT / "templates" / "base.html"]
    keys = _keys(SCRIPT_KEY, files)
    missing = sorted(k for k in keys if k not in i18n.FI_JS)
    assert len(keys) > 60
    assert not missing, missing


def test_placeholders_match():
    for table in (i18n.FI, i18n.FI_JS):
        for en, fi in table.items():
            assert set(re.findall(r"{(\w+)}", en)) <= set(re.findall(r"{(\w+)}", fi)) | {"colour"}, en


@pytest.fixture()
def client():
    app = create_app(Navigator(live=False))
    app.config.update(TESTING=True)
    return app.test_client()


@pytest.mark.parametrize("path", ["/teacher", "/student", "/personas", "/evaluation", "/about"])
def test_pages_in_finnish(client, path):
    client.set_cookie("lang", "fi")
    html = client.get(path).get_data(as_text=True)
    assert '<html lang="fi">' in html
    assert "Tehtävän tarkistus" in html and "Opiskelijoille" in html
    # The dictionary for the scripts is keyed by English text; ignore it here.
    visible = re.sub(r"<script>window\.CATEGORIES.*?</script>", "", html, flags=re.S)
    assert "Assignment check" not in visible


def test_default_is_english_and_browser_preference_counts(client):
    assert '<html lang="en">' in client.get("/teacher").get_data(as_text=True)
    html = client.get("/teacher", headers={"Accept-Language": "fi-FI,fi;q=0.9,en;q=0.5"}).get_data(as_text=True)
    assert '<html lang="fi">' in html


def test_switch_sets_cookie_and_returns_to_page(client):
    res = client.get("/lang/fi?next=/student")
    assert res.status_code == 302 and res.headers["Location"].endswith("/student")
    assert "lang=fi" in res.headers["Set-Cookie"]
    assert '<html lang="fi">' in client.get("/student").get_data(as_text=True)


@pytest.mark.parametrize("target", ["https://evil.example", "//evil.example", "/\\evil.example"])
def test_switch_only_redirects_locally(client, target):
    res = client.get("/lang/fi", query_string={"next": target})
    assert res.headers["Location"] in ("/", "http://localhost/")


def test_lang_link_is_remembered(client):
    res = client.get("/about?lang=fi")
    assert "lang=fi" in res.headers["Set-Cookie"]


def test_api_answers_in_finnish(client):
    fi = {"X-Lang": "fi"}
    data = client.post("/api/analyze", headers=fi,
                       json={"assignment": i18n.EXAMPLE_ASSIGNMENT["fi"]}).get_json()["result"]
    assert [t["category"] for t in data["tasks"]] == ["yellow", "yellow", "yellow", "red"]
    assert data["declaration_template"].startswith("Tekoälyn käyttöilmoitus")

    check = client.post("/api/check", headers=fi, json={
        "task": "Tenttisalissa kirjoitettava kypsyysnäyte.",
        "intended_use": "Käytän kääntäjää lauseideni tarkistamiseen."}).get_json()["result"]
    assert check["verdict"] == "not_allowed" and check["headline"].startswith("Ei.")

    review = client.post("/api/personas", headers=fi,
                         json={"instructions": i18n.EXAMPLE_INSTRUCTIONS["fi"]}).get_json()["result"]
    assert review["reviews"][0]["lens"] == "Kiire ja lukeminen vieraalla kielellä"


def test_errors_in_finnish(client):
    res = client.post("/api/analyze", headers={"X-Lang": "fi"}, json={"assignment": " "})
    assert res.status_code == 400
    assert res.get_json()["error"] == "Täytä kenttä: tehtävänanto."
    res = client.post("/api/check", headers={"X-Lang": "fi"},
                      json={"task": "x", "intended_use": "y" * 3001})
    assert res.get_json()["error"].startswith("Tekoälyn käyttötapa on liian pitkä")


def test_finnish_prompt_keeps_enums_in_english():
    from navigator import prompts
    assert prompts.system("student", "en") == prompts.STUDENT_SYSTEM
    fi = prompts.system("student", "fi")
    assert "Finnish" in fi and "verdict and category values exactly" in fi
