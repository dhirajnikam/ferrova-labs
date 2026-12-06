#!/usr/bin/env python3
"""One-off generator for the Teravon Labs static pages (output: public/*.html)."""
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


BRAND = "Teravon"
SITE_URL = "https://dhirajnikam.github.io/ferrova-labs/"  # change when the custom domain is live
# ponytail: until there is a form backend, the static site hands submissions to the visitor's email app.
CONTACT_EMAIL = ""  # e.g. "hello@teravonlabs.com"; empty = form shows the preview notice on github.io
# Real company details. Fill in only what is true; anything left empty is simply not shown.
LEGAL_NAME = ""      # e.g. "Teravon Labs Ltd"
LEGAL_NUMBER = ""    # e.g. "Company no. 12345678" / "KvK 12345678"
LEGAL_ADDRESS = ""   # e.g. "1 Example Street, London, United Kingdom"
PHONE = ""           # e.g. "+44 20 0000 0000"
PILOT_PRICE = ""     # e.g. "Most pilots cost between €15,000 and €30,000."
TEAM = []            # e.g. [("Jane Doe", "Founder, lead engineer", "10 years building data platforms", "https://www.linkedin.com/in/...")]
NAV = [("#services", "Services"), ("#example", "Example"), ("#engage", "Ways to work"), ("#faq", "FAQ")]

# Logo: a T whose orange top bar is the AI layer, standing on three blocks (software, cloud, data).
MARK = '<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><rect x="4" y="4" width="40" height="11" rx="2" fill="#FF5A1F"/><rect x="15.5" y="18" width="17" height="7.5" rx="1.5" fill="currentColor"/><rect x="15.5" y="27.5" width="17" height="7.5" rx="1.5" fill="currentColor"/><rect x="15.5" y="37" width="17" height="7" rx="1.5" fill="currentColor"/></svg>'
WORDMARK = f'<span class="brand-name">{BRAND}<span> Labs</span></span>'

def header(home):
    p = "" if home else "index.html"  # the 404 page links back into the one page
    links = "".join(f'<a href="{p}{h}">{t}</a>' for h, t in NAV)
    cta = f'<a href="{p}#contact" class="btn btn-ink">Start a project</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="{p or '#top'}" aria-label="{BRAND} Labs home">{MARK}{WORDMARK}</a>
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
    ("Document AI", "Invoices, contracts and forms turned into clean data."),
    ("Knowledge assistants", "Answers from your own documents, with sources linked.")],
   gets("A working agent connected to your own tools", "An evaluation on your real requests before launch", "Human review steps where mistakes would matter", "Monitoring, runbook and handover to your team")),
  ("ml", "Machine learning", "Better decisions, sooner",
   "Models trained on your history that forecast demand, score customers and flag risk before it costs you.",
   "Accuracy against your current method",
   [("Forecasting", "Demand, stock, cash flow and staffing."),
    ("Scoring", "Lead, churn and credit scores your team can act on."),
    ("Anomaly detection", "Fraud, faults and unusual activity flagged early.")],
   gets("A baseline of how well you forecast or score today", "A model tested against that baseline on held-out data", "Predictions delivered where your team already works", "Drift monitoring and a retraining schedule")),
  ("compliance", "AI governance & compliance", "AI you can defend",
   "We classify your AI systems by risk and prepare the documentation and tests the EU AI Act and ISO/IEC 42001 expect. We don’t give legal advice: your legal team signs off.",
   "Systems assessed · open risks closed before launch",
   [("AI risk assessment", "Classify each system and map what the rules require."),
    ("Model documentation", "Model cards, data sheets and decision logs auditors can read."),
    ("Bias & safety testing", "Test sets that check fairness, accuracy and misuse.")],
   gets("An inventory of your AI systems and their risk level", "A gap analysis against the frameworks that apply to you", "Model cards, data sheets and decision logs", "Bias and safety tests you can rerun on every release")),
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
   "Secure, observable infrastructure on AWS, Azure or Google Cloud, with the GPU capacity AI workloads need.",
   "Monthly cloud spend · uptime · time to recover",
   [("Cloud migration", "Workloads moved safely, with a rollback plan."),
    ("DevOps & CI/CD", "Automated builds, tests and releases."),
    ("Cost optimisation", "Spend you don’t need found and removed.")],
   gets("Infrastructure defined as code and reviewed", "Monitoring, alerts and tested backups", "A cost review with savings you can act on", "A migration plan with a rollback at every step")),
]
SERVICE_NAMES = {c[0]: c[1] for c in CAPS}

LD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "ProfessionalService", "name": f"{BRAND} Labs", "url": SITE_URL,
    "logo": SITE_URL + "favicon.svg",
    "description": "AI services company: AI agents and generative AI, machine learning, AI governance and compliance, data engineering, software development, and cloud and DevOps.",
    "knowsAbout": [c[1] for c in CAPS], **({"email": CONTACT_EMAIL} if CONTACT_EMAIL else {}),
}) + "</script>"

