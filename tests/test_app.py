"""End-to-end tests of the Flask API in demo mode (no API key needed)."""

import pytest

from app import create_app
from navigator.policy import CATEGORY_KEYS
from navigator.services import Navigator


@pytest.fixture()
def client():
    app = create_app(Navigator(live=False))
    app.testing = True
    return app.test_client()


@pytest.mark.parametrize("path", ["/teacher", "/student", "/personas", "/evaluation", "/about"])
def test_pages_render(client, path):
    res = client.get(path)
    assert res.status_code == 200
    assert b"AI Use Navigator" in res.data


def test_analyze_returns_tasks_and_redacts(client):
    res = client.post("/api/analyze", json={
        "course": "Test",
        "assignment": "1. Write an exam essay without AI.\n2. Check the grammar of your own text.\n"
                      "Questions to teacher.name@example.fi",
    })
    assert res.status_code == 200
    data = res.get_json()
    cats = [t["category"] for t in data["result"]["tasks"]]
    assert cats == ["red", "green"]
    assert data["privacy"] == [{"type": "email address", "count": 1}]
    assert data["result"]["student_instructions_fi"]


def test_analyze_requires_text(client):
    res = client.post("/api/analyze", json={"assignment": "   "})
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_analyze_rejects_too_long(client):
    res = client.post("/api/analyze", json={"assignment": "x" * 12001})
    assert res.status_code == 400


def test_check_complete_work_is_not_allowed(client):
    res = client.post("/api/check", json={
        "task": "Report on design decisions", "intended_use": "Let AI write the whole report",
        "colour": "yellow",
    })
    result = res.get_json()["result"]
    assert result["verdict"] == "not_allowed"


def test_check_yellow_needs_disclosure(client):
    res = client.post("/api/check", json={
        "task": "Business plan", "intended_use": "Brainstorm market segments", "colour": "yellow",
    })
    result = res.get_json()["result"]
    assert result["verdict"] == "allowed_report"
    assert result["disclosure_statement"]


def test_check_rejects_unknown_colour(client):
    res = client.post("/api/check", json={"task": "x", "intended_use": "y", "colour": "purple"})
    assert res.status_code == 400


def test_personas_returns_all_four_in_order(client):
    res = client.post("/api/personas", json={"instructions": "You may use AI for brainstorming."})
    reviews = res.get_json()["result"]["reviews"]
    assert [r["id"] for r in reviews] == ["amira", "jukka", "leo", "mai"]


def test_eval_results_lists_cases(client):
    data = client.get("/api/eval/results").get_json()
    assert data["engine"] == "demo"
    assert len(data["case_ids"]) == 16


def test_eval_case_then_summary(client):
    ids = client.get("/api/eval/results").get_json()["case_ids"]
    rows = []
    for case_id in ids:
        r = client.post("/api/eval/case", json={"id": case_id}).get_json()
        assert r["category"] in CATEGORY_KEYS
        rows.append({"id": case_id, "predictions": [r["category"]],
                     "rationale": r["rationale"], "seconds": [r["seconds"]]})
    res = client.post("/api/eval/summary", json={"runs": 1, "rows": rows, "wall_seconds": 1.2})
    result = res.get_json()
    assert result["metrics"]["total"] == 16
    assert set(result["metrics"]["confusion"]) == set(CATEGORY_KEYS)
    assert [c["id"] for c in result["cases"]] == ids


def test_eval_summary_ignores_client_labels(client):
    """Expected labels come from the server, so a client cannot fake accuracy."""
    rows = [{"id": "R1", "expected": "green", "predictions": ["green", "purple"], "seconds": [0.1]}]
    result = client.post("/api/eval/summary", json={"runs": 1, "rows": rows}).get_json()
    assert result["cases"][0]["expected"] == "red"
    assert result["cases"][0]["predictions"] == ["green"]
    assert result["metrics"]["correct"] == 0


def test_eval_case_rejects_unknown_id(client):
    assert client.post("/api/eval/case", json={"id": "nope"}).status_code == 400


class FakeModel:
    model = "fake-model"

    def generate(self, system, prompt, schema, effort="medium", max_tokens=8000):
        return {"category": "red", "rationale": "Supervised exam."}, {
            "engine": "live", "model": self.model, "seconds": 0.1}


@pytest.fixture()
def live_client(monkeypatch):
    monkeypatch.setenv("NAVIGATOR_ACCESS_CODE", "open-sesame")
    monkeypatch.setenv("NAVIGATOR_RATE_LIMIT", "2")
    nav = Navigator(live=False)
    nav.provider, nav._model, nav.live = "deepseek", FakeModel(), True
    app = create_app(nav)
    app.testing = True
    return app.test_client()


def test_live_mode_needs_access_code(live_client):
    res = live_client.post("/api/eval/case", json={"id": "R1"})
    assert res.status_code == 401
    res = live_client.post("/api/eval/case", json={"id": "R1"},
                           headers={"X-Access-Code": "wrong"})
    assert res.status_code == 401


def test_live_mode_with_code_and_rate_limit(live_client):
    headers = {"X-Access-Code": "open-sesame"}
    for _ in range(2):
        res = live_client.post("/api/eval/case", json={"id": "R1"}, headers=headers)
        assert res.status_code == 200
        assert res.get_json()["model"] == "fake-model"
    res = live_client.post("/api/eval/case", json={"id": "R1"}, headers=headers)
    assert res.status_code == 429


def test_pages_stay_open_without_code(live_client):
    assert live_client.get("/teacher").status_code == 200
    assert live_client.get("/api/health").status_code == 200
