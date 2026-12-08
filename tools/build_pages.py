#!/usr/bin/env python3
"""One-off generator for the Samadhan AI static pages (output: public/*.html)."""
import sys, os, re, json
OUT = sys.argv[1]

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <!-- Lucide icons (ISC licence), lucide-static -->
  <symbol id="i-alert" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></symbol>
  <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></symbol>
  <symbol id="i-up" viewBox="0 0 24 24"><path d="M7 7h10v10"/><path d="M7 17 17 7"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="m16 9-5.5 5.5L8 12"/></symbol>
  <symbol id="i-file" viewBox="0 0 24 24"><path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/><path d="M14 2v5a1 1 0 0 0 1 1h5"/><circle cx="11.5" cy="14.5" r="2.5"/><path d="M13.3 16.3 15 18"/></symbol>
  <symbol id="i-loader" viewBox="0 0 24 24"><path d="M21 12a9 9 0 1 1-6.219-8.56"/></symbol>
  <symbol id="i-mail" viewBox="0 0 24 24"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></symbol>
  <symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 5h16"/><path d="M4 12h16"/><path d="M4 19h16"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></symbol>
  <symbol id="i-bot" viewBox="0 0 24 24"><path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/></symbol>
  <symbol id="i-code" viewBox="0 0 24 24"><path d="m18 16 4-4-4-4"/><path d="m6 8-4 4 4 4"/><path d="m14.5 4-5 16"/></symbol>
  <symbol id="i-flow" viewBox="0 0 24 24"><rect width="8" height="8" x="3" y="3" rx="2"/><path d="M7 11v4a2 2 0 0 0 2 2h4"/><rect width="8" height="8" x="13" y="13" rx="2"/></symbol>
  <symbol id="i-brain" viewBox="0 0 24 24"><path d="M12 13h4"/><path d="M12 18h6a2 2 0 0 1 2 2v1"/><path d="M12 8h8"/><path d="M12 9a4.17 4.17 0 0 1-3 4"/><path d="M16 8V5a2 2 0 0 1 2-2"/><path d="M6 18a4 4 0 0 1-2-7.465"/><path d="M6.004 5.125a4 4 0 0 0-2.526 5.77"/><path d="M6.294 6.294A3 3 0 1 1 12 5v13a4 4 0 1 1-7.967-.518"/><circle cx="16" cy="13" r=".5" fill="currentColor"/><circle cx="18" cy="3" r=".5" fill="currentColor"/><circle cx="20" cy="21" r=".5" fill="currentColor"/><circle cx="20" cy="8" r=".5" fill="currentColor"/></symbol>
  <symbol id="i-users" viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></symbol>
