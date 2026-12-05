#!/usr/bin/env python3
"""One-off generator for the Ferrova Labs static pages (output: public/*.html)."""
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

NAV = [("products.html", "Products"), ("services.html", "Services"), ("ai.html", "AI"), ("about.html", "About"), ("contact.html", "Contact")]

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

def header(active):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if h == active else ""}>{t}</a>' for h, t in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="index.html" aria-label="Ferrova Labs home">
      <svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><path d="M17.5 5Q24 4.4 30.5 5Q34 5 34 8.5V13.5L27.6 16.4Q26.2 17 26.2 18.6V29Q26.2 32.5 29.7 33.5L40.5 36.6Q43 37.3 43 39.5V43H5V39.5Q5 37.3 7.5 36.6L18.3 33.5Q21.8 32.5 21.8 29V18.6Q21.8 17 20.4 16.4L14 13.5V8.5Q14 5 17.5 5Z" fill="currentColor"/><path d="M14 8.5Q14 5 17.5 5Q24 4.4 30.5 5Q34 5 34 8.5V8.6H14Z" fill="#FF5A1F"/></svg>
      <span class="brand-name">Ferrova<span> Labs</span></span>
    </a>
    <nav class="nav" aria-label="Main">{links}<a href="contact.html" class="btn">Start a project</a></nav>
    <details class="menu">
      <summary aria-label="Menu">{ico("menu", "ico ico-lg i-open")}{ico("x", "ico ico-lg i-close")}</summary>
      <nav class="menu-panel" aria-label="Mobile"><a href="index.html"{cur if active == "index.html" else ""}>Home</a>{links}<a href="contact.html" class="btn">Start a project</a></nav>
    </details>
  </div>
</header>"""

MARK_FOOT = '<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><path d="M17.5 5Q24 4.4 30.5 5Q34 5 34 8.5V13.5L27.6 16.4Q26.2 17 26.2 18.6V29Q26.2 32.5 29.7 33.5L40.5 36.6Q43 37.3 43 39.5V43H5V39.5Q5 37.3 7.5 36.6L18.3 33.5Q21.8 32.5 21.8 29V18.6Q21.8 17 20.4 16.4L14 13.5V8.5Q14 5 17.5 5Z" fill="currentColor"/><path d="M14 8.5Q14 5 17.5 5Q24 4.4 30.5 5Q34 5 34 8.5V8.6H14Z" fill="#FF5A1F"/></svg>'
FOOTER = f"""<footer class="foot night">
  <div class="wrap">
    <div class="foot-cols">
      <div><p class="foot-brand">{MARK_FOOT}<span>Ferrova<span> Labs</span></span></p><p>A full-service software company. Strategy, design, engineering, AI, cloud, quality and support.</p></div>
      <div><h4>Services</h4><ul><li><a href="services.html#engineering">Engineering</a></li><li><a href="services.html#ai-data">AI &amp; Data</a></li><li><a href="services.html#cloud">Cloud</a></li><li><a href="services.html#quality">Quality</a></li><li><a href="services.html">All services</a></li></ul></div>
      <div><h4>Products</h4><ul><li><a href="salesbot.html">SalesBot</a></li><li><a href="products.html#supportdesk">SupportDesk AI</a></li><li><a href="products.html#docflow">DocFlow</a></li><li><a href="products.html#pulse">Pulse</a></li><li><a href="products.html#fieldops">FieldOps</a></li></ul></div>
      <div><h4>Company</h4><ul><li><a href="index.html">Home</a></li><li><a href="about.html">About</a></li><li><a href="ai.html">AI practice</a></li><li><a href="about.html#process">Process</a></li></ul></div>
      <div><h4>Start</h4><ul><li><a href="contact.html?engagement=pilot">Plan a pilot</a></li><li><a href="contact.html?engagement=project">Scope a project</a></li><li><a href="contact.html?engagement=team">Build a team</a></li><li><a href="contact.html">Contact</a></li></ul></div>
    </div>
    <div class="foot-base"><span>© <span id="year">2026</span> Ferrova Labs</span><span>Software, end to end · Photography via Unsplash</span></div>
  </div>
</footer>
<script src="site.js" defer></script>
</body>
</html>"""

def page(file, title, desc, body, active=None):
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">{'<base href="/">' if file == "404.html" else ""}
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
{header(active or file)}
<main id="main">
{body}
</main>
{FOOTER}"""
    html = html.replace("<em>", "").replace("</em>", "")
    html = re.sub(r'<p class="eyebrow">(?!A full-service|Industries|Error 404)[^<]*</p>\s*', "", html)
    with open(os.path.join(OUT, file), "w") as f:
        f.write(html)

CTA = f"""<section class="cta-band night has-bg" aria-labelledby="cta-title">
  {photo("tracks", cls="bg mono")}
  <div class="wrap">
    <h2 class="big" id="cta-title">Have something to build? <em>Let’s talk.</em></h2>
    <a href="contact.html" class="btn btn-accent">Start a project {ico("up")}</a>
  </div>
</section>"""

