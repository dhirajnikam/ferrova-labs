// Samadhan AI — shared behaviour for every page.

// Footer year
const yearEl = document.getElementById("year");
if (yearEl) yearEl.textContent = new Date().getFullYear();

// Mobile menu: close on link tap and on Escape
const menu = document.querySelector(".menu");
if (menu) {
  menu.addEventListener("click", e => { if (e.target.closest("a")) menu.open = false; });
  document.addEventListener("click", e => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
  });
}

document.documentElement.classList.add("js");

// Tabs (services, where to start): without JavaScript every panel shows; here only the chosen one does.
const select = (tabs, id, focus) => tabs.querySelectorAll('[role="tab"]').forEach(t => {
  const on = t.getAttribute("aria-controls") === id;
  t.setAttribute("aria-selected", on); t.tabIndex = on ? 0 : -1;
  document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
  if (on && focus) t.focus();
});
document.querySelectorAll("[data-tabs]").forEach(tabs => {
  tabs.classList.add("js");
  const list = [...tabs.querySelectorAll('[role="tab"]')];
  select(tabs, list[0].getAttribute("aria-controls"));
  tabs.addEventListener("click", e => { const t = e.target.closest('[role="tab"]'); if (t) select(tabs, t.getAttribute("aria-controls")); });
  tabs.querySelector('[role="tablist"]').addEventListener("keydown", e => {
    const i = list.indexOf(document.activeElement), k = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (i < 0 || !k) return;
    e.preventDefault(); select(tabs, list[(i + k + list.length) % list.length].getAttribute("aria-controls"), true);
  });
});

// A link to anything inside a tab panel (#ai, #industries, #p-docs) shows that panel, opens its details and scrolls to it.
const reveal = (id, scroll) => {
  const el = id && document.getElementById(id);
  if (!el || el.tagName === "DIALOG") return;
  const panel = el.closest('[role="tabpanel"]');
  if (panel) select(panel.closest("[data-tabs]"), panel.id);
  el.querySelector?.(".pl-more")?.setAttribute("open", "");
  if (el.tagName === "DETAILS") el.open = true;
  if (scroll && panel) (el === panel ? panel.closest("section") : el).scrollIntoView({ block: el === panel ? "start" : "center" });
};
addEventListener("hashchange", () => reveal(location.hash.slice(1), true));
reveal(location.hash.slice(1), true);

// Readiness check: a dialog, opened from any "#check" link; focus goes back to the opener when it closes.
const dlg = document.getElementById("check");
if (dlg?.showModal) {
  let opener;
  const open = from => { if (dlg.open) return; opener = from || document.activeElement; dlg.showModal(); dlg.querySelector("#check-app legend, #check-app .ck-result")?.focus({ preventScroll: true }); };
  dlg.addEventListener("close", () => { if (opener?.isConnected && !location.hash.startsWith("#p-")) opener.focus({ preventScroll: true }); });
  document.addEventListener("click", e => {
    const a = e.target.closest('a[href="#check"]');
    if (a) { e.preventDefault(); open(a); }
  });
  dlg.addEventListener("click", e => {
    // The backdrop is the dialog element itself, so a click counts as outside only when it lands beyond the box.
    const r = dlg.getBoundingClientRect(), out = e.target === dlg && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom);
    if (out || e.target.closest("[data-close-check]")) dlg.close();
    // A link inside the check (the suggested step) closes it, then the page goes to the card.
    const a = e.target.closest('a[href^="#"]');
    if (a && a.getAttribute("href").length > 1) { dlg.close(); if (location.hash === a.getAttribute("href")) reveal(location.hash.slice(1), true); }
  });
  const fromHash = () => { if (location.hash === "#check") { history.replaceState(null, "", location.pathname + location.search); open(); } };
  addEventListener("hashchange", fromHash);
  fromHash();
  window.openCheck = open;
}

