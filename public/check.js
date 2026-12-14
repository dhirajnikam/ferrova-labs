// AI readiness check: one question at a time, result in place, hand-off to the contact form. Scoring lives in readiness.js.
import { AREAS, QUESTIONS, result, summary } from "./readiness.js";

const root = document.getElementById("check-app");
if (root) {
  const steps = [
    { id: "area", q: "What would you most like AI to take on?", a: AREAS.map(x => x.label), values: AREAS.map(x => x.id) },
    ...QUESTIONS.map(x => ({ ...x, values: x.a.map((_t, i) => i) })),
  ];
  const state = { step: 0, area: null, answers: {} };
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  // The exact result text last put in the form: removing only that keeps whatever the visitor typed around it.
  let inserted = "";
  // If the visitor edited the result, fall back to removing the block by its shape: the header line and the Area and answer lines under it.
  const stripSummary = t => (inserted && t.includes(inserted) ? t.replace(inserted, "") : t.replace(/AI readiness self-check:[^\n]*(\n(Area:|- )[^\n]*)*/, ""))
    .replace(/\n{3,}/g, "\n\n").trim();
  // The phone bar points to the check until a result exists, then to the form.
  const mcta = document.querySelector(".mcta");
  document.addEventListener("contact:sent", () => { inserted = ""; setMcta(false); });
  // After a result the bar reopens the check and sends from there, so the answer shows where the visitor can see it.
  mcta?.addEventListener("click", e => { if (mcta.getAttribute("href") === "#contact") { e.preventDefault(); window.openCheck?.(); root.querySelector('[data-ck="send"]')?.click(); } });
  const setMcta = done => { if (!mcta) return; mcta.setAttribute("href", done ? "#contact" : "#check"); mcta.firstChild.textContent = done ? (mailTo ? "Email my result " : "Send my result ") : "Check your AI readiness "; };
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // With the contact form off, the build puts the email address here and Send writes the result into an email instead.
  const mailTo = root.dataset.email;
  const mailHref = () => `mailto:${mailTo}?subject=${encodeURIComponent(`AI readiness check: ${result(state.area, state.answers).score}/100`)}&body=${encodeURIComponent(summary(state.area, state.answers) + "\n\nName:\nCompany:\n")}`;
  const valueOf = s => (s.id === "area" ? state.area : state.answers[s.id]);

  // When a step appeared: a click on the same spot moments later is the tail of the last answer, not a new one.
  let shownAt = 0;
  const dlgEl = root.closest("dialog");
  function renderStep() {
    shownAt = performance.now();
    if (dlgEl) dlgEl.dataset.step = state.step === 0 ? "first" : "mid";
    setTimeout(() => root.querySelector(".ck-q")?.classList.remove("ck-wait"), 450);
    const s = steps[state.step], n = state.step, total = steps.length, chosen = valueOf(s);
    root.innerHTML = `
      <div class="ck-top"><span class="ck-count">${n === 0 ? "Start" : `Question ${n} of ${total - 1}`}</span>
        <span class="ck-bar" aria-hidden="true"><i style="width:${Math.round((n / (total - 1)) * 100)}%"></i></span></div>
      <fieldset class="ck-q ck-in ck-wait"><legend tabindex="-1">${esc(s.q)}</legend>
        <div class="ck-opts">${s.a.map((t, i) => `<label class="ck-opt"><input type="radio" name="ck-${s.id}" value="${i}"${chosen === s.values[i] ? " checked" : ""}><span class="ck-dot" aria-hidden="true"></span><span>${esc(t)}</span></label>`).join("")}</div>
      </fieldset>
      <div class="ck-nav ck-step-nav">
        <button type="button" class="btn btn-line" data-ck="back"${n === 0 ? " hidden" : ""}>Back</button>
        <button type="button" class="btn btn-ink" data-ck="next"${chosen == null ? " disabled" : ""}>${n === total - 1 ? "See my result" : "Next"}</button>
      </div>`;
  }

  function renderResult() {
    if (dlgEl) dlgEl.dataset.step = "result";
    const r = result(state.area, state.answers);
    const deg = Math.round(r.score * 3.6);
    // Early on, a number out of 100 reads as a mark. Below pilot range the dial shows the first of three stages instead;
    // the score still travels in the emailed summary.
    const early = r.band === "foundations";
    root.innerHTML = `
      <div class="ck-result ck-in" tabindex="-1">
        <div class="ck-head">
          ${early ? `<div class="ck-dial ck-stage band-foundations" style="--deg:120deg" role="img" aria-label="Stage 1 of 3: foundations"><b aria-hidden="true">Step 1</b><small>of 3 stages</small></div>`
            : `<div class="ck-dial band-${r.band}" style="--deg:0deg" role="img" aria-label="Score ${r.score} out of 100"><b aria-hidden="true">${calm ? r.score : 0}</b><small>readiness</small></div>`}
          <div><p class="ck-band">${esc(r.title)}</p><p>${esc(r.text)}</p></div>
        </div>
        <div class="ck-start"><span>Suggested first step</span><b>${esc(r.start.name)}</b>${r.start.card ? `<a href="#${r.start.card}">What it involves</a>` : ""}</div>
        <div class="ck-nav">
          <button type="button" class="btn btn-accent" data-ck="send">${mailTo ? "Email this to an engineer" : "Send this to an engineer"}</button>
          <button type="button" class="btn btn-line" data-ck="again">Start again</button>
        </div>
        ${mailTo ? `<p class="ck-mail" role="status"></p>` : ""}
        ${r.gaps.length ? `<h3>Where we would start</h3><ul class="ck-gaps">${r.gaps.map(g => `<li>${esc(g.text)}</li>`).join("")}</ul>`
          : r.next.length ? `<h3>What would take you further</h3><ul class="ck-gaps">${r.next.map(g => `<li>${esc(g.text)}</li>`).join("")}</ul>`
          : `<p class="ck-none">Full marks on every question. You are ready to pilot fast.</p>`}
      </div>`;
    root.querySelector(".ck-result").focus({ preventScroll: true });
    setMcta(true);
    root.closest("dialog")?.scrollTo(0, 0);
    // The payoff: the ring fills and the number counts up to the score together, about 0.9 s, skipped for reduced motion.
    const dial = root.querySelector(".ck-dial"), num = dial.querySelector("b");
    if (early) return;
    if (calm) { dial.style.setProperty("--deg", deg + "deg"); return; }
    requestAnimationFrame(() => dial.style.setProperty("--deg", deg + "deg"));
    const t0 = performance.now();
    const tick = t => { const k = Math.min(1, (t - t0) / 900), e = 1 - (1 - k) ** 3; num.textContent = Math.round(r.score * e); if (k < 1 && num.isConnected) requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }

  function go(step) {
    state.step = step;
    if (step >= steps.length) renderResult();
    else { renderStep(); root.querySelector("legend").focus({ preventScroll: true }); }
  }

  root.addEventListener("change", e => {
    if (!e.target.matches("input[type=radio]")) return;
    const s = steps[state.step], v = s.values[+e.target.value];
    if (s.id === "area") state.area = v; else state.answers[s.id] = v;
    root.querySelector('[data-ck="next"]').disabled = false;
  });
  // A pointer choice moves on by itself; keyboard users move with Next, so arrowing through options never skips a question.
  root.addEventListener("click", e => {
    const opt = e.target.closest(".ck-opt");
    if (opt && e.detail > 0 && performance.now() - shownAt < 450) { e.preventDefault(); return; }
    if (opt && e.detail > 0) { const at = state.step; setTimeout(() => { if (state.step === at && valueOf(steps[at]) != null) go(at + 1); }, 220); return; }
    const act = e.target.closest("[data-ck]")?.dataset.ck;
    if (act === "next") go(state.step + 1);
    else if (act === "back") go(state.step - 1);
    else if (act === "again") {
      state.area = null; state.answers = {};
      // A restart takes the old result back out of the form, so a later send never carries a stale answer.
      const form = document.getElementById("contact-form"), note = document.getElementById("form-note");
      if (form && inserted && form.elements.message.value.includes(inserted)) {
        form.elements.message.value = stripSummary(form.elements.message.value).replace(/^Also interested in: (.+)\.$/, "We would like to scope the $1.");
        if (!/^We would like to scope/.test(form.elements.message.value)) { form.elements.service.value = "unsure"; form.elements.engagement.value = "unsure"; }
      }
      inserted = "";
      if (note) note.className = "status note";
      setMcta(false);
      go(0);
    }
    else if (act === "send" && mailTo) {
      // Automated browsers (tests, reviewers) set navigator.webdriver: never hand them to the real email app on this machine.
      const href = mailHref();
      if (!navigator.webdriver) location.href = href;
      const said = root.querySelector(".ck-mail");
      // Webmail users get no email app: the copy button carries the whole result, so it is never lost.
      said.innerHTML = `<span>Your email app should open with your result written out. Nothing reaches us until you send it.</span>
        <span class="ck-mail-more"><button type="button" class="btn btn-line ck-copy">Copy my result</button><span class="ck-copied">No email app? Copy it and send it to <a href="mailto:${esc(mailTo)}">${esc(mailTo)}</a>.</span></span>`;
      said.dataset.href = href;
      said.querySelector(".ck-copy").addEventListener("click", async e => {
        const note = said.querySelector(".ck-copied");
        try { await navigator.clipboard.writeText(`To: ${mailTo}\n\n${summary(state.area, state.answers)}\n\nName:\nCompany:\n`); e.target.textContent = "Copied"; note.textContent = `Paste it into an email to ${mailTo}.`; }
        catch {
          // No clipboard (an http page, an in-app browser, a refused permission): show the result itself, selected, to copy by hand.
          note.textContent = `Copy did not work here. Select the text below and send it to ${mailTo}.`;
          const box = Object.assign(document.createElement("textarea"), { className: "ck-text", readOnly: true, rows: 8, value: `${summary(state.area, state.answers)}\n\nName:\nCompany:` });
          box.setAttribute("aria-label", "Your result");
          said.querySelector(".ck-text")?.remove(); said.append(box); box.focus(); box.select();
        }
      });
      // The answer shows wherever the click came from (the phone bar sits sections away), on the smallest screens too.
      said.scrollIntoView({ block: "center", behavior: "instant" });
    }
    else if (act === "send") {
      const form = document.getElementById("contact-form");
      const r = result(state.area, state.answers);
      form.elements.service.value = r.start.service;
      form.elements.engagement.value = r.engagement;
      form.elements.message.style.minHeight = "240px";
      // Keep anything the visitor already typed: the summary goes under it, inside the 2,000-character limit.
      const typed = stripSummary(form.elements.message.value);
      let full = summary(state.area, state.answers), cut = false;
      // The form takes 2,000 characters: when typed text plus the full result is longer, the result keeps its first two lines.
      const room = 2000 - (typed ? typed.length + 2 : 0);
      if (full.length > room) { cut = true; full = full.split("\n").slice(0, 2).join("\n"); if (full.length > room) full = full.split("\n")[0]; if (full.length > room) full = ""; }
      form.elements.message.value = typed && full ? typed + "\n\n" + full : typed || full;
      inserted = full;
      const status = document.getElementById("form-note");
      status.className = "status note show ok";
      status.innerHTML = `<svg class="ico" aria-hidden="true"><use href="#i-check"/></svg><div><b>${full ? "Your result is attached." : "Your message is full."}</b><span>${full ? `It is in the message box below${cut ? ", shortened to fit your message" : ""}. ` : "The result did not fit in the 2,000 characters, so it was not added. "}Add your name, work email and company, then send.</span></div>`;
      root.closest("dialog")?.close();
      form.scrollIntoView({ behavior: "instant", block: "start" });
      form.elements.name.focus({ preventScroll: true });
    }
  });

  renderStep();
  // Arriving on #check opens the dialog before this module draws the question, so focus moves to it now.
  if (dlgEl?.open && dlgEl.contains(document.activeElement) && document.activeElement.matches(".dlg-x")) root.querySelector("legend").focus({ preventScroll: true });
}
