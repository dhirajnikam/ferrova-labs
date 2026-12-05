#!/usr/bin/env python3
"""One-off generator for the Teravon Labs static pages (output: public/*.html)."""
import sys, os, re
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
NAV = [("index.html", "Home"), ("services.html", "Services"), ("approach.html", "Approach")]

# Logo: a T whose orange top bar is the AI layer, standing on three blocks (software, cloud, data).
MARK = '<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><rect x="4" y="4" width="40" height="11" rx="2" fill="#FF5A1F"/><rect x="15.5" y="18" width="17" height="7.5" rx="1.5" fill="currentColor"/><rect x="15.5" y="27.5" width="17" height="7.5" rx="1.5" fill="currentColor"/><rect x="15.5" y="37" width="17" height="7" rx="1.5" fill="currentColor"/></svg>'
WORDMARK = f'<span class="brand-name">{BRAND}<span> Labs</span></span>'

def header(active):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if h == active else ""}>{t}</a>' for h, t in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="index.html" aria-label="{BRAND} Labs home">{MARK}{WORDMARK}</a>
    <nav class="nav" aria-label="Main">{links}<a href="contact.html" class="btn">Start a project</a></nav>
    <details class="menu">
      <summary aria-label="Menu">{ico("menu", "ico ico-lg i-open")}{ico("x", "ico ico-lg i-close")}</summary>
      <nav class="menu-panel" aria-label="Mobile">{links}<a href="contact.html" class="btn">Start a project</a></nav>
    </details>
  </div>
