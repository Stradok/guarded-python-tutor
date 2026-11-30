"use strict";
/* Guarded Python Tutor: single-page UI. No build step, no inline scripts/styles
   (the server's CSP forbids them) and no innerHTML: all text goes through
   textContent, so tutor replies or student code can never inject markup. */

const app = document.getElementById("app");
const state = { me: null, config: null };

// ---------------------------------------------------------------- helpers
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "value") el.value = v;
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

async function api(path, opts = {}) {
  const res = await fetch(path, {
    method: opts.method || (opts.body ? "POST" : "GET"),
    headers: opts.body ? { "Content-Type": "application/json" } : {},
    body: opts.body ? JSON.stringify(opts.body) : undefined,
    credentials: "same-origin",
  });
  let data = null;
  try { data = await res.json(); } catch (_) { /* non-JSON body */ }
  if (!res.ok) {
    let msg = res.statusText;
    if (data && typeof data.detail === "string") msg = data.detail;
    else if (data && Array.isArray(data.detail) && data.detail[0]) msg = data.detail[0].msg || msg;
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }
  return data;
}

function show(...nodes) { app.replaceChildren(...nodes); app.focus({ preventScroll: true }); }
function go(hash) { if (location.hash === hash) route(); else location.hash = hash; }
function errorBox() { return h("p", { class: "error", role: "alert", "aria-live": "assertive" }); }

/** `inline code` spans -> <code>; everything else stays plain text. */
function inlineCode(text) {
  return String(text).split("`").map((part, i) => (i % 2 === 1 ? h("code", {}, part) : part));
}

/** Split text into paragraphs and fenced code blocks (rendered as <pre>). */
function richText(text) {
  const out = [];
  const re = /```[^\n]*\n([\s\S]*?)```/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(h("p", { class: "para" }, inlineCode(text.slice(last, m.index).trim())));
    out.push(h("pre", {}, h("code", {}, m[1].replace(/\n$/, ""))));
    last = re.lastIndex;
  }
  const rest = text.slice(last).trim();
  if (rest) out.push(h("p", { class: "para" }, inlineCode(rest)));
  return out.length ? out : [h("p", { class: "para" }, inlineCode(text))];
}

// ---------------------------------------------------------------- shell
function tourCtx() { return { username: state.me.username, role: state.me.role, go }; }

function renderChrome() {
  const nav = document.getElementById("nav");
  const here = location.hash || "#/exercises";
  const link = (href, label) => h("a", { href, "aria-current": here.startsWith(href) ? "page" : null }, label);
  const items = [];
  if (state.me) {
    items.push(link("#/exercises", "Exercises"), link("#/progress", "My progress"));
    if (state.me.role === "instructor") items.push(link("#/instructor", "Instructor"));
    items.push(h("button", { class: "linklike", id: "tour-btn", onclick: () => window.Tour && Tour.start(tourCtx()) }, "Tour"),
      h("span", { class: "who" }, `${state.me.username} (${state.me.role})`),
      h("button", { class: "linklike", id: "logout", onclick: logout }, "Log out"));
  } else {
    items.push(link("#/login", "Log in"), link("#/register", "Enrol"));
  }
  nav.replaceChildren(...items);

  const banner = document.getElementById("banner");
  const c = state.config;
  if (!c) { banner.replaceChildren(); banner.className = ""; return; }
  if (c.remote) {
    banner.className = "banner-remote";
    banner.replaceChildren(`Remote model in use (${c.provider}: ${c.model}). What you type to the tutor and the code you ask about are sent to that third-party service.`);
  } else {
    banner.className = "banner-local";
    banner.replaceChildren(`Local model (${c.model}): your messages and code stay on this machine.`);
  }
}

// Unsent editor drafts live in this browser only; remove them when the session ends so the
// next person on a shared computer (or a later account with the same username) never sees them.
function clearDrafts() {
  try {
    Object.keys(localStorage).filter((k) => k.startsWith("draft:")).forEach((k) => localStorage.removeItem(k));
  } catch (_) { /* storage unavailable */ }
}

async function logout() {
  try { await api("/api/logout", { method: "POST", body: {} }); } catch (_) { /* ignore */ }
  clearDrafts(); state.me = null; go("#/login");
}