# ---------- capability data (shared by home + services) ----------
CAPS = [
  ("strategy", "Strategy", "Clear technical direction before money is spent.", [
    ("Technology strategy", "Choose the right platforms and priorities for the next three years."),
    ("Digital transformation", "Move manual, paper and spreadsheet work into proper systems."),
    ("Architecture reviews", "An outside view of how your systems fit together and where they will break."),
    ("Technical due diligence", "Independent assessment of a product or team before you invest or acquire."),
    ("Roadmaps & estimates", "Phased plans with honest effort and cost ranges.")]),
  ("design", "Design", "Products people understand on first use.", [
    ("Product discovery", "Workshops and research to decide what to build and why."),
    ("UX research", "Interviews and usability tests with your real users."),
    ("UI & design systems", "Consistent, reusable interface components and guidelines."),
    ("Prototyping", "Clickable prototypes to test ideas before engineering starts."),
    ("Accessibility", "Interfaces that work for everyone, aligned with WCAG.")]),
  ("engineering", "Engineering", "Software of every shape, built to last.", [
    ("Web applications", "Portals, dashboards, marketplaces and internal tools."),
    ("iOS & Android apps", "Native and cross-platform mobile apps for customers and teams."),
    ("Desktop software", "Windows, macOS and Linux applications."),
    ("APIs & microservices", "Well-documented services other systems can rely on."),
    ("SaaS platforms", "Multi-tenant products with billing, roles and admin."),
    ("Embedded & IoT", "Firmware, device apps and the cloud services behind them.")]),
  ("ai-data", "AI & Data", "Useful AI on top of clean, trusted data.", [
    ("AI agents", "Assistants that read, decide and act across your systems."),
    ("Generative AI & LLMs", "Chat, search, drafting and summarisation inside your products."),
    ("Machine learning", "Forecasting, scoring and recommendation models."),
    ("Computer vision", "Image and video analysis for inspection and automation."),
    ("Data engineering", "Pipelines and warehouses that keep data clean and current."),
    ("BI & analytics", "Dashboards and reports people actually use.")]),
  ("cloud", "Cloud", "Secure, observable infrastructure that stays up.", [
    ("Cloud migration", "Move workloads to AWS, Azure or Google Cloud safely."),
    ("DevOps & CI/CD", "Automated builds, tests and releases."),
    ("Site reliability", "Monitoring, alerting and incident response."),
    ("Managed hosting", "We run it for you, with clear service levels."),
    ("Cost optimisation", "Find and remove cloud spend you don’t need.")]),
  ("enterprise", "Enterprise", "Connect and modernise the systems you already run.", [
    ("ERP & CRM integration", "Make your core business systems talk to each other."),
    ("Legacy modernisation", "Rebuild or refactor old systems without stopping the business."),
    ("Workflow automation", "Replace repetitive manual steps with reliable automation."),
    ("Systems integration", "APIs, middleware and data sync between any tools."),
    ("E-commerce", "Storefronts, checkout and order management.")]),
  ("quality", "Quality", "Confidence that it works before your users find out.", [
    ("QA & manual testing", "Structured test plans and exploratory testing."),
    ("Test automation", "Unit, integration and end-to-end suites that run on every change."),
    ("Performance testing", "Load and stress tests before launch day."),
    ("Security testing", "Vulnerability scans, reviews and fixes."),
    ("Code audits", "Independent review of quality, risk and maintainability.")]),
  ("support", "Support", "We stay after launch.", [
    ("Maintenance & SLAs", "Updates, patches and fixes on an agreed schedule."),
    ("Application support", "A team that answers when something goes wrong."),
    ("Staff augmentation", "Add engineers, designers or testers to your team."),
    ("Training & handover", "Documentation and training so your team can own it."),
    ("Product rescue", "Take over and stabilise a struggling project.")]),
]
SERVICE_VALUE = {"strategy": "strategy", "design": "design", "engineering": "engineering", "ai-data": "ai", "cloud": "cloud", "enterprise": "enterprise", "quality": "quality", "support": "support"}

CONSOLE = f"""<div class="console" aria-label="Illustrative demo of work we deliver">
  <div class="con-bar">
    <div class="lights" aria-hidden="true"><i></i><i></i><i></i></div>
    <div class="tabs" role="tablist" aria-label="Demo">
      <button class="tab" role="tab" id="t-agent" aria-controls="p-agent" aria-selected="true">{ico("bot", "ico ico-sm")}AI agent</button>
      <button class="tab" role="tab" id="t-doc" aria-controls="p-doc" aria-selected="false" tabindex="-1">{ico("file", "ico ico-sm")}Document AI</button>
      <button class="tab" role="tab" id="t-app" aria-controls="p-app" aria-selected="false" tabindex="-1">{ico("code", "ico ico-sm")}Web &amp; mobile</button>
    </div>
    <span class="con-tag">illustrative demo</span>
  </div>
  <div class="panel" role="tabpanel" id="p-agent" aria-labelledby="t-agent">
    <div class="pane reveal">
      <div class="msg user"><span class="who">Customer</span>Hi — where is my order #48213? It was meant to arrive yesterday.</div>
      <div class="tool">{ico("check", "ico ico-sm")}orders.lookup("48213")</div>
      <div class="tool">{ico("check", "ico ico-sm")}courier.track("JD0148…")</div>
      <div class="msg bot"><span class="who">Support agent · draft</span>Sorry for the wait. Your order left our warehouse on Tuesday and is out for delivery today before 6 pm.</div>
      <div class="approve"><span>Refund policy may apply — needs a person</span><span>awaiting review</span></div>
    </div>
    <div class="pane">
      <div class="pane-h"><span>Run log</span><span>example</span></div>
      <ul class="log">
        <li><span><span class="k">intent</span> order_status</span><span>0.3s</span></li>
        <li><span><span class="k">tool</span> orders.lookup</span><span>0.4s</span></li>
        <li><span><span class="k">tool</span> courier.track</span><span>0.6s</span></li>
        <li><span><span class="k">guard</span> policy check</span><span>0.2s</span></li>
        <li><span><span class="k">route</span> human review</span><span>—</span></li>
      </ul>
    </div>
  </div>
  <div class="panel" role="tabpanel" id="p-doc" aria-labelledby="t-doc" hidden>
    <div class="pane center">
      <div class="doc">
        <div class="doc-h"><b>Invoice</b><span>No. <span class="hlf">INV-2291</span></span></div>
        <div>From <span class="hlf">Northgate Supplies Ltd</span></div>
        <div class="ln" style="width:70%"></div><div class="ln" style="width:55%"></div>
        <table><tbody><tr><td>Consulting hours</td><td>2,400.00</td></tr><tr><td>Hosting, Q3</td><td>780.00</td></tr><tr><td><b>Total due</b></td><td><span class="hlf">3,180.00</span></td></tr></tbody></table>
        <div style="margin-top:10px">Due <span class="hlf">30 Jan</span></div>
      </div>
    </div>
    <div class="pane reveal">
      <div class="pane-h"><span>Extracted fields</span><span>→ finance system</span></div>
      <div class="fields">
        <div class="field-x"><small>Supplier</small><b>Northgate Supplies Ltd</b>{ico("check")}</div>
        <div class="field-x"><small>Invoice no.</small><b class="mono">INV-2291</b>{ico("check")}</div>
        <div class="field-x"><small>Total due</small><b class="mono">3,180.00</b>{ico("check")}</div>
        <div class="field-x"><small>Due date</small><b>30 Jan</b>{ico("check")}</div>
      </div>
    </div>
  </div>
  <div class="panel" role="tabpanel" id="p-app" aria-labelledby="t-app" hidden>
    <div class="pane">
      <div class="browser">
        <div class="browser-bar"><span>portal.yourcompany.com</span></div>
        <div class="app" aria-hidden="true">
          <div class="app-side"><i></i><i></i><i></i><i></i><i></i></div>
          <div class="app-main">
            <div class="kpis"><div class="kpi"><i></i><b></b></div><div class="kpi"><i></i><b></b></div><div class="kpi"><i></i><b></b></div></div>
            <div class="chart"><i style="height:40%"></i><i style="height:55%"></i><i style="height:48%"></i><i style="height:70%"></i><i style="height:86%"></i><i style="height:62%"></i><i style="height:74%"></i></div>
          </div>
        </div>
      </div>
    </div>
    <div class="pane">
      <div class="pane-h"><span>Same backend, native app</span><span>iOS · Android</span></div>
      <div class="phone" aria-hidden="true"><div class="phone-scr"><div class="notch"></div><div class="card-m"><i></i><i></i><i></i></div><div class="card-m"><i></i><i></i></div><div class="card-m"><i></i><i></i><i></i></div><div class="cta-m"></div></div></div>
    </div>
  </div>
</div>"""