</svg>"""


def ico(name, cls="ico"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'

def _webp_size(path):
    b = open(path, "rb").read(30)
    kind = b[12:16]
    if kind == b"VP8X": return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8 ": return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        bits = int.from_bytes(b[21:25], "little"); return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ValueError(path)

def photo(name, alt="", cls="", sizes="100vw", eager=False):
    """Responsive Unsplash photo from public/img (name-1000.webp / name-2000.webp). alt="" marks it decorative."""
    w, h = _webp_size(os.path.join(OUT, "img", f"{name}-1000.webp"))
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img class="{cls}" src="img/{name}-1000.webp" srcset="img/{name}-1000.webp 1000w, img/{name}-2000.webp 2000w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{alt}" {load} decoding="async">')


BRAND = "Samadhan"
SITE_URL = "https://samadhanai.in/"
# ponytail: until there is a form backend, the static site hands submissions to the visitor's email app.
CONTACT_EMAIL = "info@samadhanai.in"  # empty = form shows the preview notice on static hosting
# Social profiles, in display order. Paste the full URL; an empty one is left off the page.
# WhatsApp: https://wa.me/91XXXXXXXXXX (country code, no + or spaces).
SOCIAL = [
  ("LinkedIn", ""),
  ("GitHub", ""),
  ("X", ""),
  ("YouTube", ""),
  ("WhatsApp", ""),
]
SOCIAL = [(name, url) for name, url in SOCIAL if url]
def social_links(cls):
    if not SOCIAL: return ""
    return f'<ul class="{cls}" aria-label="{BRAND} AI elsewhere">' + "".join(
        f'<li><a href="{url}" rel="noopener me" target="_blank">{name}<svg class="ico ico-sm" aria-hidden="true"><use href="#i-up"/></svg><span class="sr"> (opens in a new tab)</span></a></li>' for name, url in SOCIAL) + "</ul>"
# ponytail: static hosting has no server. Set a form service URL that accepts JSON POSTs (Formspree, Getform, a serverless function)
# and enquiries arrive directly; empty = the form opens the visitor's email app, which loses webmail and phone users.
FORM_ENDPOINT = ""
NAV = [("#services", "Services"), ("#industries", "Industries"), ("#approach", "Approach"), ("#engage", "Ways to work"), ("#faq", "FAQ")]
CTA = "Get a pilot proposal"

# Logo: a rounded S for Samadhan ("solution"), completed by a saffron dot: the bindu, the point where the problem resolves.
MARK = '<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><path d="M30 10H17a6 6 0 0 0-6 6v2a6 6 0 0 0 6 6h14a6 6 0 0 1 6 6v2a6 6 0 0 1-6 6H11" fill="none" stroke="currentColor" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="38.5" cy="10" r="4" fill="#F28C1E"/></svg>'
WORDMARK = f'<span class="brand-name">{BRAND}<span> AI</span></span>'

def header(home):
    p = "" if home else "index.html"  # the 404 page links back into the one page
    links = "".join(f'<a href="{p}{h}">{t}</a>' for h, t in NAV)
    cta = f'<a href="{p}#contact" class="btn btn-ink">{CTA}</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="{p or '#top'}" aria-label="{BRAND} AI home">{MARK}{WORDMARK}</a>
    <nav class="nav" aria-label="Main">{links}{cta}</nav>
    <details class="menu">
      <summary aria-label="Menu">{ico("menu", "ico ico-lg i-open")}{ico("x", "ico ico-lg i-close")}</summary>
      <nav class="menu-panel" aria-label="Mobile">{links}{cta}</nav>
    </details>
  </div>
</header>"""

def esc(t): return t.replace("&", "&amp;")
def chip(text, tone=""): return f'<span class="chip {tone}">{text}</span>'
def gets(*items): return '<div class="pv"><p class="pv-ask">What you get</p><ul class="gets">' + "".join(f'<li>{ico("check", "ico ico-sm")}{t}</li>' for t in items) + "</ul></div>"

# ---------- services: id, name, outcome, what it does, what we measure, use cases, preview ----------
CAPS = [
  ("ai", "AI agents & generative AI", "Lower cost to serve",
   "Agents and LLM tools that answer requests, read documents and draft the next step, with people approving what matters.",
   "Cost per resolved request · hours of manual work saved",
   [("AI agents", "Support, operations and back-office requests handled across your systems."),
    ("Document AI", "Invoices, GST bills, KYC documents and contracts turned into clean data."),
    ("Knowledge assistants", "Answers from your own documents, with sources linked, in English, Hindi, Marathi, Tamil and other Indian languages.")],
   gets("A working agent connected to your own tools", "An evaluation on your real requests before launch", "Human review steps where mistakes would matter", "Monitoring, runbook and handover to your team")),
  ("ml", "Machine learning", "Better decisions, sooner",
   "Models trained on your history that forecast demand, score customers and flag risk before it costs you.",
   "Accuracy against your current method",
   [("Forecasting", "Demand, stock, cash flow and staffing."),
    ("Scoring", "Lead, churn and credit scores your team can act on."),
    ("Anomaly detection", "Fraud, faults and unusual activity flagged early.")],
   gets("A baseline of how well you forecast or score today", "A model tested against that baseline on held-out data", "Predictions delivered where your team already works", "Drift monitoring and a retraining schedule")),
  ("compliance", "AI governance & compliance", "AI you can defend",
   "Risk assessments, documentation and controls that get your AI ready for India’s DPDP Act and Rules, MeitY’s AI governance guidelines and sector rules such as RBI’s FREE-AI framework, plus the EU AI Act for clients abroad. We work alongside your legal team.",
   "Systems assessed · open risks closed before launch",
   [("DPDP readiness", "Data mapping, consent notices and breach response, in place before the main DPDP Rules apply in May 2027."),
    ("Model documentation", "Model cards, data sheets and decision logs auditors can read."),
    ("Bias & safety testing", "Test sets that check fairness, accuracy and misuse.")],
   gets("An inventory of your AI systems and their risk level", "A gap analysis against DPDP, MeitY and your sector regulator’s rules", "Model cards, data sheets and decision logs", "Bias and safety tests you can rerun on every release")),
  ("data", "Data engineering", "Data you can trust",
   "Pipelines, warehouses and MLOps that keep data clean and current, so reports agree and models stay accurate.",
   "Data freshness · failed loads · time to answer",
   [("Pipelines & warehouses", "Reliable, current data from every system."),
    ("Analytics & BI", "Dashboards people actually use."),
    ("MLOps", "Model monitoring, drift checks and retraining.")],
   gets("Pipelines with tests and alerts on every load", "One agreed definition for each key metric", "A warehouse your reports and models share", "Ownership and documentation for each dataset")),
  ("software", "Software development", "Products shipped, not stuck",
   "Web and mobile apps, APIs and modernised legacy systems, built with automated tests and released every sprint.",
   "Release frequency · defects reaching users",
   [("Web & mobile apps", "Customer products and internal tools."),
    ("APIs & integrations", "Your systems connected, and AI wired into them."),
    ("Legacy modernisation", "Old systems rebuilt without stopping the business.")],
   gets("Software released in small, tested increments", "Automated tests and security scans in the pipeline", "Documentation your own engineers can pick up", "A support period after launch")),
  ("cloud", "Cloud & DevOps", "Lower bills, fewer outages",
   "Secure, observable infrastructure on AWS, Azure or Google Cloud, hosted in Indian regions such as Mumbai, Hyderabad or Delhi when data must stay in India, with the GPU capacity AI workloads need.",
   "Monthly cloud spend · uptime · time to recover",
   [("Cloud migration", "Workloads moved safely, with a rollback plan."),
    ("DevOps & CI/CD", "Automated builds, tests and releases."),
    ("Cost optimisation", "Spend you don’t need found and removed.")],
   gets("Infrastructure defined as code and reviewed", "Monitoring, tested backups, and logs kept in India for 180 days as CERT-In requires", "A cost review with savings you can act on", "A migration plan with a rollback at every step")),
]
SERVICE_NAMES = {c[0]: c[1] for c in CAPS}