</header>"""

def esc(t): return t.replace("&", "&amp;")
def chip(text, tone=""): return f'<span class="chip {tone}">{text}</span>'
def rows(*items): return '<div class="pv" aria-hidden="true">' + "".join(f'<div class="pv-row"><span><b>{k}</b> {t}</span>{chip(c, tone)}</div>' for k, t, c, tone in items) + "</div>"

# ---------- services: id, name, outcome, what it does, what we measure, use cases, preview ----------
CAPS = [
  ("ai", "AI agents & generative AI", "Lower cost to serve",
   "Agents and LLM tools that answer requests, read documents and draft the next step, with people approving what matters.",
   "Cost per resolved request · hours of manual work saved",
   [("AI agents", "Support, operations and back-office requests handled across your systems."),
    ("Document AI", "Invoices, contracts and forms turned into clean data."),
    ("Knowledge assistants", "Answers from your own documents, with sources linked.")],
   rows(("#4821", "Where is my order?", "Resolved by AI", "ok"), ("#4822", "Change delivery address", "Draft · review", "warn"), ("#4823", "Item arrived damaged", "Sent to a person", ""))),
  ("ml", "Machine learning", "Better decisions, sooner",
   "Models trained on your history that forecast demand, score customers and flag risk before it costs you.",
   "Accuracy against your current method",
   [("Forecasting", "Demand, stock, cash flow and staffing."),
    ("Scoring", "Lead, churn and credit scores your team can act on."),
    ("Anomaly detection", "Fraud, faults and unusual activity flagged early.")],
   """<div class="pv pv-chart" aria-hidden="true"><div class="pv-ask">Demand forecast · next 4 weeks</div><div class="pv-bars"><i style="height:42%"></i><i style="height:55%"></i><i style="height:48%"></i><i style="height:63%"></i><i style="height:58%"></i><i class="f" style="height:70%"></i><i class="f" style="height:76%"></i><i class="f" style="height:66%"></i><i class="f" style="height:82%"></i></div></div>"""),
  ("compliance", "AI governance & compliance", "AI you can defend",
   "Risk assessments, documentation and controls that get your AI ready for the EU AI Act, ISO/IEC 42001 and data-protection rules. We work alongside your legal team.",
   "Systems assessed · open risks closed before launch",
   [("AI risk assessment", "Classify each system and map what the rules require."),
    ("Model documentation", "Model cards, data sheets and decision logs auditors can read."),
    ("Bias & safety testing", "Test sets that check fairness, accuracy and misuse.")],
   rows(("EU AI Act", "Risk classification", "Done", "ok"), ("Model card", "Support agent v3", "Approved", "ok"), ("Bias test", "Loan scoring model", "In review", "warn"))),
  ("data", "Data engineering", "Data you can trust",
   "Pipelines, warehouses and MLOps that keep data clean and current, so reports agree and models stay accurate.",
   "Data freshness · failed loads · time to answer",
   [("Pipelines & warehouses", "Reliable, current data from every system."),
    ("Analytics & BI", "Dashboards people actually use."),
    ("MLOps", "Model monitoring, drift checks and retraining.")],
   rows(("06:00", "Nightly data load", "Healthy", "ok"), ("model v7", "Drift check", "Passed", "ok"), ("Sun", "Retrain on new data", "Scheduled", ""))),
  ("software", "Software development", "Products shipped, not stuck",
   "Web and mobile apps, APIs and modernised legacy systems, built with automated tests and released every sprint.",
   "Release frequency · defects reaching users",
   [("Web & mobile apps", "Customer products and internal tools."),
    ("APIs & integrations", "Your systems connected, and AI wired into them."),
    ("Legacy modernisation", "Old systems rebuilt without stopping the business.")],
   rows(("v4.2", "Automated tests", "Passed", "ok"), ("v4.2", "Security scan", "Clean", "ok"), ("v4.2", "Production release", "Deployed", "ok"))),
  ("cloud", "Cloud & DevOps", "Lower bills, fewer outages",
   "Secure, observable infrastructure on AWS, Azure or Google Cloud, with the GPU capacity AI workloads need.",
   "Monthly cloud spend · uptime · time to recover",
   [("Cloud migration", "Workloads moved safely, with a rollback plan."),
    ("DevOps & CI/CD", "Automated builds, tests and releases."),
    ("Cost optimisation", "Spend you don’t need found and removed.")],
   rows(("eu-west", "Autoscaling", "On", "ok"), ("nightly", "Backup restore test", "Verified", "ok"), ("monthly", "Spend review", "Due Fri", "warn"))),
]
SERVICE_NAMES = {c[0]: c[1] for c in CAPS}

FOOTER = f"""<footer class="foot night">
  <div class="wrap">
    <div class="foot-cols">
      <div><p class="foot-brand">{MARK}{WORDMARK}</p><p>AI, data, cloud and software engineering, measured by the impact on your business.</p></div>
      <div><h4>Services</h4><ul>{"".join(f'<li><a href="services.html#{c}">{esc(n)}</a></li>' for c, n in SERVICE_NAMES.items())}</ul></div>
      <div><h4>Company</h4><ul><li><a href="index.html">Home</a></li><li><a href="approach.html">Approach</a></li><li><a href="approach.html#engage">Ways to work</a></li></ul></div>
      <div><h4>Start</h4><ul><li><a href="contact.html?engagement=pilot">Plan a pilot</a></li><li><a href="contact.html?engagement=project">Scope a project</a></li><li><a href="contact.html">Contact</a></li></ul></div>
    </div>
    <div class="foot-base"><span>© <span id="year">2026</span> {BRAND} Labs</span><span>Photography via Unsplash</span></div>
  </div>
</footer>
<script src="site.js" defer></script>
</body>
</html>"""

def page(file, title, desc, body, active=None):
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700;800&amp;family=Geist:wght@400;500;600&amp;family=Geist+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="styles.css">
</head>
<body>
{SPRITE}
{header(active if active is not None else file)}
<main id="main">
{body}
</main>
{FOOTER}"""
    with open(os.path.join(OUT, file), "w") as f:
        f.write(html)

CTA = f"""<section class="cta-band night has-bg" aria-labelledby="cta-title">
  {photo("night-office", cls="bg grade")}
  <div class="wrap">
    <h2 class="big" id="cta-title">Where would AI pay off for you? Let’s find out.</h2>
    <a href="contact.html?engagement=pilot" class="btn btn-accent">Plan a pilot {ico("up")}</a>
  </div>
</section>"""

PILOT = """<ol class="process three">
  <li><h3>1 · Find</h3><p>We pick one workflow, measure how it performs today and agree the number it has to move.</p></li>
  <li><h3>2 · Prove</h3><p>A working system on your real data, scored against that number. You get a clear go or no-go.</p></li>
  <li><h3>3 · Scale</h3><p>We take it to production on solid data and cloud foundations, and report the impact every month.</p></li>
</ol>"""