MODELS = f"""<div class="models">
  <article class="model">
    <h3>Pilot</h3><p class="tag">Most clients start here</p>
    <p>A short, fixed-scope project that proves one idea — AI or otherwise — on your own data.</p>
    <ul><li>{ico("check", "ico ico-sm")}Working prototype on real inputs</li><li>{ico("check", "ico ico-sm")}Clear go / no-go at the end</li></ul>
    <a class="link" href="contact.html?engagement=pilot">Plan a pilot {ico("up", "ico ico-sm")}</a>
  </article>
  <article class="model">
    <h3>Project build</h3>
    <p>We take a product or system from specification to launch, with a dedicated lead.</p>
    <ul><li>{ico("check", "ico ico-sm")}Fixed milestones and budget</li><li>{ico("check", "ico ico-sm")}Demo at the end of every sprint</li></ul>
    <a class="link" href="contact.html?engagement=project">Scope a project {ico("up", "ico ico-sm")}</a>
  </article>
  <article class="model">
    <h3>Dedicated team</h3>
    <p>Engineers, designers, testers and AI specialists working as part of your team.</p>
    <ul><li>{ico("check", "ico ico-sm")}Scale up or down month to month</li><li>{ico("check", "ico ico-sm")}Your tools, your rituals</li></ul>
    <a class="link" href="contact.html?engagement=team">Build a team {ico("up", "ico ico-sm")}</a>
  </article>
</div>"""

PROCESS = """<ol class="process">
  <li><span class="n" aria-hidden="true"></span><h3>Discover</h3><p>We map the problem, the users and the data, and agree what success looks like.</p></li>
  <li><span class="n" aria-hidden="true"></span><h3>Prototype</h3><p>A working prototype on real inputs, so decisions rest on evidence, not slides.</p></li>
  <li><span class="n" aria-hidden="true"></span><h3>Build &amp; test</h3><p>Production code with automated tests, security reviews and sprint demos.</p></li>
  <li><span class="n" aria-hidden="true"></span><h3>Run</h3><p>We monitor, support and improve what we shipped — or hand it over cleanly.</p></li>
</ol>"""

STANDARDS = """<div class="standards">
  <div><blockquote>Ship working software, early and often.</blockquote><p>You see real progress every sprint, not a status report.</p></div>
  <div><blockquote>Tell the truth about time and cost.</blockquote><p>Estimates you can plan around, and early warning when something changes.</p></div>
  <div><blockquote>Leave every system better than we found it.</blockquote><p>Tests, documentation and clean handover come as standard.</p></div>
</div>"""

INDUSTRIES = """<div class="industries night" aria-label="Industries">
  <div class="wrap">
    <p class="eyebrow" style="margin:0">Industries</p>
    <ul><li>Finance</li><li>Healthcare</li><li>Retail</li><li>Logistics</li><li>Manufacturing</li><li>Energy</li><li>Education</li><li>Public sector</li><li>Media</li><li>Startups</li></ul>
  </div>
</div>"""

PRODUCTS = [
  ("salesbot", "SalesBot", "AI sales assistant", "Turns website visitors into qualified meetings, day and night.", ["Answers product and pricing questions from your own catalogue", "Qualifies leads with your criteria — budget, timing, need", "Books meetings straight into your team’s calendar", "Pushes every conversation and lead to your CRM", "Hands off to a person whenever it should"], "bot"),
  ("supportdesk", "SupportDesk AI", "AI customer support", "Resolves routine support requests and routes the rest.", ["Order status, returns and account questions", "Looks up answers in your systems and help centre", "Drafts replies for agents to approve", "Escalates with full context attached"], "flow"),
  ("docflow", "DocFlow", "Document automation", "Reads invoices, contracts and forms and files the data.", ["Extracts fields from PDFs, scans and email", "Validates against your business rules", "Sends clean data to your ERP or finance system", "Human review queue for anything uncertain"], "file"),
  ("pulse", "Pulse", "Analytics & reporting", "Dashboards your team can question in plain language.", ["Connects to your databases and business tools", "Ready-made and custom dashboards", "Ask questions in plain English", "Scheduled reports by email"], "brain"),
  ("fieldops", "FieldOps", "Field service app", "Scheduling and job management for teams on the move.", ["Job scheduling and dispatch", "Offline checklists, photos and signatures", "iOS and Android apps for technicians", "Live job status for the office"], "code"),
]