def page(file, title, desc, body, home=True):
    foot_p = "" if home else "index.html"
    html = f"""<!DOCTYPE html>
<html lang="en" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#EEEBE4">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND} Labs">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}img/hero-dev-2000.webp">
<meta name="twitter:card" content="summary_large_image">
{LD if home else ""}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;1,9..144,300&amp;family=Hanken+Grotesk:wght@400;500;600&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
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
    <a class="brand" href="{foot_p or '#top'}" aria-label="{BRAND} Labs home">{MARK}{WORDMARK}</a>
    <nav aria-label="Footer">{"".join(f'<a href="{foot_p}{h}">{t}</a>' for h, t in NAV)}<a href="{foot_p}#contact">Contact</a></nav>
    <p>© <span id="year">2026</span> {LEGAL_NAME or BRAND + " Labs"}</p>
  </div>
  <div class="wrap foot-legal">
    {" · ".join(x for x in [LEGAL_NUMBER, LEGAL_ADDRESS, f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>' if CONTACT_EMAIL else "", f'<a href="tel:{PHONE.replace(" ", "")}">{PHONE}</a>' if PHONE else "", '<a href="security.html">Security</a>', '<a href="factsheet.html">Fact sheet</a>', '<a href="privacy.html">Privacy</a>'] if x)}
  </div>
</footer>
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
# Illustrative example pilots: (id, tag, title, text, measure, guardrail, you give us, by week 6, service)
EXAMPLES = [
    ("ex-freight", "Freight &amp; logistics", "Delivery notes into invoices", "AI reads delivery notes and proofs of delivery and fills in the invoice lines. A person checks anything it isn’t sure about. The same setup can send customers delivery updates by SMS or WhatsApp.", "Minutes of typing per delivery", "No more invoice errors than today", "A few hundred past dockets (photos or scans are fine) and the invoices made from them", "A working tool on your next real dockets, and the minutes saved, measured", "ai"),
    ("ex-finance", "Finance", "Supplier invoices matched to orders", "AI matches each supplier invoice to its purchase order and flags the ones that don’t add up. Your team approves every payment.", "Invoices processed per person per day", "Every mismatch reviewed by a person", "Read-only access to invoices and purchase orders, or an export of the last few months", "Matching running alongside your team, with its accuracy on your own invoices", "ai"),
    ("ex-fintech", "Fintech", "Payment disputes summarised", "AI reads the dispute, the transaction history and the merchant’s evidence, and drafts a one-page summary for the analyst who decides.", "Minutes per dispute case", "No wrong amounts or dates in a checked sample", "A sample of closed disputes with the analyst’s final decision", "Draft summaries on live cases, and an error check against your analysts", "ai"),
    ("ex-retail", "Restaurants &amp; retail", "Next week’s stock and staff", "A forecast built from your own sales, weather and holidays tells each site how much to order and how many people to roster.", "Food waste and overtime hours", "Forecast beats your current method on held-back weeks", "A sales export from your till or POS for each site, a year or more if you have it", "A weekly forecast per site, and a comparison with how you order today", "ml"),
    ("ex-clinics", "Clinics", "Booking changes and patient questions", "AI drafts replies to booking changes and common questions in your inbox. Staff approve each one, and patient data stays in your systems.", "Staff time per enquiry", "Nothing clinical answered without a person", "Access to the shared inbox, inside your systems, and your booking rules", "Drafted replies your staff approve, and the time saved per enquiry", "ai"),
    ("ex-product", "Software products", "An AI feature inside your app", "We build a feature your users see, such as summaries, search or an assistant, behind a flag, with your engineers reviewing every merge.", "Feature use and task completion against a control group", "Quality score on a fixed test set before each release", "Repository access, a staging environment and one engineer from your side", "The feature live for a share of users, with the test set and the numbers", "ai"),
    ("ex-marketing", "Marketing", "Which spend actually works", "A model of your marketing results across channels, checked against holdout tests, shows which spend drives sales and which only takes credit for it.", "Forecast error on held-out weeks", "Model agrees with your own holdout or lift tests", "Spend and results by channel and week, two years if you have it", "A channel-by-channel view of what each extra pound or dollar returns, and a budget plan to test", "ml"),
    ("ex-knowledge", "Internal knowledge", "Answers from your own documents", "A search assistant answers staff questions from your documents, links its sources and respects who is allowed to see what.", "Share of answers rated correct on a test set", "Every answer cites a document the user can open", "Read access to the documents, and fifty real questions your staff ask", "An assistant your staff can try, scored on those questions", "ai"),
]
also_cards = "".join(
    f'<article id="{i}"><p class="tag">{tag}</p><h3>{t}</h3><p>{d}</p><dl><div><dt>Measure</dt><dd>{m}</dd></div><div><dt>Guardrail</dt><dd>{g}</dd></div><div><dt>You give us</dt><dd>{give}</dd></div><div><dt>By week 6</dt><dd>{wk}</dd></div></dl>'
    f'<a class="link" href="#contact" data-service="{svc}" data-engagement="pilot" data-msg="I’d like a pilot like your example: {t.replace("&amp;", "and")}.">Plan this pilot {ico("arrow", "ico ico-sm")}</a></article>'
    for i, tag, t, d, m, g, give, wk, svc in EXAMPLES)

svc_rows = "".join(
  f'<details class="svc" id="{cid}">'
  f'<summary><span class="n">{i + 1:02}</span><span class="t"><small>{esc(name)}</small><b>{outcome}</b></span>'
  f'<span class="d">{what}</span><span class="pm" aria-hidden="true"></span></summary>'
  f'<div class="svc-body"><div><ul class="uses">' + "".join(f'<li><b>{esc(t)}</b>{d}</li>' for t, d in uses) + '</ul>'
  f'<p class="measure"><span>Impact we measure</span>{measure}</p>{to_contact("Talk to us about this", cid)}</div>{pv}</div></details>'
  for i, (cid, name, outcome, what, measure, uses, pv) in enumerate(CAPS))

svc_opts = "".join(f'<option value="{v}">{esc(t)}</option>' for v, t in [("unsure", "Not sure yet"), *SERVICE_NAMES.items()])
eng_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("pilot", "Pilot"), ("project", "Project"), ("team", "Dedicated team")])

# Team section: rendered only when TEAM holds real people.
team_section = "" if not TEAM else f"""<section class="sec" id="team" aria-labelledby="team-title">
  <div class="wrap">
    <div class="sec-head"><h2 id="team-title">The people <em>you’ll work with.</em></h2></div>
    <ul class="team">{"".join(f'<li><h3>{esc(n)}</h3><p class="tag">{esc(r)}</p><p>{esc(b)}</p>' + (f'<a class="link" href="{esc(u)}" rel="noopener">LinkedIn {ico("up", "ico ico-sm")}</a>' if u else "") + "</li>" for n, r, b, u in TEAM)}</ul>
  </div>