LD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "ProfessionalService", "name": f"{BRAND} AI", "url": SITE_URL,
    "logo": SITE_URL + "icon-512.png", "image": SITE_URL + "og.png",
    "slogan": "Your problem. Our samadhan.", "description": "AI services agency from India: AI agents and generative AI, machine learning, AI governance and compliance, data engineering, software development, and cloud and DevOps.",
    "knowsAbout": [c[1] for c in CAPS], **({"email": CONTACT_EMAIL} if CONTACT_EMAIL else {}), **({"sameAs": [u for _n, u in SOCIAL]} if SOCIAL else {}), "areaServed": "IN", "address": {"@type": "PostalAddress", "addressCountry": "IN"},
}) + "</script>"

# Hero trust line: every item restates a commitment already made elsewhere on the page.
PROOF = ["Fixed scope, agreed before we start", "Go or no-go on your own numbers", "Data hosted in India when it must stay here", "An engineer replies within one business day"]

# ---------- industries: name, service to prefill, starting points (capabilities, not client claims) ----------
INDUSTRIES = [
  ("Banking, NBFC & insurance", "ai", ["KYC and loan documents read and checked", "Fraud and unusual activity flagged early", "AI controls mapped to RBI’s FREE-AI framework"]),
  ("Manufacturing", "ml", ["Demand and inventory forecasts by plant and SKU", "Maintenance predicted from machine data", "Quality checks from line-camera images"]),
  ("Retail & D2C", "ai", ["Support agents on chat, email and WhatsApp, in Indian languages", "Store and SKU demand forecasting", "Product listings written and checked at scale"]),
  ("Healthcare & diagnostics", "ai", ["Claims and TPA paperwork turned into clean data", "Patient questions answered from approved content", "Health data handled under the DPDP Act"]),
  ("Logistics & supply chain", "ml", ["Invoices, e-way bills and delivery proofs read into your ERP", "Arrival-time and volume forecasts", "Exceptions flagged before customers call"]),
  ("SaaS & startups", "software", ["LLM features built into your product", "Evaluations and guardrails before launch", "Cloud and GPU spend kept in check"]),
]