# Illustrative product previews (decorative; the products pages describe what each one does)
def chip(text, tone=""): return f'<span class="chip {tone}">{text}</span>'
PREVIEW = {
  "supportdesk": f"""<div class="pv pv-tickets" aria-hidden="true">
    <div class="pv-row"><span><b>#4821</b> Where is my order?</span>{chip("Resolved by AI", "ok")}</div>
    <div class="pv-row"><span><b>#4822</b> Change delivery address</span>{chip("Draft · review", "warn")}</div>
    <div class="pv-row"><span><b>#4823</b> Item arrived damaged</span>{chip("Sent to agent")}</div></div>""",
  "docflow": f"""<div class="pv pv-doc" aria-hidden="true">
    <div class="pv-sheet"><b>Invoice</b><i></i><i style="width:60%"></i><i style="width:75%"></i><i style="width:40%"></i></div>
    <div class="pv-fields"><span>{ico("check", "ico ico-sm")}Supplier</span><span>{ico("check", "ico ico-sm")}Total 3,180.00</span><span>{ico("check", "ico ico-sm")}Due 30 Jan</span></div></div>""",
  "pulse": """<div class="pv pv-chart" aria-hidden="true">
    <div class="pv-ask">Which region grew fastest last month?</div>
    <div class="pv-bars"><i style="height:38%"></i><i style="height:52%"></i><i style="height:46%"></i><i style="height:88%"></i><i style="height:60%"></i><i style="height:66%"></i></div></div>""",
  "fieldops": f"""<div class="pv pv-jobs" aria-hidden="true">
    <div class="pv-row"><span><b>08:30</b> Boiler service · Unit 4</span>{chip("On site", "ok")}</div>
    <div class="pv-row"><span><b>11:00</b> Install · Elm Street</span>{chip("En route", "warn")}</div>
    <div class="pv-row"><span><b>14:15</b> Safety inspection</span>{chip("Scheduled")}</div></div>""",
}
SB_PREVIEW = """<div class="pv pv-sb" aria-hidden="true">
    <div class="pv-msg in">Can it book demos straight into our calendar?</div>
    <div class="pv-msg out">Yes — I can offer your team’s open slots now. Tuesday 10:00 or Wednesday 14:30?</div>
    <div class="pv-slots"><span>Tue 10:00</span><span class="on">Wed 14:30</span></div>
    <div class="pv-lead"><span>Lead · Growth plan</span><span class="hot">Meeting booked</span></div></div>"""

# ---------- index ----------
index_groups = "".join(
  f'<div class="group"><h3><a href="services.html#{cid}">{name}</a></h3><ul>' +
  "".join(f"<li>{t}</li>" for t, _ in items[:5]) + "</ul></div>"
  for i, (cid, name, _, items) in enumerate(CAPS)).replace("&", "&amp;").replace("&amp;amp;", "&amp;")

