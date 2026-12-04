(() => {
  const form = $("#persona-form");
  const textarea = $("#instructions");
  const btn = $("#persona-btn");
  const errorBox = $("#form-error");
  const synthesis = $("#synthesis");

  const fromTeacher = sessionStorage.getItem("nav.instructions");
  if (fromTeacher) {
    textarea.value = fromTeacher;
    sessionStorage.removeItem("nav.instructions");
    $("#source-note").textContent = t("Loaded from Assignment check. Edit freely before running the review.");
  }

  $("#load-example").addEventListener("click", () => {
    textarea.value = $("#example-text").content.textContent.trim();
    textarea.focus();
  });

  function scoreBar(score) {
    return [h("span", { class: "score-label", text: t("Clarity {score}/5", { score }) }),
      ...[1, 2, 3, 4, 5].map((i) => h("i", { class: i <= score ? "on" : "" }))];
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    showError(errorBox, "");
    if (!textarea.value.trim()) { showError(errorBox, t("Paste the instructions first.")); return; }
    setBusy(btn, true, t("Personas are reading…"));
    $$(".persona").forEach((card) => {
      $(".score", card).classList.add("hidden");
      $(".persona-out", card).replaceChildren(
        h("div", { style: "margin-top:16px" }, h("div", { class: "sk w80" }), h("div", { class: "sk w60" }), h("div", { class: "sk w40" })));
    });
    synthesis.classList.add("hidden");
    try {
      render(await postJSON("/api/personas", { instructions: textarea.value }));
    } catch (err) {
      $$(".persona-out").forEach((el) => el.replaceChildren());
      showError(errorBox, err.message);
    } finally {
      setBusy(btn, false);
    }
  });

  function render({ result, meta, privacy }) {
    const byId = Object.fromEntries(result.reviews.map((r) => [r.id, r]));
    $$(".persona").forEach((card) => {
      const r = byId[card.dataset.id];
      const out = $(".persona-out", card);
      if (!r) { out.replaceChildren(h("p", { class: "subtle", style: "margin-top:12px", text: t("No review returned.") })); return; }
      const score = $(".score", card);
      score.replaceChildren(...scoreBar(r.clarity_score));
      score.classList.remove("hidden");
      fill(out,
        h("p", { class: "quote", text: r.understood_as }),
        r.confusions.length ? h("div", {}, h("h4", { text: t("Confusing") }), bulletList(r.confusions)) : null,
        r.loopholes.length ? h("div", {}, h("h4", { text: t("Possible loopholes") }), bulletList(r.loopholes, "no")) : null,
        !r.confusions.length && !r.loopholes.length ? h("p", { class: "subtle", style: "margin-top:12px", text: t("No problems found for this persona.") }) : null,
        r.question_for_teacher ? h("div", { class: "ask" }, h("b", { text: t("Would ask the teacher") }), r.question_for_teacher) : null);
    });

    const body = $(".card-body", synthesis);
    fill(body,
      h("div", { class: "result-head" },
        h("div", {}, h("h2", { text: t("Overall clarity: {score} / 5", { score: result.overall_clarity }) }),
          h("p", { text: t("What to fix before students see the instructions.") })),
        h("span", { class: "meta", text: metaLine(meta) })),
      privacyNotice(privacy) ? h("div", { style: "margin-top:14px" }, privacyNotice(privacy)) : null,
      h("div", { class: "divider" }),
      h("div", { class: "section-title", text: t("Top issues") }),
      bulletList(result.top_issues),
      result.suggested_rewrites.length ? h("div", { style: "margin-top:20px" },
        h("div", { class: "section-title", text: t("Suggested rewrites") }),
        result.suggested_rewrites.map((rw) => h("div", { class: "rewrite" },
          h("div", { class: "textblock before" }, h("small", { text: t("Now") }), rw.original),
          h("div", { class: "textblock after" }, h("small", { text: t("Suggested") }), rw.improved)))) : null);
    synthesis.classList.remove("hidden");
  }
})();