</section>

"""

page("index.html", f"{BRAND} Labs: AI, data, cloud and software engineering",
 f"{BRAND} Labs is an AI services company. We build AI agents, machine learning, data platforms, cloud and software, and get AI ready for compliance, each tied to a measurable business outcome.",
f"""<section class="hero" aria-labelledby="hero-title">
  <div class="wrap">
    <p class="eyebrow">AI services · Data · Cloud · Software</p>
    <div class="hero-grid">
      <h1 id="hero-title">AI that moves <em>your numbers.</em></h1>
      <div class="hero-side">
        <p class="lede">We build AI that takes on real work, like reading invoices, drafting customer replies or forecasting stock. Then we prove it on your own data in a six-week pilot, before you commit to more.</p>
        <div class="actions">{to_contact("Plan a pilot", cls="btn btn-accent")}<a href="#services" class="btn btn-line">Our services</a></div>
      </div>
    </div>
    <nav class="pick" aria-label="What do you want to fix?">
      <p class="pick-h">What do you want to fix? <span>Jump to a worked example</span></p>
      <ul><li><a href="#ex-freight">Stop retyping delivery notes and invoices{ico("arrow", "ico ico-sm")}</a></li><li><a href="#example">Answer customer emails faster{ico("arrow", "ico ico-sm")}</a></li><li><a href="#ex-finance">Match supplier invoices to orders{ico("arrow", "ico ico-sm")}</a></li><li><a href="#ex-retail">Forecast stock and staffing{ico("arrow", "ico ico-sm")}</a></li><li><a href="#ex-clinics">Handle booking changes and patient questions{ico("arrow", "ico ico-sm")}</a></li><li><a href="#ex-fintech">Summarise disputes and case files{ico("arrow", "ico ico-sm")}</a></li><li><a href="#ex-product">Add an AI feature to your own product{ico("arrow", "ico ico-sm")}</a></li><li><a href="#ex-knowledge">Find answers in your own documents{ico("arrow", "ico ico-sm")}</a></li><li><a href="#contact">Something else? Tell us{ico("arrow", "ico ico-sm")}</a></li></ul>
    </nav>
  </div>
</section>

<section class="strip" aria-label="How to start">
  <div class="wrap strip-row">
    <p><b>Start with one six-week pilot.</b> One workflow, one number agreed up front, a fixed price in writing and a go or no-go at the end.</p>
    <div class="strip-links"><a class="link" href="#example">See an example {ico("arrow", "ico ico-sm")}</a><a class="link" href="sample-report.html">Sample report {ico("file", "ico ico-sm")}</a><a class="link" href="factsheet.html">Vendor fact sheet {ico("file", "ico ico-sm")}</a></div>
  </div>