page("index.html", "Ferrova Labs — Software, end to end",
 "Ferrova Labs is a full-service software company: strategy, design, engineering, AI, cloud, quality and support.",
f"""<section class="hero night" aria-labelledby="hero-title">
  {photo("girders", cls="hero-ph", sizes="(max-width: 900px) 100vw, 64vw", eager=True)}
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="eyebrow">A full-service software company</p>
      <h1 id="hero-title">Every kind of software. <span>And everything in between.</span></h1>
      <p class="lede">Strategy, design, engineering, AI, cloud, testing and long-term support — under one roof. If it runs on a screen, a server or a model, Ferrova Labs plans it, builds it and keeps it running.</p>
      <div class="hero-actions">
        <a href="contact.html" class="btn btn-accent">Start a project {ico("up")}</a>
        <a href="services.html" class="btn btn-ghost">View all services</a>
      </div>
    </div>
    <div class="hero-stack" aria-label="Illustrative examples of software we build">
      <div class="hs hs-chat">
        <div class="hs-top"><span class="sb-avatar">{ico("bot", "ico ico-sm")}</span><div><b>SalesBot</b><small>on your website</small></div><span class="hs-live">Live</span></div>
        <div class="pv-msg in">Do you integrate with our CRM?</div>
        <div class="pv-msg out">Yes — every lead syncs with the full conversation. Shall I book a 20-minute call with the team?</div>
        <div class="pv-lead"><span>Qualified · Growth</span><span class="hot">Meeting booked</span></div>
      </div>
      <div class="hs hs-ship">
        <div class="hs-h"><b>Release 4.2</b><span>production</span></div>
        <ul>
          <li>{ico("check", "ico ico-sm")}<span>1,284 tests passed</span></li>
          <li>{ico("check", "ico ico-sm")}<span>Security scan clean</span></li>
          <li>{ico("check", "ico ico-sm")}<span>Deployed · 2 min ago</span></li>
        </ul>
        <div class="hs-spark"><span>Response time</span><svg viewBox="0 0 120 28" aria-hidden="true"><polyline points="0,20 12,18 24,21 36,14 48,16 60,11 72,13 84,8 96,10 108,6 120,7" fill="none" stroke="currentColor" stroke-width="2"/></svg><b>182 ms</b></div>
      </div>
      <p class="hs-note">Illustrative screens</p>
    </div>
  </div>
</section>

<section class="block what" aria-labelledby="what-title">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="what-title">Advise. Design. Build. Run.</h2>
      <p class="lede">One accountable team for the whole life of your software — so nothing gets lost between the people who plan it, the people who build it and the people who keep it running.</p>
    </div>
    <div class="tiles">
      <a class="tile" href="services.html#strategy"><figure>{photo("station", cls="mono", sizes="(max-width: 620px) 100vw, (max-width: 1060px) 50vw, 25vw")}</figure><h3>Advise</h3><p>Technology strategy, architecture reviews and honest roadmaps.</p><span class="go">Strategy {ico("arrow", "ico ico-sm")}</span></a>
      <a class="tile" href="services.html#design"><figure>{photo("lattice", cls="mono", sizes="(max-width: 620px) 100vw, (max-width: 1060px) 50vw, 25vw")}</figure><h3>Design</h3><p>Research, product design, prototypes and design systems.</p><span class="go">Design {ico("arrow", "ico ico-sm")}</span></a>
      <a class="tile" href="services.html#engineering"><figure>{photo("crane", cls="mono", sizes="(max-width: 620px) 100vw, (max-width: 1060px) 50vw, 25vw")}</figure><h3>Build</h3><p>Web, mobile, desktop, AI, data and integrations.</p><span class="go">Engineering {ico("arrow", "ico ico-sm")}</span></a>
      <a class="tile" href="services.html#cloud"><figure>{photo("datacenter", cls="mono", sizes="(max-width: 620px) 100vw, (max-width: 1060px) 50vw, 25vw")}</figure><h3>Run</h3><p>Cloud, testing, security, maintenance and support.</p><span class="go">Cloud &amp; support {ico("arrow", "ico ico-sm")}</span></a>
    </div>
  </div>
</section>

<section class="lab night" aria-labelledby="lab-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">The lab at work</p><h2 class="big" id="lab-title">Built for the work <em>your business</em> actually does.</h2></div>
      <p class="lede">A look at the kind of systems we deliver — from AI agents that handle customer requests to document pipelines and the apps people use every day.</p>
    </div>
    {CONSOLE}
  </div>
</section>

<section class="block" aria-labelledby="prod-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Products</p><h2 class="big" id="prod-title">Ready-made software, <em>ready this week.</em></h2></div>
      <p class="lede">Alongside custom work, we build and sell our own products — each one set up, connected and supported by the same team.</p>
    </div>
    <div class="prod-grid">
      <a class="prod-card flagship" href="salesbot.html">
        {SB_PREVIEW.replace('<div class="pv-msg in">Can it', '<div class="pv-msg out">Hi! I can answer questions, check if we’re a fit and book a call. What brings you here?</div>\n    <div class="pv-msg in">We’re a 40-person sales team and miss leads after hours.</div>\n    <div class="pv-msg out">That’s exactly what I’m for — I reply in seconds, day or night, and qualify each visitor.</div>\n    <div class="pv-msg in">Can it')}
        <span class="k">{ico("bot", "ico ico-sm")}Flagship · AI sales assistant</span>
        <b>SalesBot</b>
        <span class="d">Turns website visitors into qualified meetings, day and night — and puts every lead in your CRM.</span>
        <span class="go">See SalesBot {ico("up", "ico ico-sm")}</span>
      </a>
      {"".join(f'<a class="prod-card" href="products.html#{pid}">{PREVIEW[pid]}<span class="k">{ico(i, "ico ico-sm")}{kind}</span><b>{name}</b><span class="d">{line}</span><span class="go">Learn more {ico("up", "ico ico-sm")}</span></a>' for pid, name, kind, line, _, i in PRODUCTS[1:])}
    </div>
  </div>
</section>

<section class="block" aria-labelledby="cap-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Services</p><h2 id="cap-title">If it’s software, <em>we do it.</em></h2></div>
      <p class="lede">One accountable partner from the first idea to the tenth release. Bring us a whole product or a single hard problem.</p>
    </div>
    <div class="index">{index_groups}</div>
    <div class="index-foot">
      <p>Don’t see it? <em>We probably do that too.</em></p>
      <a class="link" href="services.html">See every service in detail {ico("up", "ico ico-sm")}</a>
    </div>
  </div>
</section>

<section class="band night has-bg" aria-labelledby="band-title">
  {photo("mist", cls="bg mono")}
  <div class="wrap">
    <h2 id="band-title">The people who plan your software are the people who build it — and keep it running.</h2>
    <a class="link" href="about.html">How we work {ico("up", "ico ico-sm")}</a>
  </div>
</section>

<section class="block" aria-labelledby="ai-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Featured practice</p><h2 class="big" id="ai-title">AI, built on <em>solid engineering.</em></h2></div>
      <p class="lede">We start from one task your team repeats every day, prove AI can do it on your own data, then ship it into the tools people already use.</p>
    </div>
    <div class="feature">
      <article class="f-card dark">
        <div class="k">{ico("bot", "ico ico-sm")}AI services</div>
        <h3>From a single assistant to an AI-run back office.</h3>
        <p>Agents that read, decide and act across your systems, with review steps wherever a mistake would matter.</p>
        <ul>
          <li><span>AI agents &amp; automation</span><span>support · ops · finance</span></li>
          <li><span>Document &amp; knowledge AI</span><span>search · extract · summarise</span></li>
          <li><span>LLM integration</span><span>into your existing product</span></li>
          <li><span>Machine learning</span><span>forecasting · vision · scoring</span></li>
        </ul>
        <a class="link" href="ai.html">Explore the AI practice {ico("up", "ico ico-sm")}</a>
      </article>
      <article class="f-card">
        <div class="k">{ico("brain", "ico ico-sm")}Evaluation first</div>
        <h3>Every answer is checked before it ships.</h3>
        <p>We build test sets from your real cases, measure quality and set cost limits before anything reaches customers.</p>
        <div class="code" aria-hidden="true"><span class="c">// guardrail, not guesswork</span><br><span class="f">const</span> reply = <span class="f">await</span> model.answer(q)<br><span class="f">if</span> (!evals.pass(reply)) <span class="f">return</span> escalate(q)</div>
      </article>
      <article class="f-card">
        <div class="k">{ico("flow", "ico ico-sm")}Human in the loop</div>
        <h3>People stay in charge.</h3>
        <p>Approvals, audit trails and clear hand-offs are designed in from day one.</p>
        <div class="flow" aria-hidden="true"><span>Request</span>{ico("arrow", "ico ico-sm")}<span>AI drafts</span>{ico("arrow", "ico ico-sm")}<span>Person approves</span></div>
      </article>
    </div>
  </div>
</section>

{INDUSTRIES}

<section class="block" aria-labelledby="engage-title">
  <div class="wrap engage">
    <figure class="engage-ph">{photo("foundry", cls="mono", sizes="(max-width: 1060px) 100vw, 40vw")}</figure>
    <div>
      <div class="sec-head">
        <h2 id="engage-title">Three ways <em>to work with us.</em></h2>
        <p class="lede">Pick the shape that fits where you are today. Change it as you grow.</p>
      </div>
      {MODELS.replace('class="models"', 'class="models stack"')}
    </div>
  </div>
</section>

<section class="block" aria-labelledby="std-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">Our standards</p><h2 id="std-title">How we work.</h2></div>
    <a class="link" href="about.html">About the company {ico("up", "ico ico-sm")}</a></div>
    {STANDARDS}
  </div>
</section>

{CTA}""")

# ---------- services ----------
svc_nav = "".join(f'<li><a href="#{cid}">{name.replace("&", "&amp;")}</a></li>' for i, (cid, name, _, _) in enumerate(CAPS))
svc_secs = "".join(
  f'<section class="svc-sec" id="{cid}" aria-labelledby="h-{cid}">'
  f'<h2 id="h-{cid}">{name.replace("&", "&amp;")}</h2><p class="lede">{lede}</p><div class="svc-items">' +
  "".join(f'<div class="svc-item"><h3>{t.replace("&", "&amp;")}</h3><p>{d}</p></div>' for t, d in items) +
  f'</div><a class="link" href="contact.html?service={SERVICE_VALUE[cid]}">Discuss {name.replace("&", "&amp;").lower() if cid != "ai-data" else "AI &amp; data"} {ico("up", "ico ico-sm")}</a></section>'
  for i, (cid, name, lede, items) in enumerate(CAPS))