# ---------- FAQ: the questions a buyer asks before sending the form ----------
FAQ = [
  ("How much does a pilot cost?", "It depends on the workflow and the data involved, so we don’t publish a rate card. Your proposal states a fixed scope, cost and timeline before any work starts, and nothing beyond it is billed without your approval."),
  ("How long does it take?", "A pilot covers one workflow, so it is measured in weeks, not quarters. Your proposal fixes the exact dates before work starts."),
  ("Do we need clean data, or a lot of it?", "No. We start with the data you have and measure its quality in the first weeks. If it isn’t good enough, you learn that early, along with what it would take to fix."),
  # OWNER: confirm the NDA sentence before this goes live.
  ("Where does our data go?", "Where your security team agrees. We can work in your own cloud account or in Indian regions such as Mumbai or Hyderabad, and only the people on the project get access. We sign your NDA before you share any data."),
  # OWNER: confirm the ownership terms before this goes live.
  ("Who owns what you build?", "You do. The code, models trained on your data, prompts and documentation are handed over to your team at the end of the engagement."),
  ("What if the pilot misses the number?", "Then you get a clear no-go, with the reasons and what would have to change, before you spend on a full build. That is why we start small."),
  ("Do you work with startups and smaller teams?", "Yes. A pilot on one workflow suits a ten-person startup as well as an enterprise team."),
  ("Which languages can the AI work in?", "English, Hindi, Marathi, Tamil and other Indian languages, for chat, documents and search."),
]
FAQ_LD = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}) + "</script>"

def page(file, title, desc, body, home=True):
    foot_p = "" if home else "index.html"
    html = f"""<!DOCTYPE html>
<html lang="en-IN" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#F7F1E6">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND} AI">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{BRAND} AI, an AI services agency from India: Your problem. Our samadhan.">
<meta name="twitter:card" content="summary_large_image">
{LD + FAQ_LD if home else ""}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;1,9..144,300&amp;family=Hanken+Grotesk:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Tiro+Devanagari+Hindi&amp;text=%E0%A4%B8%E0%A4%AE%E0%A4%BE%E0%A4%A7%E0%A4%BE%E0%A4%A8&amp;display=swap" rel="stylesheet">
{f'<link rel="canonical" href="{SITE_URL}">' if home else '<meta name="robots" content="noindex">'}
<link rel="icon" href="favicon.ico?v=3" sizes="48x48">
<link rel="icon" href="favicon.svg?v=3" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png?v=3">
<link rel="manifest" href="site.webmanifest?v=3">
<link rel="alternate" type="text/plain" href="llms.txt" title="Plain-text summary for AI assistants">
<link rel="stylesheet" href="styles.css">
</head>
<body>
{SPRITE}
{header(home)}
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap foot-row">
    <a class="brand" href="{foot_p or '#top'}" aria-label="{BRAND} AI home">{MARK}{WORDMARK}</a>
    <nav aria-label="Footer">{"".join(f'<a href="{foot_p}{h}">{t}</a>' for h, t in NAV)}<a href="{foot_p}#about">About</a><a href="{foot_p}#contact">Contact</a></nav>
    {social_links("social")}
    <p><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> · © <span id="year">2026</span> {BRAND} AI, India · <span lang="hi">समाधान</span> means solution · Photography via Unsplash</p>
  </div>
</footer>
{f'<a class="mcta btn btn-accent" href="#contact" data-engagement="pilot">{CTA} {ico("arrow", "ico ico-sm")}</a>' if home else ""}
<script src="site.js" defer></script>
</body>
</html>"""
    with open(os.path.join(OUT, file), "w") as f:
        f.write(html)

def kicker(n, text): return f'<p class="kicker"><span>{n}</span>{text}</p>'
def to_contact(label, service="", engagement="pilot", cls="link"):
    data = (f' data-service="{service}"' if service else "") + f' data-engagement="{engagement}"'
    return f'<a class="{cls}" href="#contact"{data}>{label} {ico("arrow", "ico ico-sm")}</a>'

# ---------- the one page ----------
svc_rows = "".join(
  f'<details class="svc" id="{cid}"{" open" if i == 0 else ""}>'
  f'<summary><span class="n">{i + 1:02}</span><span class="t"><small>{esc(name)}</small><b>{outcome}</b></span>'
  f'<span class="d">{what}</span><span class="pm" aria-hidden="true"></span></summary>'
  f'<div class="svc-body"><div><ul class="uses">' + "".join(f'<li><b>{esc(t)}</b>{d}</li>' for t, d in uses) + '</ul>'
  f'<p class="measure"><span>Impact we measure</span>{measure}</p>{to_contact("Talk to us about this", cid)}</div>{pv}</div></details>'
  for i, (cid, name, outcome, what, measure, uses, pv) in enumerate(CAPS))

