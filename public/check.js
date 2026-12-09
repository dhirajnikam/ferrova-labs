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
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const valueOf = s => (s.id === "area" ? state.area : state.answers[s.id]);

  function renderStep() {
    const s = steps[state.step], n = state.step, total = steps.length, chosen = valueOf(s);
    root.innerHTML = `
      <div class="ck-top"><span class="ck-count">${n === 0 ? "Start" : `Question ${n} of ${total - 1}`}</span>
        <span class="ck-bar" aria-hidden="true"><i style="width:${Math.round((n / (total - 1)) * 100)}%"></i></span></div>
      <fieldset class="ck-q ck-in"><legend tabindex="-1">${esc(s.q)}</legend>
        <div class="ck-opts">${s.a.map((t, i) => `<label class="ck-opt"><input type="radio" name="ck-${s.id}" value="${i}"${chosen === s.values[i] ? " checked" : ""}><span class="ck-dot" aria-hidden="true"></span><span>${esc(t)}</span></label>`).join("")}</div>
      </fieldset>
      <div class="ck-nav">
        <button type="button" class="btn btn-line" data-ck="back"${n === 0 ? " hidden" : ""}>Back</button>
        <button type="button" class="btn btn-ink" data-ck="next"${chosen == null ? " disabled" : ""}>${n === total - 1 ? "See my result" : "Next"}</button>
      </div>`;
  }

  function renderResult() {
    const r = result(state.area, state.answers);
    const deg = Math.round(r.score * 3.6);
    root.innerHTML = `
      <div class="ck-result ck-in" tabindex="-1">
        <div class="ck-head">
          <div class="ck-dial band-${r.band}" style="--deg:0deg" role="img" aria-label="Score ${r.score} out of 100"><b aria-hidden="true">${calm ? r.score : 0}</b><small>/100</small></div>
          <div><p class="ck-band">${esc(r.title)}</p><p>${esc(r.text)}</p></div>
        </div>
        <div class="ck-start"><span>Suggested first step</span><b>${esc(r.start.name)}</b>${r.start.card ? `<a href="#${r.start.card}">What it involves</a>` : ""}</div>
        <div class="ck-nav">
          <button type="button" class="btn btn-accent" data-ck="send">Send this to an engineer</button>
          <button type="button" class="btn btn-line" data-ck="again">Start again</button>
        </div>
        ${r.gaps.length ? `<h3>What to fix first</h3><ul class="ck-gaps">${r.gaps.map(g => `<li>${esc(g.text)}</li>`).join("")}</ul>`
          : r.next.length ? `<h3>What would raise your score</h3><ul class="ck-gaps">${r.next.map(g => `<li>${esc(g.text)}</li>`).join("")}</ul>`
          : `<p class="ck-none">Full marks on every question. You are ready to pilot fast.</p>`}
      </div>`;
    root.querySelector(".ck-result").focus({ preventScroll: true });
    if (root.getBoundingClientRect().top < 80 || root.getBoundingClientRect().top > innerHeight * 0.5) root.scrollIntoView({ block: "start" });
    // The payoff: the ring fills and the number counts up to the score together, about 0.9 s, skipped for reduced motion.
    const dial = root.querySelector(".ck-dial"), num = dial.querySelector("b");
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
    if (opt && e.detail > 0) { const at = state.step; setTimeout(() => { if (state.step === at && valueOf(steps[at]) != null) go(at + 1); }, 220); return; }
    const act = e.target.closest("[data-ck]")?.dataset.ck;
    if (act === "next") go(state.step + 1);
    else if (act === "back") go(state.step - 1);
    else if (act === "again") { state.area = null; state.answers = {}; document.getElementById("form-status").className = "status"; go(0); }
    else if (act === "send") {
      const form = document.getElementById("contact-form");
      const r = result(state.area, state.answers);
      form.elements.service.value = r.start.service;
      form.elements.engagement.value = r.engagement;
      form.elements.message.style.minHeight = "240px";
      // Keep anything the visitor already typed: the summary goes under it, inside the 2,000-character limit.
      const typed = form.elements.message.value.replace(/\n*AI readiness self-check:[\s\S]*$/, "").trim();
      form.elements.message.value = (typed ? typed + "\n\n" : "") + summary(state.area, state.answers);
      const status = document.getElementById("form-status");
      status.className = "status show ok";
      status.innerHTML = `<svg class="ico" aria-hidden="true"><use href="#i-check"/></svg><div><b>Your result is attached.</b><span>It is in the message box below. Add your name, work email and company, then send.</span></div>`;
      form.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
      form.elements.name.focus({ preventScroll: true });
    }
  });

  renderStep();
}