page("services.html", "Services — Ferrova Labs",
 "Every software service under one roof: strategy, design, engineering, AI and data, cloud, enterprise systems, quality and support.",
f"""<section class="page-hero has-ph" aria-labelledby="page-title">
  <div class="wrap ph-grid">
    <div>
      <p class="crumb"><a href="index.html">Home</a> / Services</p>
      <h1 id="page-title">Every service, <em>one partner.</em></h1>
      <p class="lede">Forty-two services across eight practices. Use one, or let us run the whole thing from strategy to support.</p>
    </div>
    <figure class="ph-frame">{photo("cabinets", cls="mono", sizes="(max-width: 900px) 100vw, 40vw", eager=True)}</figure>
  </div>
</section>
<div class="wrap svc-layout">
  <nav class="svc-nav" aria-label="Practices"><ol>{svc_nav}</ol></nav>
  <div>{svc_secs}</div>
</div>
{CTA}""")

# ---------- AI ----------
page("ai.html", "AI practice — Ferrova Labs",
 "AI agents, document AI, LLM integration and machine learning — built on solid engineering with evaluation and humans in the loop.",
f"""<section class="page-hero night lab" aria-labelledby="page-title" style="padding-bottom:0">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / AI practice</p>
    <div class="sec-head">
      <h1 id="page-title">AI that does <em>real work.</em></h1>
      <p class="lede">Agents, document AI, LLM features and machine learning — designed around one task at a time, tested on your data and shipped with people in control.</p>
    </div>
    {CONSOLE}
  </div>
</section>

<section class="block" aria-labelledby="uses-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">What we build</p><h2 id="uses-title">Where AI <em>earns its keep.</em></h2></div>
      <p class="lede">Common starting points. Most begin as a pilot on a single workflow.</p>
    </div>
    <table class="uses">
      <thead><tr><th scope="col">Service</th><th scope="col">What it does</th><th scope="col">Typical first use</th></tr></thead>
      <tbody>
        <tr><td>AI agents</td><td>Reads requests, looks things up in your systems and drafts or completes the next step.</td><td>Customer support, order and booking queries, internal help desks.</td></tr>
        <tr><td>Document AI</td><td>Searches, summarises and extracts data from PDFs, scans and email.</td><td>Invoices, contracts, claims, onboarding forms.</td></tr>
        <tr><td>LLM integration</td><td>Adds chat, search, drafting or summarisation to a product you already have.</td><td>In-app assistants, smart search, report generation.</td></tr>
        <tr><td>Machine learning</td><td>Predicts, scores and classifies from your historical data.</td><td>Demand forecasting, lead scoring, fraud and anomaly detection.</td></tr>
        <tr><td>Computer vision</td><td>Understands images and video.</td><td>Quality inspection, document capture, safety monitoring.</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section class="block" aria-labelledby="how-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">How we build AI</p><h2 id="how-title">Engineering first, <em>hype last.</em></h2></div></div>
    <div class="feature">
      <article class="f-card dark">
        <div class="k">{ico("shield", "ico ico-sm")}Safe by design</div>
        <h3>Your data stays yours.</h3>
        <p>We design access controls, logging and data handling with your security team, and choose model providers and hosting to fit your rules.</p>
        <ul>
          <li><span>Access control</span><span>least privilege</span></li>
          <li><span>Audit trail</span><span>every action logged</span></li>
          <li><span>Cost limits</span><span>per user · per task</span></li>
        </ul>
        <a class="link" href="contact.html?service=ai&amp;engagement=pilot">Plan an AI pilot {ico("up", "ico ico-sm")}</a>
      </article>
      <article class="f-card">
        <div class="k">{ico("brain", "ico ico-sm")}Evaluation first</div>
        <h3>Measured before it ships.</h3>
        <p>We build test sets from your real cases and track quality on every change, the same way we test any software.</p>
        <div class="code" aria-hidden="true"><span class="c">// guardrail, not guesswork</span><br><span class="f">const</span> reply = <span class="f">await</span> model.answer(q)<br><span class="f">if</span> (!evals.pass(reply)) <span class="f">return</span> escalate(q)</div>
      </article>
      <article class="f-card">
        <div class="k">{ico("flow", "ico ico-sm")}Human in the loop</div>
        <h3>People stay in charge.</h3>
        <p>Approvals and clear hand-offs wherever a mistake would matter.</p>
        <div class="flow" aria-hidden="true"><span>Request</span>{ico("arrow", "ico ico-sm")}<span>AI drafts</span>{ico("arrow", "ico ico-sm")}<span>Person approves</span></div>
      </article>
    </div>
  </div>
</section>
{CTA}""")

# ---------- about ----------
page("about.html", "About — Ferrova Labs",
 "Ferrova Labs is a full-service software company. How we work, our standards and our process.",
f"""<section class="page-hero has-ph" aria-labelledby="page-title">
  <div class="wrap ph-grid">
    <div>
      <p class="crumb"><a href="index.html">Home</a> / About</p>
      <h1 id="page-title">One team. The whole job.</h1>
      <p class="lede">A full-service software company built on one rule: the people who plan your software are the people who build it and keep it running.</p>
    </div>
    <figure class="ph-frame">{photo("foundry", cls="mono", sizes="(max-width: 900px) 100vw, 40vw", eager=True)}</figure>
  </div>
</section>

<section class="block" aria-labelledby="story-title">
  <div class="wrap story">
    <div>
      <p class="eyebrow">The company</p>
      <h2 id="story-title">Fewer vendors. Better software.</h2>
    </div>
    <div class="story-body">
      <p>Ferrova Labs is built on a simple idea: companies shouldn’t need five different vendors to get one piece of software built, tested and kept running. So we put strategists, designers, engineers, testers, AI specialists and support under one roof.</p>
      <p>Technology keeps changing — cloud, mobile, now AI. Our approach doesn’t: understand the problem, show working software early, tell the truth about time and cost, and stay after launch.</p>
      <ul class="facts">
        <li><span>What we do</span><span>Every kind of software</span></li>
        <li><span>How we engage</span><span>Pilot · Project · Team</span></li>
        <li><span>After launch</span><span>Support &amp; maintenance</span></li>
      </ul>
    </div>
  </div>
</section>

<section class="block" aria-labelledby="std-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">Our standards</p><h2 id="std-title">How we work.</h2></div></div>
    {STANDARDS}
  </div>
</section>

<section id="process" class="block night" aria-labelledby="process-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Process</p><h2 id="process-title">A clear method, start to finish.</h2></div>
      <p class="lede">Clear stages, honest estimates and working software at every step — whatever the size of the job.</p>
    </div>
    {PROCESS}
  </div>
</section>

{INDUSTRIES.replace('class="industries night"', 'class="industries night" style="border-top:0"')}

<section class="block" aria-labelledby="engage-title">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">Engagements</p><h2 id="engage-title">Three ways <em>to work with us.</em></h2></div></div>
    {MODELS}
  </div>
</section>
{CTA}""")

