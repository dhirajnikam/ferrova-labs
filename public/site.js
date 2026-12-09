// Samadhan AI — shared behaviour for every page.

// Footer year
const yearEl = document.getElementById("year");
if (yearEl) yearEl.textContent = new Date().getFullYear();

// Mobile menu: close on link tap and on Escape
const menu = document.querySelector(".menu");
if (menu) {
  menu.addEventListener("click", e => { if (e.target.closest("a")) menu.open = false; });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
  });
}

// Services: opening a link to a service (#ai, #ml…) expands its row
const openTarget = () => { const el = location.hash && document.getElementById(location.hash.slice(1)); if (el?.tagName === "DETAILS") el.open = true; };
addEventListener("hashchange", openTarget);
openTarget();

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
    // A starter pilot's button names the pilot in an empty message, so the visitor does not have to.
    // A later choice replaces the "result attached" note, and a pilot over a check summary is added, not hidden.
    statusEl.className = "status";
    const msg = form.elements.message;
    if (a.dataset.pilot && !msg.value.trim()) msg.value = `We would like to scope the ${a.dataset.pilot}.`;
    else if (a.dataset.pilot && !msg.value.includes(a.dataset.pilot)) msg.value += `\nAlso interested in: ${a.dataset.pilot}.`;
  });

  const submit = form.querySelector('button[type="submit"]');
  const label = submit.textContent;
  const required = [...form.querySelectorAll("[required]")];
  const valid = el => el.type === "email"
    ? /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value.trim())
    : el.value.trim() !== "";
  const mark = (el, bad = !valid(el)) => el.setAttribute("aria-invalid", String(bad));

  required.forEach(el => {
    el.addEventListener("blur", () => { if (el.value) mark(el); });
    el.addEventListener("input", () => { if (el.getAttribute("aria-invalid") === "true") mark(el); });
  });

  const show = (kind, title, text) => {
    statusEl.className = "status show " + kind;
    statusEl.innerHTML = `<svg class="ico" aria-hidden="true"><use href="#${kind === "ok" ? "i-check" : "i-alert"}"/></svg><div><b></b><span></span></div>`;
    statusEl.querySelector("b").textContent = title;
    statusEl.querySelector("span").textContent = text;
  };

  form.addEventListener("submit", async e => {
    e.preventDefault();
    required.forEach(el => mark(el));
    const firstBad = required.find(el => !valid(el));
    if (firstBad) { firstBad.focus(); return; }

    statusEl.className = "status";
    submit.disabled = true;
    submit.innerHTML = `<svg class="ico spin" aria-hidden="true"><use href="#i-loader"/></svg>Sending…`;
    // ponytail: GitHub Pages (github.io or samadhanai.in) has no server unless the build sets a form endpoint (data-endpoint). With data-email set, hand the request to the visitor's email app; otherwise show a preview notice.
    if (!form.dataset.endpoint && (/(^|\.)(github\.io|samadhanai\.in)$/.test(location.hostname) || params.has("static"))) {
      await new Promise(r => setTimeout(r, 400));
      const to = form.dataset.email;
      if (to) {
        const f = Object.fromEntries(new FormData(form)), opt = n => form.elements[n].selectedOptions[0].text;
        const body = `Name: ${f.name}\nEmail: ${f.email}\nCompany: ${f.company}\nInterested in: ${opt("service")}\nStart with: ${opt("engagement")}\n\n${f.message}`;
        const href = `mailto:${to}?subject=${encodeURIComponent("Project enquiry: " + f.company)}&body=${encodeURIComponent(body)}`;
        location.href = href;
        // Not a success yet: nothing reaches us until the visitor sends the email, so say so and give two ways that work without a mail app.
        show("bad", "One more step: send the email.", `Your email app should open with your request filled in. Nothing reaches us until you send it.`);
        const more = document.createElement("p");
        more.className = "status-more";
        more.innerHTML = `<a class="mailto"></a> <button type="button" class="btn btn-line copy">Copy my request</button>`;
        Object.assign(more.querySelector("a"), { href, textContent: `Open the email again` });
        more.querySelector(".copy").addEventListener("click", async e => {
          try { await navigator.clipboard.writeText(`To: ${to}\n\n${body}`); e.target.textContent = `Copied. Paste it into an email to ${to}`; }
          catch { e.target.textContent = `Copy failed. Write to ${to}`; }
        });
        statusEl.querySelector("div").append(more);
      } else {
        form.reset();
        required.forEach(el => el.removeAttribute("aria-invalid"));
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
      show("ok", "Request received.", "Thank you — a senior engineer will reply to your work email within one business day.");
    } catch {
      show("bad", "Your request was not sent.", "We couldn’t reach the server. Check your connection and try again — your details are still in the form.");
    } finally {
      submit.disabled = false;
      submit.textContent = label;
    }
  });
}

// Starter pilots: on phones the details start folded, so six cards stay short
if (matchMedia("(max-width: 760px)").matches) document.querySelectorAll(".pl-more").forEach(d => { d.open = false; });

// Mobile call-to-action bar: out of the way while the hero buttons or the contact section are on screen
const mcta = document.querySelector(".mcta");
if (mcta && "IntersectionObserver" in window) {
  const seen = new Set();
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target));
    mcta.classList.toggle("away", seen.size > 0);
  });
  document.querySelectorAll(".hero .actions, #check, #contact").forEach(el => io.observe(el));
}