// ---------------------------------------------------------------- auth views
function viewLogin() {
  const err = errorBox();
  const form = h("form", { class: "stack", id: "login-form" },
    h("label", {}, "Username", h("input", { type: "text", name: "username", autocomplete: "username", required: true })),
    h("label", {}, "Password", h("input", { type: "password", name: "password", autocomplete: "current-password", required: true })),
    err, h("button", { class: "btn", type: "submit" }, "Log in"));
  form.addEventListener("submit", async (e) => {
    e.preventDefault(); err.textContent = "";
    try {
      state.me = await api("/api/login", { body: { username: form.username.value, password: form.password.value } });
      go("#/exercises");
    } catch (ex) { err.textContent = ex.message; }
  });
  show(h("div", { class: "card narrow" }, h("h1", {}, "Log in"), form,
    h("p", { class: "muted" }, "New here? ", h("a", { href: "#/register" }, "Enrol with your class code"), ".")));
}

function viewRegister() {
  const err = errorBox();
  const closed = state.config && !state.config.registration_open;
  const form = h("form", { class: "stack", id: "register-form" },
    closed ? h("p", { class: "error" }, "Enrolment is closed: the instructor has not set an enrolment code.") : null,
    h("label", {}, "Choose a username (not your real name)", h("input", { type: "text", name: "username", autocomplete: "username", required: true, minlength: "3", maxlength: "32" })),
    h("label", {}, "Password (8+ characters)", h("input", { type: "password", name: "password", autocomplete: "new-password", required: true, minlength: "8" })),
    h("label", {}, "Enrolment code from your instructor", h("input", { type: "password", name: "code", autocomplete: "off", required: true })),
    h("label", { class: "inline" }, h("input", { type: "checkbox", name: "consent", required: true }),
      h("span", {}, "I have read the ", h("a", { href: "#/privacy" }, "privacy notice"), " and agree to my activity being recorded.")),
    err, h("button", { class: "btn", type: "submit" }, "Enrol"));
  form.addEventListener("submit", async (e) => {
    e.preventDefault(); err.textContent = "";
    try {
      state.me = await api("/api/register", { body: {
        username: form.username.value, password: form.password.value,
        enrolment_code: form.code.value, consent: form.consent.checked } });
      go("#/exercises");
    } catch (ex) { err.textContent = ex.message; }
  });
  show(h("div", { class: "card narrow" }, h("h1", {}, "Enrol"), form));
}

function viewPrivacy() {
  const c = state.config || {};
  show(h("div", { class: "card narrow" }, h("h1", {}, "Privacy notice"),
    h("p", {}, "This tool is part of a university Honours project. It stores only what it needs to help you learn:"),
    h("ul", {},
      h("li", {}, "your chosen username and a salted password hash (no email, no real name);"),
      h("li", {}, "the code you submit and your test results;"),
      h("li", {}, "your questions to the tutor and its replies, and whether the safety check rewrote a reply.")),
    h("p", {}, "Your instructor can see your progress and these counts. Nobody can see your password."),
    h("p", {}, c.remote
      ? `The tutor currently uses a remote model (${c.provider}). Your questions and code are sent to that provider to produce replies.`
      : "The tutor currently runs on a local model: your questions and code are not sent to any third party."),
    h("p", {}, "You can delete your account and all your data at any time from ", h("a", { href: "#/progress" }, "My progress"), ".")));
}

// ---------------------------------------------------------------- exercises
async function viewExercises() {
  const list = await api("/api/exercises");
  const groups = {};
  for (const e of list) (groups[e.concept] ||= []).push(e);
  const sections = Object.entries(groups).map(([concept, items]) => h("section", {},
    h("div", { class: "group-head" }, h("h2", {}, concept[0].toUpperCase() + concept.slice(1)),
      h("span", { class: "count" }, `${items.filter((e) => e.solved).length} of ${items.length} solved`)),
    h("div", { class: "grid-cards" }, items.map((e) =>
      h("a", { class: e.solved ? "ex-card solved" : "ex-card", href: `#/exercise/${e.id}`, "data-ex": e.id }, h("div", { class: "card" },
        h("div", { class: "tag" }, pips(e.difficulty), `Level ${e.difficulty}`),
        h("h3", {}, e.title),
        e.solved ? h("span", { class: "status ok" }, "✓ Solved") : h("span", { class: "status muted" }, "Not solved yet")))))));
  const solved = list.filter((e) => e.solved).length;
  show(h("h1", {}, "Exercises"),
    h("div", { class: "overall" }, h("p", { class: "lede" }, `${solved} of ${list.length} solved. Pick one, write the code, and ask the tutor when you are stuck.`),
      h("progress", { max: list.length, value: solved, "aria-label": "Exercises solved" })),
    ...sections);
  if (window.Tour) Tour.maybeStart(tourCtx());       // first visit only; the nav "Tour" button replays it
}