# ---------- contact ----------
svc_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("ai", "AI &amp; data"), ("engineering", "Engineering — web, mobile, desktop"), ("design", "Product &amp; design"), ("strategy", "Strategy &amp; advisory"), ("cloud", "Cloud &amp; DevOps"), ("enterprise", "Enterprise systems"), ("quality", "Quality &amp; testing"), ("support", "Support &amp; maintenance")])
prod_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("none", "No — custom work"), ("salesbot", "SalesBot"), ("supportdesk", "SupportDesk AI"), ("docflow", "DocFlow"), ("pulse", "Pulse"), ("fieldops", "FieldOps")])
eng_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("pilot", "Pilot"), ("project", "Project build"), ("team", "Dedicated team")])

page("contact.html", "Start a project — Ferrova Labs",
 "Tell Ferrova Labs what you want to build, fix or automate. A senior engineer replies within one business day.",
f"""<section class="block night" aria-labelledby="page-title" style="padding-top:88px">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / Contact</p>
    <div class="contact-grid">
      <div class="contact-aside">
        <h1 id="page-title" style="font-size:clamp(52px,7vw,112px);line-height:.95;margin-bottom:28px">Let’s build <em>something.</em></h1>
        <p class="lede">Tell us what you want to build, fix or automate — or which product you’d like to see. Here’s what happens next:</p>
        <ol class="next">
          <li><div><b>We read it properly</b><span>A senior engineer reviews your request — not a sales bot.</span></div></li>
          <li><div><b>We reply within one business day</b><span>With questions, and a time to talk if it’s a fit.</span></div></li>
          <li><div><b>You get a first-step proposal</b><span>Scope, rough cost and timeline, sized to your budget.</span></div></li>
        </ol>
        <figure class="ph-frame contact-ph">{photo("forest", cls="mono", sizes="(max-width: 1060px) 100vw, 45vw")}</figure>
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
          <label for="f-service">What do you need?</label>
          <select id="f-service" name="service">{svc_opts}</select>
        </div>
        <div class="field">
          <label for="f-product">Interested in a product?</label>
          <select id="f-product" name="product">{prod_opts}</select>
        </div>
        <div class="field">
          <label for="f-engagement">How would you like to work?</label>
          <select id="f-engagement" name="engagement">{eng_opts}</select>
        </div>
        <div class="field full">
          <label for="f-msg">Tell us about the project <span class="opt">(optional)</span></label>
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

# ---------- products ----------
prod_secs = "".join(
  f'''<section class="svc-sec" id="{pid}" aria-labelledby="h-{pid}"><span class="num">{kind}</span>
  <h2 id="h-{pid}">{name}</h2><p class="lede">{line}</p>
  {PREVIEW.get(pid, SB_PREVIEW).replace('class="pv ', 'class="pv pv-lg ')}
  <div class="svc-items">{"".join(f'<div class="svc-item feat">{ico("check", "ico ico-sm")}<span>{f}</span></div>' for f in feats)}</div>
  <div class="prod-actions"><a class="btn btn-accent" href="contact.html?product={pid}&amp;engagement=unsure">Book a {name} demo {ico("up")}</a>{'<a class="btn btn-ghost" href="salesbot.html">Try the live demo</a>' if pid == "salesbot" else ""}</div></section>'''
  for i, (pid, name, kind, line, feats, _) in enumerate(PRODUCTS))
prod_nav = "".join(f'<li><a href="#{pid}">{name}</a></li>' for i, (pid, name, *_r) in enumerate(PRODUCTS))

page("products.html", "Products — Ferrova Labs",
 "Ferrova Labs products: SalesBot AI sales assistant, SupportDesk AI, DocFlow document automation, Pulse analytics and FieldOps field service.",
f"""<section class="page-hero has-ph" aria-labelledby="page-title">
  <div class="wrap ph-grid">
    <div>
    <p class="crumb"><a href="index.html">Home</a> / Products</p>
    <h1 id="page-title">Software we <em>build and sell.</em></h1>
    <p class="lede">Proven products you can switch on quickly — set up, connected to your systems and supported by our team. Need something they don’t do? <a href="services.html">We’ll build it.</a></p>
    </div>
    <figure class="ph-frame">{photo("code", cls="mono", sizes="(max-width: 900px) 100vw, 40vw", eager=True)}</figure>
  </div>
</section>
<div class="wrap svc-layout">
  <nav class="svc-nav" aria-label="Products"><ol>{prod_nav}</ol></nav>
  <div>{prod_secs}</div>
</div>
{CTA}""")

# ---------- salesbot ----------
page("salesbot.html", "SalesBot — AI sales assistant by Ferrova Labs",
 "SalesBot answers questions, qualifies leads and books meetings on your website around the clock, then sends every lead to your CRM.",
f"""<section class="page-hero night lab" aria-labelledby="page-title" style="padding-bottom:96px">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / <a href="products.html">Products</a> / SalesBot</p>
    <div class="sb-hero">
      <div>
        <h1 id="page-title">Your best salesperson <em>never sleeps.</em></h1>
        <p class="lede" style="margin-top:28px">SalesBot answers questions, qualifies leads and books meetings on your website around the clock — then sends every conversation to your CRM.</p>
        <div class="hero-actions" style="justify-content:flex-start;margin-top:36px">
          <a href="contact.html?product=salesbot&amp;engagement=unsure" class="btn btn-accent">Book a SalesBot demo {ico("up")}</a>
          <a href="#how" class="btn btn-ghost">How it works</a>
        </div>
      </div>

      <div class="sb-demo" id="salesbot-demo" aria-label="SalesBot demo">
        <div class="sb-top"><span class="sb-avatar">{ico("bot", "ico ico-sm")}</span><div><b>SalesBot</b><small>Demo · scripted answers</small></div><button class="sb-reset" type="button" data-reset>Restart</button></div>
        <div class="sb-log" aria-live="polite"></div>
        <div class="sb-choices" role="group" aria-label="Suggested questions"></div>
        <div class="sb-lead" aria-label="Lead captured">
          <div><small>Lead</small><b data-lead="name">—</b></div>
          <div><small>Need</small><b data-lead="need">—</b></div>
          <div><small>Status</small><b data-lead="status">New visitor</b></div>
        </div>
      </div>
    </div>
  </div>
</section>

<section id="how" class="block" aria-labelledby="how-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">How it works</p><h2 id="how-title">Live on your site <em>in days, not months.</em></h2></div>
      <p class="lede">We set SalesBot up with you, train it on your products and connect it to your tools. You approve everything before it talks to a customer.</p>
    </div>
    <ol class="process sb-steps">
      <li><span class="n" aria-hidden="true"></span><h3>Connect</h3><p>Add one line of code to your website, or we do it for you.</p></li>
      <li><span class="n" aria-hidden="true"></span><h3>Teach</h3><p>We load your catalogue, pricing rules, FAQs and qualification questions.</p></li>
      <li><span class="n" aria-hidden="true"></span><h3>Qualify &amp; book</h3><p>It answers, asks the right questions and books meetings with your team.</p></li>
      <li><span class="n" aria-hidden="true"></span><h3>Hand off</h3><p>Every lead and transcript lands in your CRM, ready for follow-up.</p></li>
    </ol>
  </div>
</section>

<section class="block" aria-labelledby="feat-title" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">Features</p><h2 id="feat-title">Everything a sales team <em>wishes it had time for.</em></h2></div></div>
    <div class="svc-items">
      <div class="svc-item"><h3>Answers from your own content</h3><p>Grounded in your catalogue, pricing rules and documents — not the open internet.</p></div>
      <div class="svc-item"><h3>Your qualification rules</h3><p>Budget, timing, company size, need — asked naturally, scored your way.</p></div>
      <div class="svc-item"><h3>Meeting booking</h3><p>Offers real open slots from your team’s calendars and sends invites.</p></div>
      <div class="svc-item"><h3>CRM sync</h3><p>Creates or updates leads with the full conversation attached.</p></div>
      <div class="svc-item"><h3>Human hand-off</h3><p>Passes the chat to a person for big deals, complaints or anything unusual.</p></div>
      <div class="svc-item"><h3>Reporting</h3><p>See questions asked, leads captured and meetings booked each week.</p></div>
    </div>
  </div>
</section>

<section class="block night" aria-labelledby="plans-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Plans</p><h2 id="plans-title">A plan for <em>every size of team.</em></h2></div>
      <p class="lede">Pricing depends on conversation volume and integrations. Book a demo and we’ll quote within a day.</p>
    </div>
    <div class="plans">
      <article class="plan"><span class="num">Starter</span><h3>For small teams</h3><ul><li>{ico("check", "ico ico-sm")}Website chat widget</li><li>{ico("check", "ico ico-sm")}Trained on your catalogue</li><li>{ico("check", "ico ico-sm")}Email lead alerts</li></ul><a class="link" href="contact.html?product=salesbot&amp;engagement=pilot">Ask for a quote {ico("up", "ico ico-sm")}</a></article>
      <article class="plan pick"><span class="num">Growth</span><h3>For growing sales teams</h3><ul><li>{ico("check", "ico ico-sm")}Everything in Starter</li><li>{ico("check", "ico ico-sm")}Calendar booking</li><li>{ico("check", "ico ico-sm")}CRM sync</li><li>{ico("check", "ico ico-sm")}Weekly reporting</li></ul><a class="link" href="contact.html?product=salesbot&amp;engagement=project">Ask for a quote {ico("up", "ico ico-sm")}</a></article>
      <article class="plan"><span class="num">Enterprise</span><h3>For complex sales</h3><ul><li>{ico("check", "ico ico-sm")}Everything in Growth</li><li>{ico("check", "ico ico-sm")}Custom integrations</li><li>{ico("check", "ico ico-sm")}Single sign-on &amp; audit logs</li><li>{ico("check", "ico ico-sm")}Dedicated support</li></ul><a class="link" href="contact.html?product=salesbot&amp;engagement=team">Talk to us {ico("up", "ico ico-sm")}</a></article>
    </div>
  </div>
</section>

<section class="block" aria-labelledby="faq-title">
  <div class="wrap faq-wrap">
    <div><p class="eyebrow">Questions</p><h2 id="faq-title">Before you <em>ask.</em></h2></div>
    <div class="faq">
      <details><summary>Will it make things up?</summary><p>SalesBot answers only from the content you approve. If it doesn’t know, it says so and offers a person.</p></details>
      <details><summary>Does it work with our CRM and calendar?</summary><p>We connect it to the CRM and calendar tools you use during setup. Tell us yours when you book a demo.</p></details>
      <details><summary>How long does setup take?</summary><p>Most of the time goes into gathering your content and rules. We agree a timeline with you in the first call.</p></details>
      <details><summary>Can we customise it?</summary><p>Yes — tone, questions, hand-off rules and branding. Because we’re a software company, we can also build anything it doesn’t do yet.</p></details>
    </div>
  </div>
</section>
{CTA}""")

# ---------- 404 ----------
page("404.html", "Page not found — Ferrova Labs", "This page does not exist.",
f"""<section class="lost" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Error 404</p>
    <h1 id="page-title">Lost <em>page.</em></h1>
    <p class="lede" style="margin-top:28px">The page you’re looking for doesn’t exist or has moved.</p>
    <div class="row"><a class="btn" href="index.html">Go to the homepage</a><a class="btn btn-ghost" href="services.html">Browse services</a><a class="btn btn-ghost" href="contact.html">Contact us</a></div>
  </div>
</section>""", active="")
print("ok")