MODELS = f"""<div class="models">
  <article class="model"><h3>Pilot</h3><p class="tag">Most clients start here</p><p>A fixed-scope project that proves one AI use case on your own data, with a go or no-go at the end.</p><a class="link" href="contact.html?engagement=pilot">Plan a pilot {ico("up", "ico ico-sm")}</a></article>
  <article class="model"><h3>Project</h3><p>A system taken from specification to launch: AI, data platform, app or cloud migration, with fixed milestones.</p><a class="link" href="contact.html?engagement=project">Scope a project {ico("up", "ico ico-sm")}</a></article>
  <article class="model"><h3>Dedicated team</h3><p>AI, data, cloud and software engineers working as part of your team, month to month.</p><a class="link" href="contact.html?engagement=team">Build a team {ico("up", "ico ico-sm")}</a></article>
</div>"""


STACK = """<figure class="stack-fig" aria-label="Diagram: AI built on software, cloud and data, with governance across every layer">
  <div class="stack-layers">
    <div class="layer ai"><span class="lnum">01</span><b>AI</b><span>Agents · generative AI · machine learning</span></div>
    <div class="layer"><span class="lnum">02</span><b>Software</b><span>Apps · APIs · integrations</span></div>
    <div class="layer"><span class="lnum">03</span><b>Cloud</b><span>Infrastructure · DevOps · GPUs</span></div>
    <div class="layer"><span class="lnum">04</span><b>Data</b><span>Pipelines · warehouses · MLOps</span></div>
  </div>
  <div class="stack-rail"><span>Governance &amp; compliance</span></div>
</figure>"""
FRAMEWORKS = """<div class="industries night" aria-label="Frameworks we align to">
  <div class="wrap">
    <p class="eyebrow" style="margin:0">Frameworks we align to</p>
    <ul><li>EU AI Act</li><li>ISO/IEC 42001</li><li>ISO/IEC 27001</li><li>NIST AI RMF</li><li>GDPR</li><li>OWASP Top 10 for LLMs</li></ul>
  </div>
</div>"""

# ---------- index ----------
impact_cards = "".join(
  f'<a class="prod-card" href="services.html#{cid}">{pv}<span class="k">{esc(name)}</span><b>{outcome}</b>'
  f'<span class="d">{what}</span><span class="m">We measure: {measure}</span><span class="go">How it works {ico("arrow", "ico ico-sm")}</span></a>'
  for cid, name, outcome, what, measure, _, pv in CAPS)

page("index.html", f"{BRAND} Labs: AI, data, cloud and software engineering",
 f"{BRAND} Labs is an AI services company. We build AI agents, machine learning, data platforms, cloud and software, and get AI ready for compliance, each tied to a measurable business outcome.",
f"""<section class="hero night" aria-labelledby="hero-title">
  {photo("hero-dev", cls="hero-ph grade", sizes="(max-width: 1060px) 100vw, 64vw", eager=True)}
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="eyebrow">AI services &amp; engineering</p>
      <h1 id="hero-title">AI that moves <span>your numbers.</span></h1>
      <p class="lede">We build AI, and the data, cloud and software it runs on, then prove the impact on your own data. Every project starts with the metric it has to move.</p>
      <div class="hero-actions">
        <a href="contact.html?engagement=pilot" class="btn btn-accent">Plan a pilot {ico("up")}</a>
        <a href="#impact" class="btn btn-ghost">See what we do</a>
      </div>
    </div>
    <div class="hero-stack" aria-label="Illustrative pilot scorecard">
      <div class="hs hs-plan">
        <div class="hs-h"><b>Pilot scorecard</b><span>example</span></div>
        <ol class="plan-steps">
          <li class="done"><span class="dot"></span><b>Metric</b><span>First-reply time on support</span><em>Wk 1</em></li>
          <li class="done"><span class="dot"></span><b>Baseline</b><span>Measured on your real tickets</span><em>Wk 1–2</em></li>
          <li class="now"><span class="dot"></span><b>Target</b><span>Agreed with you before we build</span><em>Wk 2</em></li>
          <li><span class="dot"></span><b>Decision</b><span>Go or no-go on the evidence</span><em>Wk 6</em></li>
        </ol>
      </div>
    </div>
  </div>
</section>

<section class="block" id="impact" aria-labelledby="impact-title">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="impact-title">Six services. One measure: impact.</h2>
      <p class="lede">AI first, with the data, cloud, software and compliance work that makes it last. Each one is tied to a number we track with you.</p>
    </div>
    <div class="impact">{impact_cards}</div>
  </div>
</section>

<section class="block" aria-labelledby="stack-title" style="padding-top:0">
  <div class="wrap stack-sec">
    <div>
      <h2 id="stack-title">AI on solid foundations.</h2>
      <p class="lede">Most AI projects fail on what’s underneath. We build the whole stack, so the system that impresses in a demo still works a year later.</p>
      <p class="lede">Governance runs through every layer, not bolted on at the end.</p>
    </div>
    {STACK}
  </div>
</section>

{FRAMEWORKS}

<section class="block" aria-labelledby="pilot-title">
  <div class="wrap engage">
    <figure class="engage-ph">{photo("ai-data", "Two data specialists discussing model results on a laptop in front of a chalkboard of diagrams", "grade", "(max-width: 1060px) 100vw, 40vw")}</figure>
    <div>
      <div class="sec-head">
        <h2 id="pilot-title">Proof before you scale.</h2>
        <p class="lede">Every engagement starts small, on one workflow, with a number agreed up front.</p>
      </div>
      {PILOT.replace('class="process three"', 'class="process vert"')}
      <p class="more"><a class="link" href="approach.html">Our approach {ico("up", "ico ico-sm")}</a></p>
    </div>
  </div>
</section>

{CTA}""")

