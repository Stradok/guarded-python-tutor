"use strict";
/* First-visit guided tour. Same constraints as app.js: no innerHTML and no inline style attributes (the server's CSP is
   style-src 'self'); positions are set through the CSSOM (element.style.x = ...), which that policy allows.
   Public API:  Tour.maybeStart(ctx)  (auto, once per user per browser)   Tour.start(ctx)  (replay from the nav)
   ctx = { username, role, go(hash) } */
(function () {
  const KEY = (u) => `tour:v1:${u}`;
  let active = null, starting = false;
  const doneNow = new Set();                          // survives a failing localStorage.setItem, so Skip can never restart the tour

  function seen(u) { if (doneNow.has(u)) return true; try { return localStorage.getItem(KEY(u)) === "1"; } catch (_) { return true; } }   // no storage: never nag
  function markSeen(u) { doneNow.add(u); try { localStorage.setItem(KEY(u), "1"); } catch (_) { /* ignore */ } }

  function mk(tag, attrs, ...kids) {
    const el = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === "class") el.className = v;
      else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
      else el.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids.flat()) if (kid != null) el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    return el;
  }

  function stepsFor(role) {
    const s = [
      { title: "Welcome", text: "Practise Python with short exercises. When you are stuck, ask the tutor for a hint. It is set up to guide you, never to write the answer for you.", route: "#/exercises", wait: "a.ex-card" },
      { title: "Pick an exercise", text: "Exercises are grouped by topic. The dots show how hard each one is, and a green edge means you have solved it.", target: "a.ex-card", route: "#/exercises", wait: "a.ex-card" },
      { title: "Read the task", text: "The task and some examples are here. Your code is also checked against more tests that stay hidden.", target: ".stmt", route: "exercise", wait: ".stmt" },
      { title: "Write your code", text: "Type your solution here. Tab inserts spaces, and your draft is kept in this browser until you log out.", target: "#editor", route: "exercise", wait: "#editor" },
      { title: "Run and submit", text: "Run shows what your code prints. Submit for tests grades it and tells you which tests passed.", target: "#run-row", route: "exercise", wait: "#run-row" },
      { title: "Ask the tutor", text: "Describe what you are stuck on and press Ctrl+Enter. You get hints and questions. A safety check replaces any reply that would give the solution away.", target: ".tutor-panel", route: "exercise", wait: ".tutor-panel" },
      { title: "Track your progress", text: "See what you have solved, your attempts and the questions you asked. You can also delete your account and all your data there.", target: "nav a[href='#/progress']" },
    ];
    if (role === "instructor") s.push({ title: "Class overview", text: "As an instructor you can see each student's progress and download it as a CSV file.", target: "nav a[href='#/instructor']" });
    s.push({ title: "Where your data goes", text: "This banner says which model answers you. With a local model your messages stay on this machine. With a remote model they are sent to that provider.", target: "#banner" });
    return s;
  }

  function waitFor(sel, ms) {
    return new Promise((resolve) => {
      const t0 = Date.now();
      (function tick() {
        if (document.querySelector(sel)) return resolve(true);
        if (Date.now() - t0 > ms) return resolve(false);
        setTimeout(tick, 60);
      })();
    });
  }

  const narrow = () => window.matchMedia("(max-width: 640px)").matches;

  function start(ctx) {                                // replay can be pressed on any page: the tour needs the exercise list first
    if (active || starting) return;
    if (document.querySelector("a.ex-card")) return build(ctx);
    starting = true;
    ctx.go("#/exercises");
    waitFor("a.ex-card", 5000).then(() => { starting = false; build(ctx); });
  }

  function build(ctx) {
    if (active) return;
    const first = document.querySelector("a.ex-card");
    const exId = first ? first.dataset.ex : null;
    const steps = stepsFor(ctx.role).filter((s) => s.route !== "exercise" || exId);
    const prevFocus = document.activeElement;
    let i = 0;

    const spot = mk("div", { class: "tour-spot hidden" });
    const title = mk("h2", { id: "tour-title" });
    const text = mk("p", { id: "tour-text" });
    const count = mk("span", { class: "tour-count" });
    const back = mk("button", { type: "button", class: "btn secondary", id: "tour-back" }, "Back");
    const next = mk("button", { type: "button", class: "btn", id: "tour-next" }, "Next");
    const skip = mk("button", { type: "button", class: "tour-skip", id: "tour-skip" }, "Skip tour");
    const card = mk("div", { class: "tour-card", "aria-live": "polite" }, title, text, mk("div", { class: "tour-foot" }, count, mk("span", { class: "tour-btns" }, back, next)), skip);
    const backdrop = mk("div", { class: "tour-backdrop" });
    const root = mk("div", { id: "tour", role: "dialog", "aria-modal": "true", "aria-labelledby": "tour-title", "aria-describedby": "tour-text" }, backdrop, spot, card);

    function place(step, scroll = true) {
      const target = step.target ? document.querySelector(step.target) : null;
      const missing = !target || (target.id === "banner" ? !target.textContent.trim() : target.offsetParent === null);
      if (missing) {
        spot.classList.add("hidden"); backdrop.classList.add("dim"); card.classList.add("center");
        card.style.top = ""; card.style.left = "";
        return;
      }
      if (scroll) target.scrollIntoView({ block: narrow() ? "start" : "center", inline: "nearest" });
      const r = target.getBoundingClientRect(), pad = 8;
      backdrop.classList.remove("dim"); card.classList.remove("center"); spot.classList.remove("hidden");
      spot.style.left = `${r.left - pad}px`; spot.style.top = `${r.top - pad}px`;
      spot.style.width = `${r.width + 2 * pad}px`; spot.style.height = `${r.height + 2 * pad}px`;
      const cw = card.offsetWidth, ch = card.offsetHeight, vw = window.innerWidth, vh = window.innerHeight;
      const gap = pad + 12, clampX = (x) => Math.min(Math.max(8, x), Math.max(8, vw - cw - 8)), clampY = (y) => Math.min(Math.max(8, y), Math.max(8, vh - ch - 8));
      let top, left;
      if (r.bottom + gap + ch <= vh - 8) { top = r.bottom + gap; left = clampX(r.left); }          // below the target
      else if (r.top - gap - ch >= 8) { top = r.top - gap - ch; left = clampX(r.left); }           // above it
      else if (r.left - gap - cw >= 8) { left = r.left - gap - cw; top = clampY(r.top); }          // to its left
      else if (r.right + gap + cw <= vw - 8) { left = r.right + gap; top = clampY(r.top); }        // to its right
      else { top = clampY(r.top + 12); left = clampX(r.left); }                                    // huge target: overlap it
      card.style.top = `${top}px`;
      card.style.left = `${left}px`;
    }

    let seq = 0;
    async function show(n) {
      const mine = ++seq;
      i = n;
      const step = steps[i];
      title.textContent = step.title;
      text.textContent = step.text;
      count.textContent = `Step ${i + 1} of ${steps.length}`;
      back.disabled = i === 0;
      next.textContent = i === steps.length - 1 ? "Done" : "Next";
      next.setAttribute("aria-label", i === steps.length - 1 ? "Finish the tour" : "Next step");
      if (step.route) {
        const want = step.route === "exercise" ? `#/exercise/${exId}` : step.route;
        if (location.hash !== want) ctx.go(want);
      }
      if (step.wait) await waitFor(step.wait, 5000);
      if (active !== api || mine !== seq) return;                  // finished, or a newer step was requested, while waiting
      place(step);
      next.focus({ preventScroll: true });
    }

    function finish() {
      if (active !== api) return;
      active = null;
      window.removeEventListener("resize", onResize);
      window.removeEventListener("scroll", onScroll, true);
      document.removeEventListener("keydown", onKey, true);
      root.remove();
      markSeen(ctx.username);
      ctx.go("#/exercises");
      if (prevFocus && document.contains(prevFocus)) prevFocus.focus({ preventScroll: true });
    }

    const onResize = () => place(steps[i], false);
    let raf = 0;
    const onScroll = () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; if (active === api) place(steps[i], false); }); };
    function onKey(e) {
      if (e.key === "Escape") { e.preventDefault(); finish(); return; }
      if (e.key === "ArrowRight" && !next.disabled) { e.preventDefault(); next.click(); return; }
      if (e.key === "ArrowLeft" && !back.disabled) { e.preventDefault(); back.click(); return; }
      if (e.key === "Tab") {                                       // keep focus inside the dialog
        const items = [back, next, skip].filter((b) => !b.disabled);
        const at = items.indexOf(document.activeElement);
        e.preventDefault();
        items[(at + (e.shiftKey ? items.length - 1 : 1)) % items.length].focus();
      }
    }

    next.addEventListener("click", () => { if (i === steps.length - 1) finish(); else show(i + 1); });
    back.addEventListener("click", () => { if (i > 0) show(i - 1); });
    skip.addEventListener("click", finish);
    const api = { finish };
    active = api;
    document.body.append(root);
    window.addEventListener("resize", onResize);
    window.addEventListener("scroll", onScroll, true);
    document.addEventListener("keydown", onKey, true);
    show(0);
  }

  window.Tour = {
    start(ctx) { start(ctx); },
    maybeStart(ctx) { if (!active && !seen(ctx.username)) setTimeout(() => { if (!active && !seen(ctx.username)) start(ctx); }, 150); },
    isActive() { return active !== null; },
  };
})();
