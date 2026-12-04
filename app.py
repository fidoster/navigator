"""AI Use Navigator: Flask entry point.

Pages are server-rendered templates; the features talk to a small JSON API.
Run locally with:  python app.py   (then open http://127.0.0.1:5000)
On Vercel the module-level `app` below is served as a Python function.
"""

import hmac
import os
import threading
import time
from collections import defaultdict, deque
from pathlib import Path

from flask import Flask, g, jsonify, redirect, render_template, request, url_for


def load_dotenv(path: Path = Path(__file__).resolve().parent / ".env") -> None:
    """Read KEY=value lines from .env (git-ignored) without overriding real env vars."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_dotenv()

from navigator.evaluation import build_result, cases_by_id, load_cases, load_results  # noqa: E402
from navigator.llm import LLMError  # noqa: E402
from navigator import i18n  # noqa: E402
from navigator.policy import POLICY_NOTE  # noqa: E402
from navigator.services import InputError, Navigator  # noqa: E402

class RateLimiter:
    """Sliding-window limit per client IP. Best effort: on serverless hosting
    each instance keeps its own counts, so the provider's prepaid balance stays
    the hard spending cap."""

    def __init__(self, limit: int, window_seconds: int):
        self.limit, self.window = limit, window_seconds
        self.hits = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self.lock:
            q = self.hits[key]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.limit:
                return False
            q.append(now)
            return True


def create_app(navigator: Navigator | None = None) -> Flask:
    app = Flask(__name__)
    app.json.sort_keys = False
    nav = navigator or Navigator()
    access_code = os.environ.get("NAVIGATOR_ACCESS_CODE", "")
    limiter = RateLimiter(int(os.environ.get("NAVIGATOR_RATE_LIMIT", "120")), 600)

    # Language ----------------------------------------------------------------
    # Order: X-Lang header (sent by the page scripts), ?lang= in the address,
    # the "lang" cookie set by the EN | FI switch, then the browser's own
    # preference. A ?lang= link also stores the choice, so it can be shared.
    def detect_lang() -> str:
        return (i18n.normalize(request.headers.get("X-Lang"))
                or i18n.normalize(request.args.get("lang"))
                or i18n.normalize(request.cookies.get("lang"))
                or request.accept_languages.best_match(i18n.LANGS)
                or i18n.DEFAULT_LANG)

    @app.before_request
    def set_lang():
        g.lang = detect_lang()

    def tr(text: str, **values) -> str:
        return i18n.translate(text, getattr(g, "lang", i18n.DEFAULT_LANG), **values)

    app.jinja_env.globals["_"] = tr

    @app.after_request
    def remember_lang(response):
        chosen = i18n.normalize(request.args.get("lang"))
        if chosen and chosen != request.cookies.get("lang"):
            response.set_cookie("lang", chosen, max_age=365 * 24 * 3600, samesite="Lax")
        response.vary.update(("Cookie", "Accept-Language"))
        return response

    def set_lang_route(code):
        target = request.args.get("next", "/")
        # Only local paths, so the switch cannot be used to send people elsewhere.
        if not target.startswith("/") or target.startswith("//") or "\\" in target:
            target = "/"
        response = redirect(target)
        if i18n.normalize(code):
            response.set_cookie("lang", i18n.normalize(code), max_age=365 * 24 * 3600, samesite="Lax")
        return response

    app.add_url_rule("/lang/<code>", "set_lang", set_lang_route)

    @app.context_processor
    def globals_for_templates():
        return {
            "lang": g.lang,
            "live": nav.live,
            "engine_label": nav.engine_label,
            "provider": nav.provider,
            "categories": i18n.categories(g.lang),
            "policy_note": POLICY_NOTE,
            "needs_code": bool(access_code) and nav.live,
            "js_strings": i18n.js_strings(g.lang),
        }

    # Pages -----------------------------------------------------------------
    @app.get("/")
    def index():
        return redirect(url_for("teacher", **request.args))

    @app.get("/teacher")
    def teacher():
        return render_template("teacher.html", active="teacher", example=i18n.EXAMPLE_ASSIGNMENT[g.lang])

    @app.get("/student")
    def student():
        return render_template("student.html", active="student")

    @app.get("/personas")
    def personas():
        return render_template("personas.html", active="personas", personas=i18n.personas(g.lang),
                               example=i18n.EXAMPLE_INSTRUCTIONS[g.lang])

    @app.get("/evaluation")
    def evaluation():
        return render_template("evaluation.html", active="evaluation",
                               case_count=len(load_cases()))

    @app.get("/about")
    def about():
        return render_template("about.html", active="about")

    # Guards ----------------------------------------------------------------
    def client_ip() -> str:
        forwarded = request.headers.get("X-Forwarded-For", "")
        return forwarded.split(",")[0].strip() or request.remote_addr or "unknown"

    @app.before_request
    def guard_api():
        if request.method != "POST" or not request.path.startswith("/api/"):
            return None
        if not nav.live:
            return None  # the demo engine costs nothing
        if access_code and not hmac.compare_digest(
                request.headers.get("X-Access-Code", ""), access_code):
            return jsonify(error=tr("This demo needs an access code. Open the link you were given.")), 401
        if not limiter.allow(client_ip()):
            return jsonify(error=tr("Too many requests. Please wait a few minutes and try again.")), 429
        return None

    # API -------------------------------------------------------------------
    def _run(fn, *args):
        try:
            return jsonify(fn(*args))
        except InputError as err:
            return jsonify(error=str(err)), 400
        except LLMError as err:
            return jsonify(error=tr(str(err))), 502

    def _body() -> dict:
        return request.get_json(silent=True) or {}

    @app.post("/api/analyze")
    def api_analyze():
        b = _body()
        return _run(nav.analyze_assignment, b.get("assignment"), b.get("course", ""), g.lang)

    @app.post("/api/check")
    def api_check():
        b = _body()
        return _run(nav.check_use, b.get("task"), b.get("intended_use"), b.get("colour", ""), g.lang)

    @app.post("/api/personas")
    def api_personas():
        return _run(nav.persona_review, _body().get("instructions"), g.lang)

    @app.get("/api/eval/results")
    def api_eval_results():
        published = load_results(nav.result_key)
        baseline = None if nav.result_key == "demo" else load_results("demo")
        return jsonify(engine=nav.result_key, published=published, baseline=baseline,
                       case_ids=list(cases_by_id()))

    @app.post("/api/eval/case")
    def api_eval_case():
        case = cases_by_id().get(_body().get("id"))
        if not case:
            return jsonify(error=tr("Unknown case.")), 400

        def classify():
            data, meta = nav.classify_task(case["text"])
            return {"id": case["id"], "category": data["category"],
                    "rationale": data["rationale"], "seconds": meta["seconds"],
                    "engine": meta["engine"], "model": meta["model"]}
        return _run(classify)

    @app.post("/api/eval/summary")
    def api_eval_summary():
        b = _body()
        runs = 3 if b.get("runs") == 3 else 1
        rows = b.get("rows") if isinstance(b.get("rows"), list) else []
        result = build_result(rows[:100], runs, "live" if nav.live else "demo",
                              nav.engine_label if nav.live else "rule-based demo",
                              float(b.get("wall_seconds") or 0))
        return jsonify(result)

    @app.get("/api/health")
    def health():
        return jsonify(ok=True, engine=nav.engine_label, provider=nav.provider)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", "5000")))