// Email buttons: automated browsers (tests, reviewers) set navigator.webdriver, so they never open the real email app here.
if (navigator.webdriver) document.addEventListener("click", e => { if (e.target.closest("a[data-mail], #contact-mail a.btn")) e.preventDefault(); });
// Every email button answers on the page too: a visitor on webmail sees the address and can copy it, so a click never does nothing.
document.addEventListener("click", e => {
  const a = e.target.closest("a[data-mail], #contact-mail a.btn");
  if (!a) return;
  const to = decodeURIComponent(a.getAttribute("href").slice(7).split("?")[0]);
  let bar = document.querySelector(".mailbar");
  if (!bar) {
    bar = document.createElement("div");
    bar.className = "mailbar";
    bar.setAttribute("role", "status");
    bar.innerHTML = `<p><b>Your email app should open with the email written.</b> <span>No email app? Write to <a></a>.</span></p>
      <button type="button" class="btn btn-accent mb-copy">Copy address</button><button type="button" class="mb-close" aria-label="Close">×</button>`;
    document.body.append(bar);
    bar.querySelector(".mb-close").addEventListener("click", () => bar.classList.remove("show"));
    bar.querySelector(".mb-copy").addEventListener("click", async ev => {
      try { await navigator.clipboard.writeText(bar.dataset.to); ev.target.textContent = "Copied"; }
      catch { ev.target.textContent = "Select the address to copy it"; }
    });
  }
  bar.dataset.to = to;
  Object.assign(bar.querySelector("p a"), { href: `mailto:${to}`, textContent: to });
  bar.querySelector(".mb-copy").textContent = "Copy address";
  bar.classList.add("show");
});

