// Shared UI helpers. Model output is only ever inserted with textContent,
// never as HTML, so nothing the model writes can run as code in the page.

// Interface text: English is the source; window.I18N maps it to the chosen
// language (filled by the server). Placeholders look like {name}.
function t(text, vars) {
  let out = (window.I18N && window.I18N[text]) || text;
  if (vars) out = out.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
  return out;
}

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") el.className = value;
    else if (key === "text") el.textContent = value;
    else if (key === "style") el.setAttribute("style", value);
    else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else el.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

// Access code for shared live demos: a link like /?code=abc stores the code
// in this browser and removes it from the address bar.
(() => {
  const params = new URLSearchParams(window.location.search);
  const code = params.get("code");
  if (code) {
    localStorage.setItem("nav.code", code);
    params.delete("code");
    const rest = params.toString();
    history.replaceState(null, "", window.location.pathname + (rest ? `?${rest}` : ""));
  }
})();

async function postJSON(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Access-Code": localStorage.getItem("nav.code") || "", "X-Lang": window.LANG || "en" },
    body: JSON.stringify(body || {}),
  });
  let data;
  try { data = await res.json(); } catch { throw new Error(t("The server returned an unexpected response.")); }
  if (!res.ok) throw new Error(data.error || t("Something went wrong. Please try again."));
  return data;
}

async function getJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(t("Could not load data from the server."));
  return res.json();
}

function chip(cat, text) {
  const c = window.CATEGORIES[cat];
  return h("span", { class: `chip ${cat}` }, h("span", { class: `dot ${cat}` }),
    text || (c ? c.label : t("Unclear")));
}

function setBusy(btn, busy, label) {
  if (busy) {
    btn.dataset.label = btn.textContent;
    btn.disabled = true;
    btn.replaceChildren(h("span", { class: "spinner" }), label || t("Working…"));
  } else {
    btn.disabled = false;
    btn.textContent = btn.dataset.label || btn.textContent;
  }
}

function showError(el, message) {
  if (!message) { el.classList.add("hidden"); el.textContent = ""; return; }
  el.textContent = message;
  el.classList.remove("hidden");
}

let toastTimer;
function toast(message) {
  const el = $("#toast");
  el.textContent = message;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 1800);
}

function copyButton(getText, label = t("Copy")) {
  return h("button", {
    type: "button", class: "btn btn-ghost",
    onclick: async () => {
      try { await navigator.clipboard.writeText(getText()); toast(t("Copied to clipboard")); }
      catch { toast(t("Copy failed. Select the text manually.")); }
    },
  }, label);
}

const ICON_SHIELD = '<svg viewBox="0 0 24 24"><path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/></svg>';

function privacyNotice(findings) {
  if (!findings || !findings.length) return null;
  const forms = {
    "identity code": ["identity code", "identity codes"], IBAN: ["IBAN", "IBANs"],
    "email address": ["email address", "email addresses"], "phone number": ["phone number", "phone numbers"],
  };
  const parts = findings.map((f) => {
    const [one, many] = forms[f.type] || [f.type, f.type];
    return `${f.count} ${t(f.count > 1 ? many : one)}`;
  });
  const el = h("div", { class: "notice privacy" });
  el.innerHTML = ICON_SHIELD; // static icon only
  el.append(h("span", {}, t("Removed before analysis: {items}.", { items: parts.join(", ") })));
  return el;
}

function metaLine(meta) {
  if (!meta) return "";
  if (meta.engine === "demo") return t("Demo engine · rule-based");
  return `${meta.model} · ${meta.seconds}s`;
}

function skeleton(label) {
  return h("div", { class: "card skeleton" },
    h("div", { class: "loading-label" }, h("span", { class: "pulse" }), label),
    h("div", { class: "sk w60" }), h("div", { class: "sk w80" }), h("div", { class: "sk w40" }),
    h("div", { class: "sk h40", style: "margin-top:20px" }), h("div", { class: "sk w80" }));
}

function bulletList(items, cls = "") {
  if (!items || !items.length) return h("p", { class: "subtle", text: t("None.") });
  return h("ul", { class: `list ${cls}` }, items.map((t) => h("li", { text: t })));
}

function segmented(container, onChange) {
  const buttons = $$("button", container);
  const api = {
    value: (buttons.find((b) => b.getAttribute("aria-pressed") === "true") || buttons[0]).dataset.value,
    set(value) {
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.value === value)));
      api.value = value;
      if (onChange) onChange(value);
    },
  };
  buttons.forEach((b) => b.addEventListener("click", () => api.set(b.dataset.value)));
  return api;
}

function thinkingLabel() {
  return window.LIVE ? t("Analysing with {model}…", { model: window.ENGINE }) : t("Analysing with the demo engine…");
}

// replaceChildren that skips null/false, so optional sections can be inline.
function fill(el, ...children) {
  el.replaceChildren(...children.flat().filter((c) => c !== null && c !== undefined && c !== false && c !== ""));
}

// Ctrl+Enter (Cmd+Enter on Mac) in any text box submits its form.
document.addEventListener("keydown", (event) => {
  if (event.key !== "Enter" || !(event.ctrlKey || event.metaKey)) return;
  const form = event.target.closest && event.target.closest("form");
  if (form && event.target.matches("textarea, input")) {
    event.preventDefault();
    form.requestSubmit();
  }
});

// Help icon built in JS (same markup as the tip() template macro).
function tipEl(text, pos = "") {
  return h("span", { class: `tip ${pos}`, tabindex: "0", role: "button", "aria-label": `${t("Help")}: ${text}` },
    h("span", { "aria-hidden": "true", text: "?" }),
    h("span", { class: "tip-box", role: "tooltip", "aria-hidden": "true", text }));
}

// Small screens: the sidebar becomes a drawer opened from the top bar.
(() => {
  const btn = $("#menu-btn");
  const sidebar = $("#sidebar");
  const backdrop = $("#backdrop");
  const close = $("#drawer-close");
  if (!btn || !sidebar) return;
  const setOpen = (open) => {
    document.body.classList.toggle("nav-open", open);
    btn.setAttribute("aria-expanded", String(open));
    backdrop.hidden = !open;
    if (open) (sidebar.querySelector(".nav a.active") || sidebar.querySelector(".nav a")).focus();
    else if (document.activeElement && sidebar.contains(document.activeElement)) btn.focus();
  };
  btn.addEventListener("click", () => setOpen(true));
  close.addEventListener("click", () => setOpen(false));
  backdrop.addEventListener("click", () => setOpen(false));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && document.body.classList.contains("nav-open")) setOpen(false);
  });
  // Leaving drawer mode (rotating a tablet, resizing a window) closes it.
  window.matchMedia("(min-width: 1024px)").addEventListener("change", (e) => { if (e.matches) setOpen(false); });
})();
