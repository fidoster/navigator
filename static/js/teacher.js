(() => {
  const form = $("#analyze-form");
  const textarea = $("#assignment");
  const course = $("#course");
  const btn = $("#analyze-btn");
  const results = $("#results");
  const errorBox = $("#form-error");
  const count = $("#char-count");

  const updateCount = () => { count.textContent = `${textarea.value.length} / 12000`; };
  textarea.addEventListener("input", updateCount);

  const loadExample = () => {
    textarea.value = $("#example-text").content.textContent.trim();
    course.value = "Service Design Project";
    updateCount();
  };
  $("#load-example").addEventListener("click", () => { loadExample(); textarea.focus(); });
  $("#run-example").addEventListener("click", () => { loadExample(); form.requestSubmit(); });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    showError(errorBox, "");
    if (!textarea.value.trim()) { showError(errorBox, "Paste the assignment text first."); textarea.focus(); return; }
    setBusy(btn, true, "Analysing…");
    results.replaceChildren(skeleton(thinkingLabel()));
    try {
      const data = await postJSON("/api/analyze", { assignment: textarea.value, course: course.value });
      render(data);
    } catch (err) {
      results.replaceChildren(h("div", { class: "notice error", role: "alert" }, err.message));
    } finally {
      setBusy(btn, false);
    }
  });

  function render({ result, meta, privacy }) {
    const tasks = result.tasks || [];
    const counts = { blue: 0, yellow: 0, green: 0, red: 0 };
    tasks.forEach((t) => { counts[t.category] = (counts[t.category] || 0) + 1; });

    const mix = h("div", { class: "mixbar", role: "img", "aria-label": "Share of sub-tasks per colour" },
      Object.entries(counts).filter(([, n]) => n).map(([cat, n]) =>
        h("span", { class: cat, style: `width:${(n / tasks.length) * 100}%` })));
    const mixLegend = h("div", { class: "mix-legend" },
      Object.entries(counts).filter(([, n]) => n).map(([cat, n]) =>
        h("span", {}, h("span", { class: `dot ${cat}` }), `${n} ${window.CATEGORIES[cat].label.toLowerCase()}`)));

    const head = h("div", { class: "card" }, h("div", { class: "card-body" },
      h("div", { class: "result-head" },
        h("div", {}, h("h2", { text: result.assignment_title }), h("p", { text: result.summary })),
        h("span", { class: "meta", text: metaLine(meta) })),
      mix, mixLegend,
      privacyNotice(privacy) ? h("div", { style: "margin-top:14px" }, privacyNotice(privacy)) : null));

    const taskList = h("div", { class: "card" }, h("div", { class: "card-body", style: "padding-bottom:4px" },
      h("div", { class: "section-title" }, "Sub-tasks", h("span", { class: "hint", text: "Proposed colours. You make the final call." })),
      h("div", {}, tasks.map((t, i) => h("div", { class: "task" },
        h("span", { class: `stripe ${t.category}` }),
        h("div", {},
          h("div", { class: "task-top" },
            h("div", { class: "task-title" }, h("span", { class: "task-num", text: String(i + 1).padStart(2, "0") }), t.title),
            chip(t.category, `${window.CATEGORIES[t.category].label} · ${window.CATEGORIES[t.category].name}`)),
          t.description && t.description !== t.title ? h("p", { class: "task-desc", text: t.description }) : null,
          h("p", { class: "task-why", text: t.rationale }),
          h("p", { class: "basis", text: `Guideline basis: ${t.policy_basis}` }),
          h("div", { class: "examples" },
            h("div", {}, h("h4", { text: "Allowed" }), bulletList(t.allowed_examples, "ok")),
            h("div", {}, h("h4", { text: "Not allowed" }), bulletList(t.not_allowed_examples, "no")))))))));

    let lang = "en";
    const instructionsText = h("div", { class: "textblock", text: result.student_instructions_en });
    const langToggle = h("div", { class: "segmented", role: "group", "aria-label": "Language" },
      h("button", { type: "button", "data-value": "en", "aria-pressed": "true" }, "English"),
      h("button", { type: "button", "data-value": "fi", "aria-pressed": "false" }, "Suomi"));
    segmented(langToggle, (value) => {
      lang = value;
      instructionsText.textContent = value === "fi" ? result.student_instructions_fi : result.student_instructions_en;
    });
    const currentInstructions = () => (lang === "fi" ? result.student_instructions_fi : result.student_instructions_en);

    const instructions = h("div", { class: "card" }, h("div", { class: "card-body" },
      h("div", { class: "section-title" }, "Student instructions",
        h("span", { style: "display:flex;gap:8px;align-items:center" }, langToggle, copyButton(currentInstructions))),
      instructionsText,
      h("div", { class: "actions" },
        h("button", {
          type: "button", class: "btn btn-secondary",
          onclick: () => {
            sessionStorage.setItem("nav.instructions", result.student_instructions_en);
            window.location.href = "/personas";
          },
        }, "Review these instructions with personas"))));

    const declaration = h("div", { class: "card" }, h("div", { class: "card-body" },
      h("div", { class: "section-title" }, "AI-use declaration template", copyButton(() => result.declaration_template)),
      h("div", { class: "textblock", text: result.declaration_template })));

    const notes = (result.teacher_notes || []).length ? h("div", { class: "card" }, h("div", { class: "card-body" },
      h("div", { class: "section-title" }, "Points to decide"),
      bulletList(result.teacher_notes))) : null;

    fill(results, head, taskList, instructions, declaration, notes);
    results.scrollIntoView({ behavior: "smooth", block: "start" });
  }
})();