// Contact form
const form = document.getElementById("contact-form");
if (form) {
  // Prefill from ?service=ai&engagement=pilot, or from "#contact" links carrying data-service / data-engagement
  const statusEl = document.getElementById("form-status");
  const prefill = (name, v) => { const sel = form.elements[name]; if (v && [...sel.options].some(o => o.value === v)) sel.value = v; };
  const params = new URLSearchParams(location.search);
  for (const name of ["service", "engagement"]) prefill(name, params.get(name));
  document.addEventListener("click", e => {
    const a = e.target.closest('a[href="#contact"][data-engagement]');
    if (!a) return;
    prefill("service", a.dataset.service || "unsure"); prefill("engagement", a.dataset.engagement);
    // Land on the form itself, not the section heading a screen above it.
    e.preventDefault();
    form.scrollIntoView({ block: "start", behavior: "instant" });
    form.elements.name.focus({ preventScroll: true });
    // A starter pilot's button names the pilot in an empty message, so the visitor does not have to.
    // A later choice replaces the "result attached" note, and a pilot over a check summary is added, not hidden.
    document.getElementById("form-note").className = "status note";
    const msg = form.elements.message;
    if (a.dataset.ask && !msg.value.includes(a.dataset.ask)) msg.value = (msg.value.trim() ? msg.value.trim() + "\n" : "") + a.dataset.ask;
    if (a.dataset.pilot && !msg.value.trim()) msg.value = `We would like to scope the ${a.dataset.pilot}.`;
    else if (a.dataset.pilot && !msg.value.includes(a.dataset.pilot)) msg.value += `\nAlso interested in: ${a.dataset.pilot}.`;
    if (a.dataset.pilot) {
      const note = document.getElementById("form-note");
      note.className = "status note show ok";
      note.innerHTML = `<svg class="ico" aria-hidden="true"><use href="#i-check"/></svg><div><b></b><span>Add your name, work email and company, then send.</span></div>`;
      note.querySelector("b").textContent = `The ${a.dataset.pilot} is in your message.`;
    }
  });

  const submit = form.querySelector('button[type="submit"]');
  // With no form endpoint on static hosting the request goes through the visitor's email app, so the button says that.
  const viaEmail = !form.dataset.endpoint && (/(^|\.)(github\.io|samadhanai\.in)$/.test(location.hostname) || params.has("static"));
  if (viaEmail && form.dataset.email) submit.textContent = "Write the email for me";
  const label = submit.textContent;
  const required = [...form.querySelectorAll("[required]")];
  const msgEl = form.elements.message;
  const msgOk = () => msgEl.value.length <= 2000;
  msgEl.addEventListener("input", () => { if (msgEl.getAttribute("aria-invalid") === "true") msgEl.setAttribute("aria-invalid", String(!msgOk())); });
  const valid = el => el.type === "email"
    ? /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value.trim())
    : el.value.trim() !== "";
  const mark = (el, bad = !valid(el)) => el.setAttribute("aria-invalid", String(bad));

  required.forEach(el => {
    el.addEventListener("blur", () => { if (el.value) mark(el); });
    el.addEventListener("input", () => { if (el.getAttribute("aria-invalid") === "true") mark(el); });
  });

  // The answer sits right above the button and is scrolled to and focused, so a send never looks like nothing happened.
  const show = (kind, title, text) => {
    statusEl.className = "status show " + kind;
    requestAnimationFrame(() => { statusEl.scrollIntoView({ block: "center", behavior: "instant" }); statusEl.focus({ preventScroll: true }); });
    statusEl.innerHTML = `<svg class="ico" aria-hidden="true"><use href="#${kind === "ok" ? "i-check" : "i-alert"}"/></svg><div><b></b><span></span></div>`;
    statusEl.querySelector("b").textContent = title;
    statusEl.querySelector("span").textContent = text;
  };

  form.addEventListener("submit", async e => {
    e.preventDefault();
    required.forEach(el => mark(el));
    msgEl.setAttribute("aria-invalid", String(!msgOk()));
    const firstBad = required.find(el => !valid(el)) || (!msgOk() && msgEl);
    if (firstBad) { statusEl.className = "status"; firstBad.focus(); return; }

    statusEl.className = "status";
    submit.disabled = true;
    submit.innerHTML = `<svg class="ico spin" aria-hidden="true"><use href="#i-loader"/></svg>Sending…`;
    // ponytail: GitHub Pages (github.io or samadhanai.in) has no server unless the build sets a form endpoint (data-endpoint). With data-email set, hand the request to the visitor's email app; otherwise show a preview notice.
    if (viaEmail) {
      await new Promise(r => setTimeout(r, 400));
      const to = form.dataset.email;
      if (to) {
        const f = Object.fromEntries(new FormData(form)), opt = n => form.elements[n].selectedOptions[0].text;
        const body = `Name: ${f.name}\nEmail: ${f.email}\nCompany: ${f.company}\nInterested in: ${opt("service")}\nStart with: ${opt("engagement")}\n\n${f.message}`;
        const href = `mailto:${to}?subject=${encodeURIComponent("Project enquiry: " + f.company)}&body=${encodeURIComponent(body)}`;
        // Automated browsers (tests, reviewers) set navigator.webdriver: never hand them to the real email app on this machine.
        if (!navigator.webdriver) location.href = href;
        // Not a success yet: nothing reaches us until the visitor sends the email, so say so and give two ways that work without a mail app.
        show("bad", "One more step: send the email.", `Your email app should open with your request filled in. Nothing reaches us until you send it.`);
        const more = document.createElement("p");
        more.className = "status-more";
        more.innerHTML = `<a class="mailto"></a> <button type="button" class="btn btn-line copy">Copy my request</button><span class="copied"></span>`;
        Object.assign(more.querySelector("a"), { href, textContent: `Open the email again` });
        more.querySelector(".copy").addEventListener("click", async e => {
          const said = more.querySelector(".copied");
          try { await navigator.clipboard.writeText(`To: ${to}\n\n${body}`); e.target.textContent = "Copied"; said.textContent = `Paste it into an email to ${to}.`; }
          catch { said.textContent = `Copy did not work here. Write to ${to}.`; }
        });
        statusEl.querySelector("div").append(more);
      } else {
        form.reset();
        required.forEach(el => el.removeAttribute("aria-invalid"));
        document.getElementById("form-note").className = "status note";
        document.dispatchEvent(new Event("contact:sent"));
        show("ok", "Request received.", "Thank you — this is a preview site, so nothing was sent. Real submissions arrive once the site launches.");
      }
      submit.disabled = false;
      submit.textContent = label;
      return;
    }
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(Object.fromEntries(new FormData(form)))
      });
      const data = await res.json().catch(() => ({}));
      if (res.status === 400 && Array.isArray(data.fields)) {
        data.fields.forEach(n => form.elements[n] && mark(form.elements[n], true));
        show("bad", "Please check the highlighted fields.", data.error || "Some details were not accepted.");
        return;
      }
      if (!res.ok) throw new Error("http " + res.status);
      form.reset();
      required.forEach(el => el.removeAttribute("aria-invalid"));
      document.getElementById("form-note").className = "status note";
      document.dispatchEvent(new Event("contact:sent"));
      show("ok", "Request received.", `Thank you. An engineer will reply to your work email${"replyFast" in form.dataset ? " within one business day" : ""}.`);
    } catch {
      show("bad", "Your request was not sent.", "We couldn’t reach the server. Check your connection and try again — your details are still in the form.");
    } finally {
      submit.disabled = false;
      submit.textContent = label;
    }
  });
}

