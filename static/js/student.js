(() => {
  const form = $("#check-form");
  const task = $("#task");
  const use = $("#use");
  const btn = $("#check-btn");
  const results = $("#results");
  const errorBox = $("#form-error");
  const colour = segmented($("#colour"));

  const VERDICTS = {
    required: t("AI required"),
    allowed_report: t("Allowed · report your use"),
    allowed: t("Allowed"),
    not_allowed: t("Not allowed"),
    ask_teacher: t("Ask your teacher"),
  };

  $$(".examples-q button").forEach((b) => b.addEventListener("click", () => {
    task.value = b.dataset.task;
    use.value = b.dataset.use;
    colour.set(b.dataset.colour || "");
    form.requestSubmit();
  }));

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    showError(errorBox, "");
    if (!task.value.trim() || !use.value.trim()) {
      showError(errorBox, t("Describe both the task and how you want to use AI."));
      return;
    }
    setBusy(btn, true, t("Checking…"));
    results.replaceChildren(skeleton(thinkingLabel()));
    try {
      const data = await postJSON("/api/check", { task: task.value, intended_use: use.value, colour: colour.value });
      render(data);
    } catch (err) {
      results.replaceChildren(h("div", { class: "notice error", role: "alert" }, err.message));
    } finally {
      setBusy(btn, false);
    }
  });

  function render({ result, meta, privacy }) {
    const cat = result.category;
    // The verdict decides the tone: a refused use is red even inside a yellow course.
    const tone = result.verdict === "not_allowed" ? "red"
      : result.verdict === "ask_teacher" ? "unclear" : cat;
    const card = h("div", { class: `card verdict ${tone}` }, h("div", { class: "card-body" },
      h("div", { class: "result-head" },
        h("span", { style: "display:flex;gap:8px;flex-wrap:wrap" },
          chip(tone, VERDICTS[result.verdict] || result.verdict),
          cat !== "unclear" ? h("span", { class: "chip neutral", text: `${window.CATEGORIES[cat].label}: ${window.CATEGORIES[cat].name.toLowerCase()}` }) : null),
        h("span", { class: "meta", text: metaLine(meta) })),
      h("p", { class: "verdict-headline", text: result.headline }),
      h("p", { class: "muted", style: "margin-top:8px", text: result.explanation }),
      privacyNotice(privacy) ? h("div", { style: "margin-top:14px" }, privacyNotice(privacy)) : null,
      h("div", { class: "divider" }),
      h("div", { class: "cols-2" },
        h("div", {}, h("div", { class: "section-title", text: t("What you still need to do") }), bulletList(result.conditions, "check")),
        h("div", {}, h("div", { class: "section-title", text: t("Good ways to use AI here") }), bulletList(result.better_ways_to_use_ai, "ok")))));

    const parts = [card];
    if (result.disclosure_statement) {
      parts.push(h("div", { class: "card" }, h("div", { class: "card-body" },
        h("div", { class: "section-title" }, t("Disclosure statement"),
          h("span", { style: "display:flex;align-items:center;gap:8px" },
            h("span", { class: "hint", text: t("Fill in the [blanks]") }),
            copyButton(() => result.disclosure_statement))),
        h("div", { class: "textblock", text: result.disclosure_statement }))));
    }
    parts.push(h("p", { class: "subtle", style: "margin-top:12px",
      text: t("Your teacher's course instructions always take precedence over this answer.") }));
    results.replaceChildren(...parts);
  }
})();
