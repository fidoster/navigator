(() => {
  const runBtn = $("#run-btn");
  const runs = segmented($("#runs"));
  const body = $("#eval-body");
  const progressWrap = $("#progress-wrap");
  const progressBar = $("#progress-bar");
  const progressText = $("#progress-text");
  const errorBox = $("#eval-error");
  const notice = $("#eval-notice");
  const KEYS = ["blue", "yellow", "green", "red"];
  let caseIds = [];
  let running = false;

  const pct = (x) => (x === null || x === undefined ? "–" : `${Math.round(x * 100)}%`);

  async function loadPublished() {
    const data = await getJSON("/api/eval/results");
    caseIds = data.case_ids;
    if (data.published) {
      render(data.published, data.published.engine === "demo" ? t("Baseline") : t("Published run"));
    } else if (data.baseline) {
      notice.textContent = t("No published run for this model yet. Showing the rule-based baseline. Run the evaluation to measure the model.");
      notice.classList.remove("hidden");
      render(data.baseline, t("Baseline"));
    }
  }

  // The browser sends one case per request (four at a time), so every request
  // stays short. This works the same locally and on serverless hosting.
  async function runEvaluation(nRuns) {
    const jobs = caseIds.flatMap((id) => Array.from({ length: nRuns }, () => id));
    const byId = {};
    let done = 0;
    const started = performance.now();
    const update = () => {
      progressBar.style.width = `${(done / jobs.length) * 100}%`;
      progressText.textContent = t("Classified {done} of {total}…", { done, total: jobs.length });
    };
    update();
    let next = 0;
    async function worker() {
      while (next < jobs.length) {
        const id = jobs[next++];
        const r = await postJSON("/api/eval/case", { id });
        const row = byId[id] || (byId[id] = { id, predictions: [], seconds: [], rationale: r.rationale });
        row.predictions.push(r.category);
        row.seconds.push(r.seconds);
        done += 1;
        update();
      }
    }
    await Promise.all([worker(), worker(), worker(), worker()]);
    return postJSON("/api/eval/summary", {
      runs: nRuns, rows: Object.values(byId), wall_seconds: (performance.now() - started) / 1000,
    });
  }

  runBtn.addEventListener("click", async () => {
    if (running) return;
    running = true;
    showError(errorBox, "");
    notice.classList.add("hidden");
    runBtn.disabled = true;
    progressWrap.classList.remove("hidden");
    try {
      const result = await runEvaluation(Number(runs.value));
      render(result, t("Your run"));
    } catch (err) {
      showError(errorBox, `${err.message} ${t("The run was stopped.")}`);
    } finally {
      running = false;
      runBtn.disabled = false;
      progressWrap.classList.add("hidden");
    }
  });

  function metric(label, value, sub, help) {
    return h("div", { class: "card metric" },
      h("div", { class: "label" }, label, help ? tipEl(help, "start") : null),
      h("div", { class: "value", text: value }), h("div", { class: "sub", text: sub }));
  }

  function render(r, label) {
    const m = r.metrics;
    const engineText = r.engine === "demo" ? t("Rule-based engine") : r.model;
    const finished = new Date(r.finished_at).toLocaleString(window.LANG === "fi" ? "fi-FI" : "en-GB");

    const tiles = h("div", { class: "metrics" },
      metric(t("Accuracy"), pct(m.accuracy), t("{correct} of {total} predictions match", { correct: m.correct, total: m.total }),
        t("Share of all predictions that match the reference colour for the task.")),
      metric(t("Consistency"), m.consistency === null ? "–" : pct(m.consistency),
        m.consistency === null ? t("Run 3 times per case to measure") : t("Cases with the same answer in all {runs} runs", { runs: r.runs }),
        t("A language model can answer differently each time. This is the share of cases that got the same colour in all three runs.")),
      metric(t("Cases"), String(r.cases.length), r.runs > 1 ? t("{runs} runs per case", { runs: r.runs }) : t("1 run per case"),
        t("Realistic tasks from different study fields, four per colour, each with a reference colour written from the guidelines.")),
      metric(t("Avg. time per call"), `${m.avg_seconds} s`, engineText,
        t("Average time for one classification request to the model.")));

    const max = Math.max(1, ...KEYS.flatMap((e) => KEYS.map((p) => m.confusion[e][p])));
    const matrix = h("table", { class: "table matrix" },
      h("thead", {}, h("tr", {}, h("th", { text: t("Reference ↓ / Predicted →") }),
        KEYS.map((k) => h("th", {}, h("span", { class: `dot ${k}`, style: "margin-right:6px" }), window.CATEGORIES[k].label)))),
      h("tbody", {}, KEYS.map((e) => h("tr", {},
        h("td", {}, chip(e)),
        KEYS.map((p) => {
          const n = m.confusion[e][p];
          const alpha = n ? 0.06 + (n / max) * 0.22 : 0;
          const bg = e === p ? `rgba(47,180,99,${alpha})` : `rgba(229,72,77,${alpha})`;
          return h("td", { class: `cell ${e === p ? "diag" : ""}`, style: `background:${n ? bg : "transparent"}`, text: n || "·" });
        })))));

    const recall = h("div", {}, KEYS.map((k) => {
      const v = m.recall[k];
      return h("div", { class: "recall-row" }, chip(k),
        h("div", { class: `bar ${k}` }, h("span", { style: `width:${(v || 0) * 100}%` })),
        h("span", { class: "num", text: pct(v) }));
    }));

    const cases = h("table", { class: "table" },
      h("thead", {}, h("tr", {}, [t("Case"), t("Field"), t("Task"), t("Reference"), t("Predicted"), ""].map((x) => h("th", { text: x })))),
      h("tbody", {}, r.cases.map((c) => {
        const allHit = c.predictions.every((p) => p === c.expected);
        return h("tr", {},
          h("td", { class: "subtle", text: c.id }),
          h("td", { class: "subtle", style: "white-space:nowrap", text: t(c.field) }),
          h("td", {}, h("span", { class: "case-text", title: `${c.text}\n\n${t("Model")}: ${c.rationale}`, text: c.text })),
          h("td", {}, chip(c.expected)),
          h("td", {}, h("span", { style: "display:flex;gap:4px;flex-wrap:wrap" },
            c.predictions.length === 1 ? chip(c.predictions[0]) : c.predictions.map((p) => h("span", { class: `dot ${p}`, title: p })))),
          h("td", { class: allHit ? "hit" : "miss", text: allHit ? t("Match") : t("Miss") }));
      })));

    fill(body,
      h("p", { class: "subtle", style: "margin-bottom:12px", text: `${label} · ${engineText} · ${finished} · ${t("{s} s in total", { s: r.wall_seconds })}` }),
      tiles,
      h("div", { class: "grid-2" },
        h("div", { class: "card" }, h("div", { class: "card-body" },
          h("div", { class: "section-title" }, h("span", {}, t("Confusion matrix"), tipEl(t("Rows are the correct colours, columns are what the model chose. Numbers on the diagonal are correct; the rest are mix-ups."), "start")), h("span", { class: "hint", text: t("Green = correct, red = confused") })), matrix)),
        h("div", { class: "card" }, h("div", { class: "card-body" },
          h("div", { class: "section-title" }, h("span", {}, t("Recall per colour"), tipEl(t("For each colour, the share of its cases that the model found. Low recall for red would mean prohibited uses slip through."), "start")), h("span", { class: "hint", text: t("Share of each colour found") })), recall))),
      h("div", { class: "card", style: "margin-top:16px" }, h("div", { class: "card-body" },
        h("div", { class: "section-title" }, t("All cases"), h("span", { class: "hint", text: t("Hover a task to see the model's reason") })), cases)));
  }

  loadPublished().catch((err) => showError(errorBox, err.message));
})();