# ---------- services ----------
svc_nav = "".join(f'<li><a href="#{cid}">{esc(name)}</a></li>' for cid, name, *_r in CAPS)
svc_secs = "".join(
  f'<section class="svc-sec" id="{cid}" aria-labelledby="h-{cid}"><span class="num">{esc(name)}</span>'
  f'<h2 id="h-{cid}">{outcome}</h2><p class="lede">{what}</p>'
  f'{pv.replace(chr(34) + "pv", chr(34) + "pv pv-lg", 1)}'
  f'<div class="svc-items three">' + "".join(f'<div class="svc-item"><h3>{esc(t)}</h3><p>{d}</p></div>' for t, d in uses) + '</div>'
  f'<p class="measure"><b>Impact we measure</b>{measure}</p>'
  f'<a class="link" href="contact.html?service={cid}&amp;engagement=pilot">Talk to us about this {ico("up", "ico ico-sm")}</a></section>'
  for cid, name, outcome, what, measure, uses, pv in CAPS)

page("services.html", f"Services: {BRAND} Labs",
 "AI agents and generative AI, machine learning, AI governance and compliance, data engineering, software development and cloud, each tied to a measurable outcome.",
f"""<section class="page-hero has-ph" aria-labelledby="page-title">
  <div class="wrap ph-grid">
    <div>
      <p class="crumb"><a href="index.html">Home</a> / Services</p>
      <h1 id="page-title">AI first. Engineering all the way down.</h1>
      <p class="lede">Six services from one team, each judged against a number you already care about.</p>
    </div>
    <figure class="ph-frame">{photo("ai-data", "Two data specialists discussing model results on a laptop in front of a chalkboard of diagrams", "grade", sizes="(max-width: 900px) 100vw, 40vw", eager=True)}</figure>
  </div>
</section>
<div class="wrap svc-layout">
  <nav class="svc-nav" aria-label="Services"><ol>{svc_nav}</ol></nav>
  <div>{svc_secs}</div>
</div>
{FRAMEWORKS}
{CTA}""")