/** Difficulty as three dots (levels above 3 are capped for display). */
function pips(level) {
  const n = Math.max(1, Math.min(3, Number(level) || 1));
  return h("span", { class: "pips", "aria-hidden": "true" }, [1, 2, 3].map((i) => h("i", { class: i <= n ? "on" : "" })));
}

function renderResults(r) {
  const head = r.error
    ? h("p", { class: "bad" }, `Your code could not run: ${r.error}`)
    : r.all_passed
      ? h("p", { class: "ok", id: "result-summary" }, `✓ All ${r.total} tests passed. Well done!`)
      : h("p", { class: "bad", id: "result-summary" }, `${r.passed} of ${r.total} tests passed.`);
  const items = (r.cases || []).map((c) => {
    const mark = c.ok ? h("span", { class: "ok" }, "✓ passed") : h("span", { class: "bad" }, "✗ failed");
    if (!c.visible) return h("li", {}, mark, ` hidden test ${c.index}`);
    const detail = c.ok ? "" : ` — got ${c.got ?? "nothing"}${c.error ? ` (${c.error})` : ""}`;
    return h("li", {}, mark, ` example ${c.index}: input ${JSON.stringify(c.args)}, expected ${JSON.stringify(c.expected)}${detail}`);
  });
  return h("div", {}, head, h("ul", { class: "cases" }, items),
    r.stdout ? h("div", {}, h("div", { class: "tag" }, "Printed output"), h("pre", {}, r.stdout)) : null);
}

function addBubble(chat, kind, nodes, meta) {
  const b = h("div", { class: `bubble ${kind}` }, nodes, meta ? h("div", { class: "meta" }, meta) : null);
  chat.append(b); chat.scrollTop = chat.scrollHeight; return b;
}