</section>

<section class="sec" id="services" aria-labelledby="services-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("01", "Services")}
      <h2 id="services-title">What we <em>build.</em></h2>
      <p class="lede">Mostly AI, plus the data, cloud and software work it needs to keep running. Open a row for plain detail; the technical list is at the bottom.</p>
    </div>
    <div class="svc-list">{svc_rows}</div>
    <details class="tech">
    <summary>For your technical team: the standards and tools we work with</summary>
    <div class="frameworks">
      <p>Frameworks we work with</p>
      <div>
        <ul><li>EU AI Act</li><li>ISO/IEC 42001</li><li>ISO/IEC 27001</li><li>NIST AI RMF</li><li>GDPR</li><li>OWASP Top 10 for LLMs</li></ul>
        <p class="note-d">We help you meet these standards. We don’t hold certifications against them ourselves yet, and we’ll list any we earn here.</p>
      </div>
    </div>
    <div class="frameworks tools">
      <p>Tools we work with</p>
      <ul><li>Python</li><li>OpenAI · Anthropic · open models</li><li>Azure OpenAI · AWS Bedrock · Vertex AI</li><li>dbt · Airflow</li><li>Snowflake · BigQuery · Databricks</li><li>MLflow</li><li>Kubernetes · Terraform</li><li>AWS · Azure · Google Cloud</li></ul>
    </div>
    </details>
  </div>
</section>

<section class="sec" id="approach" aria-labelledby="approach-title">
  <div class="wrap approach">
    <a class="tall doc" href="sample-report.html" aria-label="Open the sample pilot report">
      <span class="doc-tag">Sample · illustrative, not a client</span>
      <b>Pilot report</b>
      <span class="doc-sub">Support reply drafting · week 6</span>
      <span class="doc-row"><i>Main metric</i><em>Median time to first reply</em></span>
      <span class="doc-row"><i>Baseline (week 1)</i><em>Measured on 3 months of tickets</em></span>
      <span class="doc-row"><i>Guardrails</i><em>Satisfaction · correction rate</em></span>
      <span class="doc-row"><i>Decision</i><em class="go">Go / no-go, with reasons</em></span>
      <span class="doc-open">Read the full sample {ico("arrow", "ico ico-sm")}</span>
    </a>
    <div>
      <div class="sec-head">
        {kicker("02", "Approach")}
        <h2 id="approach-title">Proof <em>before you scale.</em></h2>
        <p class="lede">Every engagement starts small, on one workflow, with a number agreed up front. We’re new, so there are no client logos here. Instead, here is exactly what you get at the end.</p>
      </div>
      <ol class="steps">
        <li><span>1</span><h3>Find</h3><p>We pick one workflow, measure how it performs today and agree the number it has to move.</p></li>
        <li><span>2</span><h3>Prove</h3><p>A working system on your real data, scored against that number. You get a clear go or no-go.</p></li>
        <li><span>3</span><h3>Scale</h3><p>We take it to production on solid data and cloud foundations, and report the impact every month.</p></li>
      </ol>
    </div>
  </div>
  <div class="wrap trust-head"><h3>How we handle your data</h3><a class="link" href="security.html">Security, regulated work and handover in detail {ico("arrow", "ico ico-sm")}</a></div>
  <div class="wrap trust">
    <div>{ico("shield")}<h3>In your environment</h3><p>Systems run in your own cloud account, in the region you choose: the EU, UK, US, Canada, UAE, South Africa, India, Singapore, Japan, Australia or elsewhere, so data stays where your rules require.</p></div>
    <div>{ico("file")}<h3>Paperwork first</h3><p>We sign an NDA and a data processing agreement before we see any of your data.</p></div>
    <div>{ico("check")}<h3>Never used for training</h3><p>Your data is not used to train models for anyone else. We pick model providers with you.</p></div>
    <div>{ico("users")}<h3>People stay in charge</h3><p>Approvals wherever a mistake would matter, and tests on your real cases before every release.</p></div>
  </div>
</section>