svc_opts = "".join(f'<option value="{v}">{esc(t)}</option>' for v, t in [("unsure", "Not sure yet"), *SERVICE_NAMES.items()])
eng_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("pilot", "Pilot"), ("project", "Project"), ("team", "Dedicated team")])

page("index.html", f"{BRAND} AI: AI services agency from India",
 f"{BRAND} AI is an AI services agency from India. Samadhan means solution: we build AI agents, machine learning, data platforms, cloud and software, and get AI ready for compliance, each tied to a measurable business outcome.",
f"""<section class="hero" aria-labelledby="hero-title">
  <div class="wrap">
    <p class="eyebrow">AI services agency · Built in India</p>
    <div class="hero-grid">
      <h1 id="hero-title">Your problem. <em>Our samadhan.</em></h1>
      <div class="hero-side">
        <p class="lede">We build <b>AI agents, document automation and machine learning</b> for Indian businesses, with the data, cloud and software underneath, and prove each one on your own data before you scale.</p>
        <div class="actions">{to_contact(CTA, cls="btn btn-accent")}<a href="#industries" class="btn btn-line">See it in your industry</a></div>
        <ul class="proof" aria-label="How we work">{"".join(f'<li>{ico("check", "ico ico-sm")}{t}</li>' for t in PROOF)}</ul>
      </div>
    </div>
    <figure class="hero-fig">
      {photo("hero-dev", cls="hero-ph", sizes="(max-width: 1240px) 100vw, 1200px", eager=True)}
      <div class="score" aria-label="Illustrative pilot scorecard">
        <p class="score-h"><b>Pilot scorecard</b><span>Example</span></p>
        <ol>
          <li class="done"><b>Metric</b><span>First-reply time on support</span><em>Wk 1</em></li>
          <li class="done"><b>Baseline</b><span>Measured on your real tickets</span><em>Wk 1–2</em></li>
          <li class="now"><b>Target</b><span>Agreed before we build</span><em>Wk 2</em></li>
          <li><b>Decision</b><span>Go or no-go on the evidence</span><em>Wk 6</em></li>
        </ol>
      </div>
    </figure>
    <ul class="index" aria-label="Services">{"".join(f'<li><a href="#{cid}"><span>{i + 1:02}</span>{esc(name)}</a></li>' for i, (cid, name, *_r) in enumerate(CAPS))}</ul>
  </div>
</section>

<section class="sec" id="services" aria-labelledby="services-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("01", "Services")}
      <h2 id="services-title">Six services. <em>One measure: impact.</em></h2>
      <p class="lede">AI first, with the data, cloud, software and compliance work that makes it last. Each one is tied to a number we track with you.</p>
    </div>
    <div class="svc-list">{svc_rows}</div>
  </div>
</section>

<section class="sec alt" id="industries" aria-labelledby="ind-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("02", "Industries")}
      <h2 id="ind-title">Where AI pays off <em>in your business.</em></h2>
      <p class="lede">Common starting points we build for. Each one can become a pilot, with the number it has to move agreed up front.</p>
    </div>
    <div class="inds">{"".join(f'<article class="ind"><p class="tag">{i + 1:02}</p><h3>{esc(name)}</h3><ul>' + "".join(f"<li>{t}</li>" for t in items) + f'</ul>{to_contact("Discuss your use case", sid)}</article>' for i, (name, sid, items) in enumerate(INDUSTRIES))}</div>
  </div>
</section>

<section class="sec dark" id="foundations" aria-labelledby="stack-title">
  <div class="wrap">
    <div class="stack-grid">
      <div class="sec-head">
        {kicker("03", "Foundations")}
        <h2 id="stack-title">AI on <em>solid foundations.</em></h2>
        <p class="lede">AI projects often stall on what’s underneath. We build the whole stack, so the system that impresses in a demo still works a year later. Governance runs through every layer.</p>
      </div>
      <figure class="stack" aria-label="Diagram: AI built on software, cloud and data, with governance across every layer">
        <div class="layers">
          <div class="layer ai"><span>01</span><b>AI</b><i>Agents · generative AI · machine learning</i></div>
          <div class="layer"><span>02</span><b>Software</b><i>Apps · APIs · integrations</i></div>
          <div class="layer"><span>03</span><b>Cloud</b><i>Infrastructure · DevOps · GPUs</i></div>
          <div class="layer"><span>04</span><b>Data</b><i>Pipelines · warehouses · MLOps</i></div>
        </div>
        <div class="rail"><span>Governance &amp; compliance</span></div>
      </figure>
    </div>
    <div class="frameworks">
      <p>Frameworks we align to<br><small>Alignment, not certification</small></p>
      <ul><li>DPDP Act &amp; Rules 2025</li><li>India AI Governance Guidelines</li><li>RBI FREE-AI</li><li>CERT-In directions</li><li>ISO/IEC 42001</li><li>ISO/IEC 27001</li><li>EU AI Act</li><li>GDPR</li><li>OWASP Top 10 for LLMs</li></ul>
    </div>
  </div>
</section>

<section class="sec" id="approach" aria-labelledby="approach-title">
  <div class="wrap approach">
    <figure class="tall">{photo("whiteboard", "Two people sketching a plan on a whiteboard", sizes="(max-width: 900px) 100vw, 40vw")}</figure>
    <div>
      <div class="sec-head">
        {kicker("04", "Approach")}
        <h2 id="approach-title">Proof <em>before you scale.</em></h2>
        <p class="lede">Every engagement starts small, on one workflow, with a number agreed up front.</p>
      </div>
      <ol class="steps">
        <li><span>1</span><h3>Find</h3><p>We pick one workflow, measure how it performs today and agree the number it has to move.</p></li>
        <li><span>2</span><h3>Prove</h3><p>A working system on your real data, scored against that number. You get a clear go or no-go.</p></li>
        <li><span>3</span><h3>Scale</h3><p>We take it to production on solid data and cloud foundations, and report the impact every month.</p></li>
      </ol>
    </div>
  </div>
  <div class="wrap trust">
    <div>{ico("shield")}<h3>Your data stays yours</h3><p>Access controls, logging and hosting chosen with your security team.</p></div>
    <div>{ico("check")}<h3>Tested before it ships</h3><p>Test sets built from your real cases, checked on every change.</p></div>
    <div>{ico("users")}<h3>People stay in charge</h3><p>Approvals and hand-offs wherever a mistake would matter.</p></div>
  </div>
</section>

<section class="sec alt" id="engage" aria-labelledby="engage-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("05", "Ways to work")}
      <h2 id="engage-title">Start small. <em>Grow when it pays.</em></h2>
    </div>
    <div class="models">
      <article class="model main"><p class="tag">Recommended first step</p><h3>Pilot</h3><p>A fixed-scope project that proves one AI use case on your own data, with a go or no-go at the end.</p>{to_contact("Plan a pilot")}</article>
      <article class="model"><p class="tag">Fixed milestones</p><h3>Project</h3><p>A system taken from specification to launch: AI, data platform, app or cloud migration.</p>{to_contact("Scope a project", engagement="project")}</article>
      <article class="model"><p class="tag">Month to month</p><h3>Dedicated team</h3><p>AI, data, cloud and software engineers working as part of your team.</p>{to_contact("Build a team", engagement="team")}</article>
    </div>
    <div class="includes">
      <div><h3>Every pilot includes</h3><p>One workflow, one agreed number, and a decision you can defend at the end.</p>{to_contact(CTA, cls="btn btn-accent")}</div>
      <ul class="gets">{"".join(f'<li>{ico("check", "ico ico-sm")}{t}</li>' for t in ["A workflow chosen with you, and the number it has to move", "A baseline measured on your real data", "A working system on your data, not a slide deck", "A scorecard against the agreed number", "A go or no-go report, with the cost to scale", "Code, documentation and findings handed to your team"])}</ul>
    </div>
  </div>
</section>

<section class="sec" id="faq" aria-labelledby="faq-title">
  <div class="wrap faq-grid">
    <div class="sec-head">
      {kicker("06", "Questions")}
      <h2 id="faq-title">Before you <em>get in touch.</em></h2>
      <p class="lede">Straight answers to what buyers ask us first. Anything else, ask in the form.</p>
    </div>
    <div class="faq">{"".join(f'<details class="qa"{" open" if i == 0 else ""}><summary>{q}<span class="pm" aria-hidden="true"></span></summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))}</div>
  </div>
</section>

<section class="sec alt" id="about" aria-labelledby="about-title">
  <div class="wrap">
    <div class="name-grid">
      <div>
        {kicker("07", "The name")}
        <p class="deva" lang="hi">समाधान</p>
        <p class="say">sa·maa·dhaan · noun</p>
      </div>
      <div>
        <h2 id="about-title">Named for <em>the answer.</em></h2>
        <dl class="senses">
          <div><dt>Hindi</dt><dd>A solution: the answer that settles a problem.</dd></div>
          <div><dt>Marathi</dt><dd>Also contentment: the calm that comes when something is properly resolved.</dd></div>
          <div><dt>Sanskrit root</dt><dd><i>sam + ā + dhā</i>, to put together: every piece placed where it belongs.</dd></div>
        </dl>
      </div>
    </div>
    <div class="trust">
      <div>{ico("flow")}<h3>Problem first</h3><p>We start from your workflow and the number it has to move, not from a model we want to sell.</p></div>
      <div>{ico("check")}<h3>Solved means running</h3><p>A demo is not a samadhan. Done means live on your data, measured, and handed over.</p></div>
      <div>{ico("users")}<h3>Settled, not just shipped</h3><p>Documentation, training and support after launch, until your team runs it with confidence.</p></div>
    </div>
  </div>
</section>

<section class="sec dark contact" id="contact" aria-labelledby="contact-title">
  {photo("night-office", cls="contact-bg")}
  <div class="wrap contact-grid">
    <div>
      {kicker("08", "Start a project")}
      <h2 id="contact-title">Find your <em>first AI win.</em></h2>
      <p class="lede">Tell us the work you’d like AI to take on, or the number you want to move.</p>
      <ol class="next">
        <li><b>An engineer reads it</b><span>Someone who builds these systems, not a salesperson.</span></li>
        <li><b>We reply within one business day (IST)</b><span>With questions, and a time to talk if it’s a fit.</span></li>
        <li><b>You get a pilot proposal</b><span>The metric, the data we need, cost and timeline.</span></li>
      </ol>
      <p class="alt-contact">{ico("mail")}<span>Prefer email? <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></span></p>
      {social_links("social social-contact")}
    </div>
    <form class="form" id="contact-form" action="{FORM_ENDPOINT or "/api/contact"}" method="post" novalidate{f' data-endpoint' if FORM_ENDPOINT else ""}{f' data-email="{CONTACT_EMAIL}"' if CONTACT_EMAIL else ""}>
      <div class="field">
        <label for="f-name">Full name</label>
        <input id="f-name" name="name" autocomplete="name" maxlength="120" required aria-describedby="e-name">
        <span class="err" id="e-name">{ico("alert", "ico ico-sm")}Enter your name.</span>
      </div>
      <div class="field">
        <label for="f-email">Work email</label>
        <input id="f-email" name="email" type="email" autocomplete="email" maxlength="254" required aria-describedby="e-email">
        <span class="err" id="e-email">{ico("alert", "ico ico-sm")}Enter a valid email, like name@company.com.</span>
      </div>
      <div class="field">
        <label for="f-company">Company</label>
        <input id="f-company" name="company" autocomplete="organization" maxlength="160" required aria-describedby="e-company">
        <span class="err" id="e-company">{ico("alert", "ico ico-sm")}Enter your company name.</span>
      </div>
      <div class="field">
        <label for="f-service">What are you interested in?</label>
        <select id="f-service" name="service">{svc_opts}</select>
      </div>
      <div class="field full">
        <label for="f-engagement">How would you like to start?</label>
        <select id="f-engagement" name="engagement">{eng_opts}</select>
      </div>
      <div class="field full">
        <label for="f-msg">What should AI improve? <span class="opt">(optional)</span></label>
        <textarea id="f-msg" name="message" maxlength="2000"></textarea>
      </div>
      <div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
      <div class="status" id="form-status" role="status" aria-live="polite"></div>
      <div class="form-foot">
        <button class="btn btn-accent" type="submit">Send my request</button>
        <small>{ico("shield", "ico ico-sm")}We use these details only to reply to you. No mailing lists, never shared.</small>
      </div>
    </form>
  </div>
</section>""")

