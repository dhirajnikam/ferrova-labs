// Ferrova Labs — shared behaviour for every page.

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

// Demo console tabs (WAI-ARIA tabs pattern)
const tabs = [...document.querySelectorAll('[role="tab"]')];
function selectTab(tab, focus) {
  tabs.forEach(t => {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
    const p = document.getElementById(t.getAttribute("aria-controls"));
    p.hidden = !on;
    if (on) { p.classList.remove("enter"); void p.offsetWidth; p.classList.add("enter"); }
  });
  if (focus) tab.focus();
}
tabs.forEach((t, i) => {
  t.addEventListener("click", () => selectTab(t));
  t.addEventListener("keydown", e => {
    const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (d) { e.preventDefault(); selectTab(tabs[(i + d + tabs.length) % tabs.length], true); }
    if (e.key === "Home") { e.preventDefault(); selectTab(tabs[0], true); }
    if (e.key === "End") { e.preventDefault(); selectTab(tabs[tabs.length - 1], true); }
  });
});

// Services page: highlight the section in view
const svcLinks = [...document.querySelectorAll(".svc-nav a")];
svcLinks[0]?.classList.add("on"); // first section is in view on load
if (svcLinks.length && "IntersectionObserver" in window) {
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (en.isIntersecting) svcLinks.forEach(a => a.classList.toggle("on", a.hash === "#" + en.target.id));
    });
  }, { rootMargin: "-40% 0px -55% 0px" });
  svcLinks.forEach(a => { const s = document.querySelector(a.hash); if (s) io.observe(s); });
}

// Contact form
const form = document.getElementById("contact-form");
if (form) {
  // Prefill from links like contact.html?service=ai&engagement=pilot
  const params = new URLSearchParams(location.search);
  for (const name of ["service", "engagement", "product"]) {
    const v = params.get(name), sel = form.elements[name];
    if (v && [...sel.options].some(o => o.value === v)) sel.value = v;
  }

  const statusEl = document.getElementById("form-status");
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
    // ponytail: GitHub Pages has no server, so the form only pretends there. Replace with a real endpoint before launch.
    if (location.hostname.endsWith("github.io")) {
      await new Promise(r => setTimeout(r, 600));
      form.reset();
      required.forEach(el => el.removeAttribute("aria-invalid"));
      show("ok", "Request received.", "Thank you — this is a preview site, so nothing was sent. Real submissions arrive once the site launches.");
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

// SalesBot page: scripted demo conversation (no AI call; answers are fixed for the demo)
const demo = document.getElementById("salesbot-demo");
if (demo) {
  const log = demo.querySelector(".sb-log");
  const choices = demo.querySelector(".sb-choices");
  const lead = k => demo.querySelector(`[data-lead="${k}"]`);
  const SCRIPT = {
    start: { bot: "Hi! I’m SalesBot. I can answer questions about our products, check if we’re a fit and book a call with the team. What brings you here?",
      options: [["What does your product do?", "what"], ["How much does it cost?", "price"], ["I’d like a demo", "demo"]] },
    what: { bot: "We help sales teams capture and qualify website leads automatically. What’s your team size?", need: "Lead capture",
      options: [["Under 10 people", "small"], ["10–100 people", "mid"], ["Over 100 people", "large"]] },
    price: { bot: "Pricing depends on your volume and integrations. If you tell me your team size, I can point you to the right plan.", need: "Pricing",
      options: [["Under 10 people", "small"], ["10–100 people", "mid"], ["Over 100 people", "large"]] },
    small: { bot: "The Starter plan fits teams your size. Want me to book a quick call to get you a quote?", status: "Qualified · Starter", options: [["Yes, book a call", "demo"], ["Just browsing", "later"]] },
    mid: { bot: "Growth is our most popular plan for teams like yours — it includes calendar booking and CRM sync. Shall I book a call?", status: "Qualified · Growth", options: [["Yes, book a call", "demo"], ["Just browsing", "later"]] },
    large: { bot: "For larger teams we tailor an Enterprise setup. I’ll get you time with a solutions lead.", status: "Qualified · Enterprise", options: [["Book a call", "demo"]] },
    demo: { bot: "Great — here are the next open slots with our team:", options: [["Tue 10:00", "booked"], ["Wed 14:30", "booked"], ["Thu 09:00", "booked"]] },
    booked: { bot: "Booked! You’ll get a calendar invite by email, and your details are now with our sales team. Anything else?", status: "Meeting booked", options: [["Start over", "start"]] },
    later: { bot: "No problem. I’ve saved this chat — ask me anything whenever you’re ready.", status: "Nurture", options: [["Start over", "start"]] },
  };
  const add = (who, text) => {
    const m = document.createElement("div");
    m.className = "msg " + who;
    m.innerHTML = `<span class="who">${who === "bot" ? "SalesBot" : "Visitor"}</span>`;
    m.append(text);
    log.append(m);
    log.scrollTop = log.scrollHeight;
  };
  let timer;
  const step = key => {
    const s = SCRIPT[key];
    choices.replaceChildren();
    const dots = document.createElement("div");
    dots.className = "msg bot typing"; dots.setAttribute("aria-label", "SalesBot is typing");
    dots.innerHTML = "<i></i><i></i><i></i>";
    log.append(dots); log.scrollTop = log.scrollHeight;
    clearTimeout(timer);
    timer = setTimeout(() => {
      dots.remove();
      add("bot", s.bot);
      if (s.need) lead("need").textContent = s.need;
      if (s.status) { lead("status").textContent = s.status; lead("status").classList.toggle("hot", /Qualified|booked/.test(s.status)); }
      if (key === "booked" || key === "later") lead("name").textContent = "Website visitor";
      s.options.forEach(([label, next]) => {
        const b = document.createElement("button");
        b.type = "button"; b.textContent = label;
        b.addEventListener("click", () => { add("user", label); if (next === "start") reset(); else step(next); });
        choices.append(b);
      });
    }, matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 650);
  };
  const reset = () => {
    log.replaceChildren(); lead("name").textContent = "—"; lead("need").textContent = "—";
    lead("status").textContent = "New visitor"; lead("status").classList.remove("hot");
    step("start");
  };
  demo.querySelector("[data-reset]").addEventListener("click", reset);
  reset();
}