// Mobile call-to-action bar: shows once the hero buttons have scrolled past, and stays away over the swipe rows and the contact section
const mcta = document.querySelector(".mcta");
if (mcta) {
  const heroActions = document.querySelector(".hero .actions");
  const zones = [...document.querySelectorAll("#pilots, #contact")];
  let queued = false;
  const update = () => {
    queued = false;
    const passed = !heroActions || heroActions.getBoundingClientRect().bottom < 0;
    const over = dlg?.open || zones.some(z => { const r = z.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; });
    mcta.classList.toggle("away", !passed || over);
  };
  addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
  addEventListener("resize", update);
  update();
}

// Hero console: plays an example run line by line and stops where a person decides: Approve or Hold.
// Nothing approves itself; with reduced motion the lines show at once. The visitor can pick another run.
const con = document.querySelector(".console[data-runs]");
if (con) {
  const runs = JSON.parse(con.dataset.runs);
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const list = con.querySelector(".con-lines"), act = con.querySelector(".con-act"), chips = con.querySelector(".con-chips");
  const icon = n => `<svg class="ico ico-sm" aria-hidden="true"><use href="#i-${n}"/></svg>`;
  let timers = [], token = 0;
  const later = (fn, ms) => timers.push(setTimeout(fn, ms));
  const add = ([k, i, t], extra = "") => {
    const li = Object.assign(document.createElement("li"), { className: `l-${k} con-new ${extra}`, innerHTML: `${icon(i)}<span></span>` });
    li.querySelector("span").textContent = t; list.append(li); return li;
  };
  const end = (run, me, line, last) => {
    add(line, "l-decided");
    later(() => {
      if (me !== token) return;
      if (last) add(last);
      act.innerHTML = `<a class="con-cta" href="#${run.card}">${run.cta} ${icon("arrow")}</a>`;
      act.querySelector("a").focus({ preventScroll: true });
    }, calm ? 0 : 600);
  };
  const wait = (run, me) => {
    if (me !== token) return;
    act.innerHTML = `<div class="con-wait"><p><b></b><span>Nothing posts until a person approves. Every step is logged.</span></p><div class="con-btns"><button type="button" class="btn con-approve">Approve</button><button type="button" class="btn btn-line con-hold">Hold</button></div></div>`;
    act.querySelector("b").textContent = `Waiting for ${run.who}`;
    act.querySelector(".con-approve").addEventListener("click", () => { act.innerHTML = ""; end(run, me, ["ok", "check", "Approved by your team · logged"], run.lines[4]); });
    act.querySelector(".con-hold").addEventListener("click", () => { act.innerHTML = ""; end(run, me, ["ask", "users", "Held and sent back with a note · logged"]); });
  };
  const play = i => {
    timers.forEach(clearTimeout); timers = []; const me = ++token; const run = runs[i];
    con.querySelector(".con-agent").textContent = run.agent;
    con.querySelector(".con-metric").textContent = run.metric;
    chips.querySelectorAll("button").forEach((b, j) => b.setAttribute("aria-pressed", j === i));
    list.innerHTML = ""; act.innerHTML = "";
    const steps = run.lines.slice(0, 4);
    if (calm) { steps.forEach(l => add(l)); wait(run, me); return; }
    // The first two lines are there at once, so the box is never empty.
    steps.slice(0, 2).forEach(l => add(l));
    steps.slice(2).forEach((l, j) => later(() => { if (me === token) add(l); }, 500 + j * 600));
    later(() => wait(run, me), 500 + 2 * 600);
  };
  // On load the first run already stands at the decision, so the first screen shows a person deciding; picking a run replays it.
  const show = i => { timers.forEach(clearTimeout); timers = []; const me = ++token; list.innerHTML = ""; act.innerHTML = ""; runs[i].lines.slice(0, 4).forEach(l => add(l)); wait(runs[i], me); };
  chips.hidden = false;
  chips.addEventListener("click", e => { const b = e.target.closest("[data-run]"); if (b) play(runs.findIndex(r => r.id === b.dataset.run)); });
  show(0);
}