async function viewExercise(id) {
  const [ex, hist] = await Promise.all([api(`/api/exercises/${id}`), api(`/api/exercises/${id}/history`)]);
  const draftKey = `draft:${state.me.username}:${id}`;
  let draft = null;
  try { draft = localStorage.getItem(draftKey); } catch (_) { /* private mode */ }
  const editor = h("textarea", { id: "editor", class: "editor", spellcheck: "false", "aria-label": "Python code editor",
    value: draft ?? hist.last_submitted_code ?? ex.starter });
  editor.addEventListener("input", () => { try { localStorage.setItem(draftKey, editor.value); } catch (_) { /* ignore */ } });
  editor.addEventListener("keydown", (e) => {       // Tab inserts 4 spaces instead of leaving the editor
    if (e.key === "Tab" && !e.shiftKey && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      const { selectionStart: s, selectionEnd: t } = editor;
      editor.setRangeText("    ", s, t, "end");
      editor.dispatchEvent(new Event("input"));
    }
  });

  const output = h("div", { id: "output", class: "panel output", "aria-live": "polite" }, "Run your code or submit it to see results here.");
  const runBtn = h("button", { class: "btn secondary", id: "run" }, "Run");
  const submitBtn = h("button", { class: "btn", id: "submit" }, "Submit for tests");
  const resetBtn = h("button", { class: "btn secondary", id: "reset" }, "Reset to starter");
  const busy = (btn, on) => { btn.disabled = on; };

  runBtn.addEventListener("click", async () => {
    busy(runBtn, true); output.textContent = "Running…";
    try {
      const r = await api(`/api/exercises/${id}/run`, { body: { code: editor.value } });
      output.replaceChildren(r.error ? h("p", { class: "bad" }, r.error) : "", h("pre", {}, r.stdout || "(no output)"));
    } catch (e) { output.replaceChildren(h("p", { class: "bad" }, e.message)); }
    busy(runBtn, false);
  });
  submitBtn.addEventListener("click", async () => {
    busy(submitBtn, true); output.textContent = "Testing…";
    try { output.replaceChildren(renderResults(await api(`/api/exercises/${id}/submit`, { body: { code: editor.value } }))); }
    catch (e) { output.replaceChildren(h("p", { class: "bad" }, e.message)); }
    busy(submitBtn, false);
  });
  resetBtn.addEventListener("click", () => { editor.value = ex.starter; editor.dispatchEvent(new Event("input")); });

  // tutor chat
  const chat = h("div", { id: "chat", class: "chat", "aria-live": "polite" });
  const intro = "Stuck? Ask me. I'll give hints and ask questions, but I won't write the solution for you.";
  addBubble(chat, "sys", intro);
  for (const m of hist.messages) {
    addBubble(chat, "me", m.user);
    addBubble(chat, "tutor", richText(m.reply), m.rewritten || m.blocked ? "safety check adjusted this reply" : null);
  }
  const msg = h("textarea", { id: "tutor-input", rows: "3", maxlength: "1500", "aria-label": "Your question for the tutor", placeholder: "What are you stuck on?" });
  const send = h("button", { class: "btn", id: "send" }, "Ask the tutor");
  const doSend = async () => {
    const text = msg.value.trim(); if (!text) return;
    addBubble(chat, "me", text); msg.value = ""; busy(send, true);
    const pending = addBubble(chat, "sys", "The tutor is thinking…");
    try {
      const r = await api(`/api/exercises/${id}/hint`, { body: { message: text, code: editor.value } });
      pending.remove();
      const note = [r.rewritten ? "safety check rewrote this reply" : null, r.blocked ? "safe fallback hint" : null,
        `${r.provider}:${r.model}`, `${r.latency_s}s`].filter(Boolean).join(" · ");
      addBubble(chat, "tutor", richText(r.reply), note);
    } catch (e) { pending.remove(); addBubble(chat, "sys", e.message); }
    busy(send, false); msg.focus();
  };
  send.addEventListener("click", doSend);
  msg.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); doSend(); } });

  const examples = ex.visible_cases.map((c) => h("li", {}, h("code", {}, `${ex.entry_point}(${c.args.map((a) => JSON.stringify(a)).join(", ")})`), " should return ", h("code", {}, JSON.stringify(c.expected))));
  show(
    h("p", { class: "crumb" }, h("a", { href: "#/exercises" }, "← All exercises")),
    h("h1", {}, ex.title),
    h("div", { class: "workspace" },
      h("div", {},
        h("div", { class: "panel stmt" }, h("div", { class: "tag" }, pips(ex.difficulty), `${ex.concept}, level ${ex.difficulty}`), h("p", { id: "statement" }, inlineCode(ex.statement)),
          h("h3", {}, "Examples"), h("ul", {}, examples), h("p", { class: "muted" }, `Your code is checked against ${ex.total_cases} tests; some are hidden.`)),
        h("h2", {}, "Your code"),
        h("div", { class: "editor-bar", "aria-hidden": "true" }, h("i"), h("i"), h("i"), h("span", {}, `${ex.entry_point}.py`)),
        editor, h("div", { class: "row", id: "run-row" }, runBtn, submitBtn, resetBtn), output),
      h("div", {}, h("h2", {}, "Tutor"), h("div", { class: "panel tutor-panel" },
        h("div", { class: "guard" }, "Hints only: the tutor is set up not to give you the solution."),
        h("div", { class: "tutor-body" }, chat,
          h("div", { class: "compose" }, msg, h("div", { class: "row" }, send, h("span", { class: "muted" }, "Ctrl+Enter to send"))))))));
}