<section class="sec" id="example" aria-labelledby="example-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("03", "Worked example")}
      <h2 id="example-title">What a pilot <em>looks like.</em></h2>
      <p class="lede">An illustrative six-week pilot for a customer support team, so you can see exactly what happens and what you get. It’s an example, not a client story.</p>
    </div>
    <div class="ex">
      <ol class="weeks">
        <li><span>Week 1</span><h3>Measure</h3><p>We take three months of past tickets and measure today’s numbers: time to first reply, handling time and cost per ticket. Together we agree the target.</p></li>
        <li><span>Weeks 2–4</span><h3>Build</h3><p>AI drafts replies to your most common questions inside your helpdesk. Agents approve, edit or reject every draft. Nothing goes out without a person.</p></li>
        <li><span>Week 5</span><h3>Score</h3><p>We compare tickets handled with drafts against a held-back set handled the usual way, and review a sample of answers for accuracy and tone.</p></li>
        <li><span>Week 6</span><h3>Decide</h3><p>You get a written report with the numbers and a clear go or no-go against the target from week 1.</p></li>
      </ol>
      <aside class="report" aria-label="Example go or no-go criteria">
        <p class="tag">Example · agreed in week 1</p>
        <h3>Go or no-go criteria</h3>
        <dl>
          <div><dt>Main metric</dt><dd>Median time to first reply</dd></div>
          <div><dt>Target</dt><dd>A third faster than in week 1</dd></div>
          <div><dt>Guardrail</dt><dd>Customer satisfaction no lower than week 1</dd></div>
          <div><dt>Guardrail</dt><dd>Fewer than 2 in 100 sent replies need a correction</dd></div>
          <div><dt>Your data</dt><dd>Stays in your helpdesk and cloud account</dd></div>
          <div><dt>You keep</dt><dd>The code, prompts, test set and report</dd></div>
        </dl>
        {to_contact("Plan a pilot like this", service="ai")}
        <a class="link" href="sample-report.html">See a sample final report {ico("file", "ico ico-sm")}</a>
      </aside>
    </div>
    <div class="also">
      <p>The same six weeks work for other jobs. More examples, all illustrative:</p>
      <div>
        {also_cards}
      </div>
    </div>
  </div>
</section>

<section class="sec alt" id="engage" aria-labelledby="engage-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("04", "Ways to work")}
      <h2 id="engage-title">Start small. <em>Grow when it pays.</em></h2>
    </div>
    <div class="models">
      <article class="model main"><p class="tag">Recommended first step</p><h3>Pilot</h3><p>One AI use case proven on your own data, usually in 4 to 6 weeks. Fixed price, agreed in writing before we start, with a go or no-go at the end.</p>{to_contact("Plan a pilot")}</article>
      <article class="model"><p class="tag">Fixed milestones</p><h3>Project</h3><p>A system taken from specification to launch: AI, data platform, app or cloud migration.</p>{to_contact("Scope a project", engagement="project")}</article>
      <article class="model"><p class="tag">Month to month</p><h3>Dedicated team</h3><p>AI, data, cloud and software engineers working as part of your team.</p>{to_contact("Build a team", engagement="team")}</article>
    </div>
  </div>
</section>

<section class="sec" id="faq" aria-labelledby="faq-title">
  <div class="wrap faq-grid">
    <div class="sec-head">
      {kicker("05", "Questions")}
      <h2 id="faq-title">Straight <em>answers.</em></h2>
    </div>
    <div class="faq-list">
      <details class="faq" open><summary>Who will I work with?<span class="pm" aria-hidden="true"></span></summary><p>The engineers who build your system. The person who replies to your enquiry is one of them, not a salesperson.{" You’ll find who we are just below." if TEAM else ""}</p></details>
      <details class="faq" open><summary>What does a pilot cost?<span class="pm" aria-hidden="true"></span></summary><p>{PILOT_PRICE + " " if PILOT_PRICE else ""}The price depends on three things: how many systems we connect to, how clean your data is, and how much testing the risk calls for. We quote after a first call, and you get a fixed price in writing before any work starts. The first call costs nothing.</p></details>
      <details class="faq" open><summary>Where is our data, and who can see it?<span class="pm" aria-hidden="true"></span></summary><p>In your own cloud account, in any region your cloud provider offers: for example the US, Canada, the EU, the UK, the UAE, South Africa, India, Singapore, Japan or Australia. We work under an NDA and a data processing agreement, only the people on your project get access, and your data is never used to train models.</p></details>
      <details class="faq"><summary>Do you hold certifications like ISO 27001?<span class="pm" aria-hidden="true"></span></summary><p>Not yet. We help clients prepare for ISO/IEC 27001, ISO/IEC 42001 and the EU AI Act, and we’ll list any certification we earn on this page. Meanwhile, our <a href="security.html">security page</a> describes exactly how we work.</p></details>
      <details class="faq"><summary>What if the pilot doesn’t work?<span class="pm" aria-hidden="true"></span></summary><p>You’ll hear it plainly in the week-six report, with the reasons and what would have to change. You keep everything built during the pilot and aren’t committed to anything more.</p></details>
      <details class="faq"><summary>What do we get at the end?<span class="pm" aria-hidden="true"></span></summary><p>Everything, in your own accounts: the code in your repository from day one, the infrastructure defined as code, the test set and the automated checks that run on every change, a runbook, and a walkthrough with your team. No lock-in.</p></details>
      <details class="faq"><summary>What happens to what I type in the form?<span class="pm" aria-hidden="true"></span></summary><p>We use it only to reply to you. It isn’t added to a mailing list or shared with anyone. Our <a href="privacy.html">privacy notice</a> has the details.</p></details>
      <details class="faq"><summary>Can you work with the tools we already have?<span class="pm" aria-hidden="true"></span></summary><p>Usually, yes. We build on your existing cloud, data and business tools rather than asking you to switch.</p></details>
    </div>
  </div>