# ---------- 404 ----------
page("404.html", f"Page not found: {BRAND} AI", "This page does not exist.",
f"""<section class="hero lost" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Error 404</p>
    <h1 id="page-title">Lost <em>page.</em></h1>
    <p class="lede">The page you’re looking for doesn’t exist or has moved. Everything now lives on one page.</p>
    <div class="actions"><a class="btn btn-ink" href="index.html">Go to the homepage</a><a class="btn btn-line" href="index.html#contact">Start a project</a></div>
  </div>
</section>""", home=False)

# ---------- llms.txt (llmstxt.org format: a plain summary for AI assistants and crawlers) ----------
U = SITE_URL + "index.html"
def bullets(items): return "\n".join(f"- {t}" for t in items)
llms = f"""# {BRAND} AI

> {BRAND} AI is an AI services agency based in India. The name comes from samadhan (समाधान), Hindi and Marathi for "solution". We design, build and run AI agents, generative AI and machine learning systems, together with the data engineering, cloud infrastructure and software development they depend on, and we help clients make AI systems ready for regulation such as India's DPDP Act and the EU AI Act. We are based in India and work with clients in India and abroad. Every engagement is tied to a business metric agreed at the start.

Key facts:

- The name: samadhan means a solution in Hindi; in Marathi it also means contentment, the calm when something is properly resolved; its Sanskrit root (sam + ā + dhā) means to put together. Our principles follow from it: problem first, solved means running in production, settled not just shipped.

- We sell services (consulting and engineering), not software products or licences.
- We build AI that works in English and Indian languages, for documents such as GST invoices and KYC records.
- The recommended first step is a fixed-scope pilot on one workflow, scored on the client's real data, ending in a go or no-go decision.
- After a pilot, clients continue with a fixed-milestone project or a dedicated team billed month to month.
- We work on AWS, Azure and Google Cloud, including Indian regions (Mumbai, Hyderabad, Delhi) for data residency, and align to India's DPDP Act 2023 and DPDP Rules 2025, MeitY's India AI Governance Guidelines (November 2025), RBI's FREE-AI framework (August 2025), CERT-In's incident-reporting directions, ISO/IEC 42001, ISO/IEC 27001, the EU AI Act, GDPR and the OWASP Top 10 for LLM applications. Aligning to a framework is not a certification.
- Contact is through the form on the website or by email at {CONTACT_EMAIL}{"".join(f", {n}: {u}" for n, u in SOCIAL)}; an engineer replies within one business day (IST).

## Services

""" + "\n".join(f"- [{name}]({U}#{cid}): {what} Typical work: {'; '.join(t for t, _d in uses)}. Measured by: {measure}." for cid, name, _, what, measure, uses, _p in CAPS) + f"""

## How we work

- [Approach]({U}#approach): three steps. Find: pick one workflow, measure it today and agree the number it has to move. Prove: a working system on real data, scored against that number, ending in go or no-go. Scale: production on solid data and cloud foundations, with impact reported monthly.
- [Safeguards]({U}#approach): access controls, logging and hosting chosen with the client's security team; test sets built from real cases and run on every change; human approvals wherever a mistake would matter.
- [Foundations]({U}#foundations): AI is built on software, cloud and data layers, with governance across all of them.

## Industries

""" + "\n".join(f"- [{name}]({U}#industries): {'; '.join(items)}." for name, _s, items in INDUSTRIES) + f"""

## Ways to work

- [Pilot]({U}#engage): fixed scope, proves one AI use case on the client's own data, ends in go or no-go. Recommended first step.
- [Project]({U}#engage): a system taken from specification to launch on fixed milestones (AI, data platform, app or cloud migration).
- [Dedicated team]({U}#engage): AI, data, cloud and software engineers working inside the client's team, month to month.

## Frequently asked questions

""" + "\n".join(f"- [{q}]({U}#faq) {a}" for q, a in FAQ) + f"""

## Contact

- [Start a project]({U}#contact): describe the work you want AI to take on, or the number you want to move. An engineer, not a salesperson, replies within one business day with questions and, if it fits, a pilot proposal (metric, data needed, cost and timeline).

## Optional

- [Home page]({SITE_URL}): the full website; everything lives on one page.
"""
with open(os.path.join(OUT, "llms.txt"), "w") as f:
    f.write(llms)

# ---------- crawler and install files ----------
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n")
with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
    f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>{SITE_URL}</loc></url>\n</urlset>\n')
with open(os.path.join(OUT, "site.webmanifest"), "w") as f:
    json.dump({"name": f"{BRAND} AI", "short_name": BRAND, "start_url": ".", "display": "browser", "background_color": "#F7F1E6", "theme_color": "#F7F1E6",
               "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}, f, indent=2)
print("ok")