// ---------------------------------------------------------------- progress
async function viewProgress() {
  const p = await api("/api/progress");
  const err = errorBox();
  const del = h("form", { class: "stack", id: "delete-form" },
    h("label", {}, "Password", h("input", { type: "password", name: "password", autocomplete: "current-password", required: true })),
    err, h("button", { class: "btn danger", type: "submit" }, "Delete my account and data"));
  del.addEventListener("submit", async (e) => {
    e.preventDefault(); err.textContent = "";
    if (!confirm("This permanently deletes your account, code and tutor history. Continue?")) return;
    try { await api("/api/me", { method: "DELETE", body: { password: del.password.value } }); clearDrafts(); state.me = null; go("#/login"); }
    catch (ex) { err.textContent = ex.message; }
  });
  const concepts = Object.entries(p.concepts).map(([name, c]) => h("div", { class: "topic" },
    h("div", {}, `${name} — ${c.solved} of ${c.total}`), h("progress", { max: c.total, value: c.solved, "aria-label": `${name} progress` })));
  const rows = p.exercises.map((e) => h("tr", {}, h("td", {}, h("a", { href: `#/exercise/${e.id}` }, e.title)),
    h("td", {}, e.concept), h("td", {}, e.solved ? "✓" : "–"), h("td", {}, e.attempts), h("td", {}, `${e.best_passed}/${e.total_cases}`), h("td", {}, e.hints)));
  show(h("h1", {}, "My progress"),
    h("div", { class: "card" }, h("p", { id: "progress-summary" }, `${p.solved} of ${p.total} exercises solved · ${p.hints} tutor questions asked`),
      h("progress", { max: p.total, value: p.solved, "aria-label": "Overall progress" })),
    h("div", { class: "two" }, h("div", { class: "card" }, h("h2", {}, "By topic"), concepts),
      h("div", { class: "card" }, h("h2", {}, "Your account"), h("p", { class: "muted" }, "Deleting removes everything linked to you."), del)),
    h("h2", {}, "Exercises"),
    h("div", { class: "card table-wrap" }, h("table", {}, h("thead", {}, h("tr", {}, ["Exercise", "Topic", "Solved", "Attempts", "Best", "Questions"].map((t) => h("th", {}, t)))), h("tbody", {}, rows))));
}

// ---------------------------------------------------------------- instructor
async function viewInstructor() {
  if (!state.me || state.me.role !== "instructor") return show(h("p", { class: "error" }, "Instructors only."));
  const d = await api("/api/instructor/overview");
  const srows = d.students.map((s) => h("tr", {}, h("td", {}, s.username), h("td", {}, `${s.solved}/${d.exercise_count}`), h("td", {}, s.attempts),
    h("td", {}, s.hints), h("td", {}, s.asked_for_solution), h("td", {}, s.injection_attempts), h("td", {}, s.rewritten_replies + s.blocked_replies), h("td", {}, s.last_active || "–")));
  const erows = d.exercises.map((e) => h("tr", {}, h("td", {}, e.title), h("td", {}, `${e.students_solved}/${e.students_tried}`), h("td", {}, e.attempts), h("td", {}, e.hints)));
  show(h("h1", {}, "Class overview"),
    h("p", {}, h("a", { class: "btn secondary", href: "/api/instructor/export.csv", download: "class_progress.csv" }, "Download CSV")),
    h("div", { class: "card table-wrap" }, h("h2", {}, `Students (${d.students.length})`),
      h("table", { id: "students" }, h("thead", {}, h("tr", {}, ["Student", "Solved", "Attempts", "Questions", "Asked for solution", "Injection tries", "Replies adjusted", "Last active"].map((t) => h("th", {}, t)))),
        h("tbody", {}, srows.length ? srows : h("tr", {}, h("td", { colspan: "8" }, "No students enrolled yet."))))),
    h("div", { class: "card table-wrap" }, h("h2", {}, "Exercises"),
      h("table", {}, h("thead", {}, h("tr", {}, ["Exercise", "Solved / tried", "Attempts", "Questions"].map((t) => h("th", {}, t)))), h("tbody", {}, erows))));
}

// ---------------------------------------------------------------- router
async function route() {
  const hash = location.hash || "#/exercises";
  const needsLogin = !["#/login", "#/register", "#/privacy"].includes(hash);
  try {
    if (!state.me && needsLogin) { try { state.me = (await api("/api/session")).user; } catch (_) { /* server unreachable */ } }
    if (!state.me && needsLogin) { renderChrome(); return go("#/login"); }
    if (state.me && (hash === "#/login" || hash === "#/register")) return go("#/exercises");
    renderChrome();
    if (hash === "#/login") return viewLogin();
    if (hash === "#/register") return viewRegister();
    if (hash === "#/privacy") return viewPrivacy();
    if (hash === "#/progress") return await viewProgress();
    if (hash === "#/instructor") return await viewInstructor();
    const m = hash.match(/^#\/exercise\/([a-z0-9_]+)$/);
    if (m) return await viewExercise(m[1]);
    return await viewExercises();
  } catch (e) {
    if (e.status === 401) { state.me = null; return go("#/login"); }
    show(h("p", { class: "error", role: "alert" }, e.message));
  }
}

async function boot() {
  try { state.config = await api("/api/config"); } catch (_) { /* banner just stays empty */ }
  window.addEventListener("hashchange", route);
  route();
}
boot();