</section>

{team_section}<section class="sec dark contact" id="contact" aria-labelledby="contact-title">
  {photo("night-office", cls="contact-bg")}
  <div class="wrap contact-grid">
    <div>
      {kicker("06", "Start a project")}
      <h2 id="contact-title">Find your <em>first AI win.</em></h2>
      <p class="lede">Tell us the work you’d like AI to take on, or the number you want to move.</p>
      <ol class="next">
        <li><b>An engineer reads it</b><span>Someone who builds these systems, not a salesperson.</span></li>
        <li><b>We reply within one business day</b><span>With questions, and a time to talk if it’s a fit.</span></li>
        <li><b>You get a pilot proposal</b><span>The metric, the data we need, cost and timeline.</span></li>
      </ol>
    </div>
    <form class="form" id="contact-form" action="/api/contact" method="post" novalidate{f' data-email="{CONTACT_EMAIL}"' if CONTACT_EMAIL else ""}>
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
        <button class="btn btn-accent" type="submit">Send request</button>
        <small>{ico("shield", "ico ico-sm")}We use these details only to reply to you. No mailing lists, never shared. Details in our <a href="privacy.html">privacy notice</a></small>
      </div>
    </form>
  </div>
</section>""")

# ---------- sample pilot report (illustrative) ----------
page("sample-report.html", f"Sample pilot report: {BRAND} Labs", "An illustrative go or no-go report from a six-week AI pilot. Not a client project.",
f"""<section class="sec legal report-page" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Sample · illustrative, not a client project</p>
    <h1 id="page-title">Pilot report: <em>support reply drafting.</em></h1>
    <p class="lede">This is what you receive at the end of a pilot. The company and every number below are invented to show the format. Print it or save it as a PDF to share.</p>
    <h2>1. Summary</h2>
    <p><b>Decision: go.</b> Drafted replies cut the median time to first reply from 6 hours 10 minutes to 3 hours 50 minutes, beating the target of a third faster. Both guardrails held. We recommend extending drafting to two more ticket categories before scaling.</p>
    <h2>2. What we agreed in week 1</h2>
    <table class="rt"><tbody>
      <tr><th>Main metric</th><td>Median time to first reply, working hours</td></tr>
      <tr><th>Baseline</th><td>6 h 10 min, measured on 41,200 tickets from the last three months</td></tr>
      <tr><th>Target</th><td>A third faster: 4 h 07 min or less</td></tr>
      <tr><th>Guardrail 1</th><td>Customer satisfaction no lower than baseline (4.3 / 5)</td></tr>
      <tr><th>Guardrail 2</th><td>Fewer than 2 in 100 sent replies need a correction</td></tr>
    </tbody></table>
    <h2>3. What we built</h2>
    <p>Reply drafting inside the existing helpdesk for the five most common ticket types (order status, returns, delivery changes, refunds, address changes). Agents approve, edit or reject every draft; nothing is sent automatically. Runs in the client’s cloud account; no ticket data leaves it or is used for training.</p>
    <h2>4. Results, weeks 5–6</h2>
    <table class="rt"><thead><tr><th></th><th>Usual way (held-back)</th><th>With drafts</th></tr></thead><tbody>
      <tr><th>Median time to first reply</th><td>6 h 05 min</td><td>3 h 50 min</td></tr>
      <tr><th>Customer satisfaction</th><td>4.3 / 5</td><td>4.4 / 5</td></tr>
      <tr><th>Replies needing correction</th><td>1.4 in 100</td><td>1.1 in 100</td></tr>
      <tr><th>Drafts used as written / edited / rejected</th><td>–</td><td>58 / 31 / 11 in 100</td></tr>
    </tbody></table>
    <h2>5. What didn’t work</h2>
    <p>Refund drafts were rejected 1 in 4 times because the refund policy has unwritten exceptions. We switched drafting off for refunds and listed the rules that need writing down first.</p>
    <h2>6. Cost to run</h2>
    <p>Model and hosting costs averaged a few cents per drafted ticket. The full breakdown is in the appendix of a real report.</p>
    <h2>7. What you keep</h2>
    <p>The code in your repository, the infrastructure as code, the test set of 600 labelled tickets, the automated checks, a runbook and this report.</p>
    <h2>8. Next step</h2>
    <p>Scale to all agents and add delivery-complaint tickets, with monthly reporting against the same metric and guardrails.</p>
    <p class="back"><a class="btn btn-ink" href="index.html#contact">Plan a pilot like this</a></p>
  </div>