# ---------- approach ----------
page("approach.html", f"Approach: {BRAND} Labs",
 f"How {BRAND} Labs works: measured pilots, trustworthy AI and three ways to engage.",
f"""<section class="page-hero has-ph" aria-labelledby="page-title">
  <div class="wrap ph-grid">
    <div>
      <p class="crumb"><a href="index.html">Home</a> / Approach</p>
      <h1 id="page-title">Measured, safe, and built to last.</h1>
      <p class="lede">We don’t sell AI for its own sake. We pick work where it will pay off, prove it, and run it properly.</p>
    </div>
    <figure class="ph-frame">{photo("whiteboard", "Two people sketching a plan on a whiteboard", "grade", sizes="(max-width: 900px) 100vw, 40vw", eager=True)}</figure>
  </div>
</section>

<section class="block night" aria-labelledby="pilot-title">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="pilot-title">Proof before you scale.</h2>
      <p class="lede">Every engagement starts with the number it has to move.</p>
    </div>
    {PILOT}
  </div>
</section>

<section class="block" aria-labelledby="trust-title">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="trust-title">Built to be trusted.</h2>
      <p class="lede">Impact only counts if the AI is safe to rely on.</p>
    </div>
    <div class="svc-items three">
      <div class="svc-item"><h3>Your data stays yours</h3><p>Access controls, logging and hosting chosen with your security team.</p></div>
      <div class="svc-item"><h3>Tested before it ships</h3><p>Test sets built from your real cases, checked on every change.</p></div>
      <div class="svc-item"><h3>People stay in charge</h3><p>Approvals and hand-offs wherever a mistake would matter.</p></div>
    </div>
  </div>
</section>

<section class="block" id="engage" aria-labelledby="engage-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="engage-title">Three ways to work with us.</h2>
      <p class="lede">Start with a pilot, then grow into a project or a dedicated team.</p>
    </div>
    {MODELS}
  </div>
</section>
{CTA}""")

# ---------- contact ----------
svc_opts = "".join(f'<option value="{v}">{esc(t)}</option>' for v, t in [("unsure", "Not sure yet"), *SERVICE_NAMES.items()])
eng_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("pilot", "Pilot"), ("project", "Project"), ("team", "Dedicated team")])

page("contact.html", f"Start a project: {BRAND} Labs",
 f"Tell {BRAND} Labs where you want AI to make a difference. An engineer replies within one business day.",
f"""<section class="block night" aria-labelledby="page-title" style="padding-top:88px">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / Start a project</p>
    <div class="contact-grid">
      <div class="contact-aside">
        <h1 id="page-title" style="font-size:clamp(52px,7vw,112px);line-height:.95;margin-bottom:28px">Find your first AI win.</h1>
        <p class="lede">Tell us the work you’d like AI to take on, or the number you want to move. Here’s what happens next:</p>
        <ol class="next">
          <li><div><b>An engineer reads it</b><span>Someone who builds these systems, not a salesperson.</span></div></li>
          <li><div><b>We reply within one business day</b><span>With questions, and a time to talk if it’s a fit.</span></div></li>
          <li><div><b>You get a pilot proposal</b><span>The metric, the data we need, cost and timeline.</span></div></li>
        </ol>
      </div>

      <form class="form" id="contact-form" action="/api/contact" method="post" novalidate>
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
          <small class="note">{ico("shield", "ico ico-sm")}Used only to reply to you.</small>
        </div>
      </form>
    </div>
  </div>
</section>""")

# ---------- 404 ----------
page("404.html", f"Page not found: {BRAND} Labs", "This page does not exist.",
f"""<section class="lost" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Error 404</p>
    <h1 id="page-title">Lost page.</h1>
    <p class="lede" style="margin-top:28px">The page you’re looking for doesn’t exist or has moved.</p>
    <div class="row"><a class="btn" href="index.html">Go to the homepage</a><a class="btn btn-ghost" href="services.html">See our services</a><a class="btn btn-ghost" href="contact.html">Start a project</a></div>
  </div>
</section>""", active="")

# ---------- llms.txt (llmstxt.org format: a plain summary for AI assistants and crawlers) ----------
llms = f"""# {BRAND} Labs

> {BRAND} Labs is an AI services company. We design, build and run AI agents, generative AI and machine learning systems, together with the data engineering, cloud infrastructure and software development they depend on, and we help clients make AI systems ready for regulation such as the EU AI Act. Every engagement is tied to a business metric agreed at the start.

We sell services, not software products. Most clients start with a fixed-scope pilot on one workflow that ends in a go or no-go decision, then move to a project or a dedicated team.

## Services

""" + "\n".join(f"- [{name}](services.html#{cid}): {what} Measured by: {measure}." for cid, name, _, what, measure, _u, _p in CAPS) + f"""

## How we work

- [Approach](approach.html): measured pilots (find, prove, scale), safeguards for data, testing and human oversight, and three ways to engage (pilot, project, dedicated team).

## Contact

- [Start a project](contact.html): describe the work you want AI to take on; an engineer replies within one business day.
"""
with open(os.path.join(OUT, "llms.txt"), "w") as f:
    f.write(llms)
print("ok")