</section>""", home=False)

# ---------- security & regulated work ----------
page("security.html", f"Security and regulated work: {BRAND} Labs", "How we access your systems, protect data, test AI and hand everything over. What we do and don't do in regulated sectors.",
f"""<section class="sec legal" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Security · regulated work · handover</p>
    <h1 id="page-title">How we work, <em>in detail.</em></h1>
    <p class="lede">The practices below apply to every pilot and project. We don’t hold certifications such as ISO/IEC 27001 yet; this page is what we commit to instead, and it goes into our contract with you.</p>
    <h2>Where it runs</h2>
    <p>In your own cloud account (AWS, Azure or Google Cloud), in the region you choose. Your data does not leave that account, and it is never used to train models. When a hosted model is needed, we use providers and regions you approve and their no-training, no-retention options where they offer them.</p>
    <h2>How we get access</h2>
    <p>Named people only, through your single sign-on, with the least access the work needs and multi-factor authentication. Access is time-limited, logged in your account, and removed at the end of the engagement. We never copy production data to our own laptops or systems.</p>
    <h2>Secrets and logging</h2>
    <p>Keys and passwords live in your cloud’s secret manager, never in code. Prompts, model outputs and decisions are logged in your account, so you can audit what the system did and why.</p>
    <h2>How we test AI before it goes live</h2>
    <p>We build a test set from your real cases and score every release against it, including a held-back comparison with how the work is done today. We test for wrong answers, bias where it matters, prompt injection and data leaking between users, using the OWASP Top 10 for LLM applications as a checklist. Search assistants only show users documents they are already allowed to see, and cite their sources.</p>
    <h2>Regulated sectors: what we do and don’t do</h2>
    <p>Health, financial services and the public sector come with their own rules, such as UK and EU GDPR special-category data, the UAE PDPL, HIPAA, FCA and MAS expectations, and public procurement and accessibility law. We design systems to the rules you tell us apply, keep people approving every decision that matters, and produce the documentation your compliance team and auditors ask for. We don’t give legal advice, we don’t claim compliance on your behalf, and we tell you plainly when a requirement is outside what we can deliver.</p>
    <p>Examples of what we raise in the first call, so the pilot is designed around them from day one:</p>
    <ul class="rules">
      <li><b>UK lenders and fintechs:</b> FCA Consumer Duty, UK GDPR rules on automated decisions, and model documentation your auditors can follow.</li>
      <li><b>US banks and credit unions:</b> GLBA safeguards, NCUA or bank-regulator expectations, and explainable reasons for any credit decision.</li>
      <li><b>UAE healthcare:</b> the UAE PDPL, health-data rules that generally keep patient data in the country, and DHA requirements in Dubai.</li>
      <li><b>UK clinics:</b> health data as special-category data under UK GDPR, and the NHS Data Security and Protection Toolkit if you do NHS work.</li>
      <li><b>Japan:</b> the APPI, including rules on sending personal data abroad.</li>
      <li><b>Public sector in the EU:</b> public procurement rules, accessibility law (WCAG), public access to records, and EU-only hosting.</li>
    </ul>
    <h2>Handover and no lock-in</h2>
    <p>The code lives in your repository from the first day, the infrastructure is defined as code, and the tests run automatically on every change. You get a runbook and a walkthrough with your team. Everything we build is yours.</p>
    <h2>Paperwork</h2>
    <p>We sign your NDA, or ours, before any conversation about your data, and a data processing agreement before we touch it. Ask for our draft of either at any time.</p>
    <p class="back"><a class="btn btn-ink" href="index.html#contact">Ask us a security question</a></p>
  </div>
</section>""", home=False)

# ---------- vendor fact sheet (one page, printable, for procurement) ----------
_fs_rows = [
    ("Company", LEGAL_NAME or BRAND + " Labs"),
    ("Registration", LEGAL_NUMBER or "Not yet listed on this site"),
    ("Registered address", LEGAL_ADDRESS or "Not yet listed on this site"),
    ("Contact", f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>' if CONTACT_EMAIL else '<a href="index.html#contact">Form on our homepage</a>; an engineer replies within one business day'),
    ("What we do", "AI agents and generative AI, machine learning, AI governance support, data engineering, cloud and DevOps, and custom software"),
    ("How we start", "A 4 to 6 week pilot on one workflow: one number agreed up front, a fixed price in writing, and a go or no-go at the end"),
    ("Pricing", PILOT_PRICE or "Fixed price per pilot, quoted in writing after a free first call"),
    ("Contract types", "Pilot (fixed price) · project (fixed milestones) · dedicated team (month to month)"),
    ("Data location", "Your own cloud account, in the region you choose"),
    ("Data protection", "NDA and data processing agreement signed before we see data; your data is never used to train models"),
    ("Certifications", "None yet. We help clients work towards ISO/IEC 27001, ISO/IEC 42001 and the EU AI Act; we list any we earn"),
    ("References", "None yet: we are a new company. Our samples are labelled illustrative"),
    ("What you keep", "All code, prompts, test sets, infrastructure-as-code, documentation and reports"),
    ("Security detail", '<a href="security.html">security.html</a>'),
]
page("factsheet.html", f"Vendor fact sheet: {BRAND} Labs", f"One page with the facts procurement asks for about {BRAND} Labs: services, pilot terms, data handling, certifications and what you keep.",
f"""<section class="sec legal" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Vendor fact sheet · one page</p>
    <h1 id="page-title">The facts, <em>for your shortlist.</em></h1>
    <p>Everything a procurement checklist usually asks, in one place. Print it or save it as a PDF. Where we don’t have something yet, we say so.</p>
    <table class="fs">{"".join(f"<tr><th scope='row'>{k}</th><td>{v}</td></tr>" for k, v in _fs_rows)}</table>
    <p class="back"><button class="btn btn-ink" type="button" onclick="print()">Print or save as PDF</button> <a class="link" href="index.html#contact">Ask us a question</a></p>
  </div>
</section>""", home=False)

# ---------- privacy ----------
page("privacy.html", f"Privacy: {BRAND} Labs", f"How {BRAND} Labs handles the details you send us.",
f"""<section class="sec legal" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Privacy notice</p>
    <h1 id="page-title">Your details, <em>plainly.</em></h1>
    <h2>Who we are</h2>
    <p>{LEGAL_NAME or BRAND + " Labs"}{", " + LEGAL_ADDRESS if LEGAL_ADDRESS else ""}{" (" + LEGAL_NUMBER + ")" if LEGAL_NUMBER else ""}. {"Contact us about privacy at <a href='mailto:" + CONTACT_EMAIL + "'>" + CONTACT_EMAIL + "</a>." if CONTACT_EMAIL else "Contact us about privacy through the form on our homepage."}</p>
    <h2>What we collect</h2>
    <p>Only what you type into the contact form: your name, work email, company, what you’re interested in and your message.</p>
    <h2>Why</h2>
    <p>To reply to your enquiry and, if you ask us to, to prepare a proposal. We don’t add you to mailing lists, sell your details or share them with anyone else.</p>
    <h2>Cookies and tracking</h2>
    <p>This site sets no cookies and uses no analytics or advertising trackers. Fonts load from Google Fonts, so your browser sends your IP address to Google when the page loads. The site is hosted on GitHub Pages, which may log visits for security.</p>
    <h2>How long we keep it</h2>
    <p>If your enquiry doesn’t turn into work, we delete it within 12 months. You can ask us at any time to see, correct or delete what we hold about you.</p>
    <h2>Client data</h2>
    <p>Data you share with us during a project is covered by the NDA and data processing agreement we sign with you, not by this notice.</p>
  </div>
</section>""", home=False)

# ---------- 404 ----------
page("404.html", f"Page not found: {BRAND} Labs", "This page does not exist.",
f"""<section class="hero lost" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Error 404</p>
    <h1 id="page-title">Lost <em>page.</em></h1>
    <p class="lede">The page you’re looking for doesn’t exist or has moved. Everything now lives on one page.</p>
    <div class="actions"><a class="btn btn-ink" href="index.html">Go to the homepage</a><a class="btn btn-line" href="index.html#contact">Start a project</a></div>
  </div>
</section>""", home=False)

# ---------- llms.txt (llmstxt.org format: a plain summary for AI assistants and crawlers) ----------
llms = f"""# {BRAND} Labs

> {BRAND} Labs is an AI services company. We design, build and run AI agents, generative AI and machine learning systems, together with the data engineering, cloud infrastructure and software development they depend on, and we help clients make AI systems ready for regulation such as the EU AI Act. Every engagement is tied to a business metric agreed at the start.

We sell services, not software products. We recommend starting with a fixed-scope pilot on one workflow that ends in a go or no-go decision, then move to a project or a dedicated team.

## Services

""" + "\n".join(f"- [{name}](index.html#{cid}): {what} Measured by: {measure}." for cid, name, _, what, measure, _u, _p in CAPS) + f"""

## How we work

- [Approach](index.html#approach): measured pilots (find, prove, scale), with safeguards for data, testing and human oversight.
- [Worked example](index.html#example): an illustrative six-week support pilot and its go or no-go criteria.
- [Ways to work](index.html#engage): pilot, project or dedicated team.
- [Questions](index.html#faq): who you work with, pricing, data handling, certifications.

## Contact

- [Start a project](index.html#contact): describe the work you want AI to take on; an engineer replies within one business day.
"""
with open(os.path.join(OUT, "llms.txt"), "w") as f:
    f.write(llms)
print("ok")
