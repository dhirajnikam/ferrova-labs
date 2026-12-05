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


NAV = [("index.html", "Home"), ("solutions.html", "Solutions"), ("salesbot.html", "SalesBot")]

def header(active):
    cur = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{cur if h == active else ""}>{t}</a>' for h, t in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap head-row">
    <a class="brand" href="index.html" aria-label="Ferrova Labs home">
      {MARK}
      <span class="brand-name">Ferrova<span> Labs</span></span>
    </a>
    <nav class="nav" aria-label="Main">{links}<a href="contact.html" class="btn">Start a project</a></nav>
    <details class="menu">
      <summary aria-label="Menu">{ico("menu", "ico ico-lg i-open")}{ico("x", "ico ico-lg i-close")}</summary>
      <nav class="menu-panel" aria-label="Mobile">{links}<a href="contact.html" class="btn">Start a project</a></nav>
    </details>
  </div>
</header>"""

MARK = '<svg class="mark" viewBox="0 0 48 48" aria-hidden="true"><path d="M17.5 5Q24 4.4 30.5 5Q34 5 34 8.5V13.5L27.6 16.4Q26.2 17 26.2 18.6V29Q26.2 32.5 29.7 33.5L40.5 36.6Q43 37.3 43 39.5V43H5V39.5Q5 37.3 7.5 36.6L18.3 33.5Q21.8 32.5 21.8 29V18.6Q21.8 17 20.4 16.4L14 13.5V8.5Q14 5 17.5 5Z" fill="currentColor"/><path d="M14 8.5Q14 5 17.5 5Q24 4.4 30.5 5Q34 5 34 8.5V8.6H14Z" fill="#FF5A1F"/></svg>'

# ---------- the four AI/ML capabilities (shared by home, solutions, footer, contact) ----------
# id, short name, outcome headline, what it does, what we measure, use cases
CAPS = [
  ("agents", "AI agents", "Lower cost to serve",
   "Agents answer routine customer and staff requests, look things up in your systems and draft the rest for your team.",
   "Cost per resolved request · first-reply time",
   [("Customer support", "Order status, returns and account questions, answered in seconds."),
    ("Internal help desks", "IT and HR questions resolved from your own policies."),
    ("Back-office tasks", "Bookings, updates and follow-ups done across your tools.")]),
  ("genai", "Generative AI", "Hours back every week",
   "LLMs read, search, summarise and extract data from documents and email, so people stop retyping.",
   "Hours of manual handling · error rate",
   [("Document processing", "Invoices, contracts, claims and forms into clean data."),
    ("Knowledge search", "Answers from your documents, with the source linked."),
    ("Drafting & summaries", "Reports, replies and briefs drafted for review.")]),
  ("ml", "Machine learning", "Better decisions, sooner",
   "Models trained on your history forecast demand, score leads and flag risk before it costs you.",
   "Forecast accuracy against your current method",
   [("Forecasting", "Demand, stock, cash flow and staffing."),
    ("Scoring", "Lead, churn and credit scoring your team can act on."),
    ("Anomaly & fraud detection", "Unusual transactions and faults flagged early.")]),
  ("data", "Data & MLOps", "AI that keeps working",
   "Clean pipelines, monitoring and retraining, so models stay accurate and costs stay predictable after launch.",
   "Model drift · uptime · cost per prediction",
   [("Data pipelines", "Reliable, current data for every model."),
    ("Monitoring", "Quality, drift and spend tracked on every release."),
    ("Retraining", "Models refreshed on new data, on a schedule.")]),
]
SERVICE_NAMES = {c[0]: c[1] for c in CAPS}

def chip(text, tone=""): return f'<span class="chip {tone}">{text}</span>'
# Illustrative previews of each capability at work (decorative)
PREVIEW = {
  "agents": f"""<div class="pv" aria-hidden="true">
    <div class="pv-row"><span><b>#4821</b> Where is my order?</span>{chip("Resolved by AI", "ok")}</div>
    <div class="pv-row"><span><b>#4822</b> Change delivery address</span>{chip("Draft · review", "warn")}</div>
    <div class="pv-row"><span><b>#4823</b> Item arrived damaged</span>{chip("Sent to a person")}</div></div>""",
  "genai": f"""<div class="pv pv-doc" aria-hidden="true">
    <div class="pv-sheet"><b>Invoice</b><i></i><i style="width:60%"></i><i style="width:75%"></i><i style="width:40%"></i></div>
    <div class="pv-fields"><span>{ico("check", "ico ico-sm")}Supplier</span><span>{ico("check", "ico ico-sm")}Total 3,180.00</span><span>{ico("check", "ico ico-sm")}Due 30 Jan</span></div></div>""",
  "ml": """<div class="pv pv-chart" aria-hidden="true">
    <div class="pv-ask">Demand forecast · next 4 weeks</div>
    <div class="pv-bars"><i style="height:42%"></i><i style="height:55%"></i><i style="height:48%"></i><i style="height:63%"></i><i style="height:58%"></i><i class="f" style="height:70%"></i><i class="f" style="height:76%"></i><i class="f" style="height:66%"></i><i class="f" style="height:82%"></i></div></div>""",
  "data": f"""<div class="pv" aria-hidden="true">
    <div class="pv-row"><span><b>06:00</b> Nightly data load</span>{chip("Healthy", "ok")}</div>
    <div class="pv-row"><span><b>model v7</b> Drift check</span>{chip("Passed", "ok")}</div>
    <div class="pv-row"><span><b>Sun</b> Retrain on new data</span>{chip("Scheduled")}</div></div>""",
}
SB_PREVIEW = """<div class="pv pv-sb" aria-hidden="true">
    <div class="pv-msg out">Hi! I can answer questions, check if we’re a fit and book a call. What brings you here?</div>
    <div class="pv-msg in">We miss leads after hours. Can it book demos straight into our calendar?</div>
    <div class="pv-msg out">Yes — I reply in seconds, day or night. Tuesday 10:00 or Wednesday 14:30?</div>
    <div class="pv-slots"><span>Tue 10:00</span><span class="on">Wed 14:30</span></div>
    <div class="pv-lead"><span>Lead · qualified</span><span class="hot">Meeting booked</span></div></div>"""

FOOTER = f"""<footer class="foot night">
  <div class="wrap">
    <div class="foot-cols">
      <div><p class="foot-brand">{MARK}<span>Ferrova<span> Labs</span></span></p><p>AI and machine learning, measured by the impact on your business.</p></div>
      <div><h4>Solutions</h4><ul>{"".join(f'<li><a href="solutions.html#{c}">{n.replace("&", "&amp;")}</a></li>' for c, n in SERVICE_NAMES.items())}</ul></div>
      <div><h4>Product</h4><ul><li><a href="salesbot.html">SalesBot</a></li><li><a href="salesbot.html#salesbot-demo">Try the demo</a></li></ul></div>
      <div><h4>Start</h4><ul><li><a href="contact.html?engagement=pilot">Plan a pilot</a></li><li><a href="contact.html?engagement=project">Scope a project</a></li><li><a href="contact.html">Contact</a></li></ul></div>
    </div>
    <div class="foot-base"><span>© <span id="year">2026</span> Ferrova Labs</span><span>Photography via Unsplash</span></div>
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
  <li><h3>1 · Find</h3><p>We pick one workflow, measure how it performs today and agree the number AI has to move.</p></li>
  <li><h3>2 · Prove</h3><p>A working model on your real data, scored against that number. You get a clear go or no-go.</p></li>
  <li><h3>3 · Scale</h3><p>We put it into production with monitoring and retraining, and report the impact every month.</p></li>
</ol>"""

# ---------- index ----------
impact_cards = "".join(
  f'<a class="prod-card" href="solutions.html#{cid}">{PREVIEW[cid]}<span class="k">{name.replace("&", "&amp;")}</span><b>{outcome}</b>'
  f'<span class="d">{what}</span><span class="m">We measure: {measure}</span><span class="go">How it works {ico("arrow", "ico ico-sm")}</span></a>'
  for cid, name, outcome, what, measure, _ in CAPS)

page("index.html", "Ferrova Labs — AI and machine learning, measured in impact",
 "Ferrova Labs builds AI agents, generative AI and machine learning that move a number your business cares about: cost, time, revenue or risk.",
f"""<section class="hero night" aria-labelledby="hero-title">
  {photo("hero-dev", cls="hero-ph grade", sizes="(max-width: 1060px) 100vw, 64vw", eager=True)}
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="eyebrow">AI &amp; machine learning</p>
      <h1 id="hero-title">AI that moves <span>your numbers.</span></h1>
      <p class="lede">We find where AI will pay off in your business, prove it on your own data, and run it in production. Every project starts with the metric it has to move.</p>
      <div class="hero-actions">
        <a href="contact.html?engagement=pilot" class="btn btn-accent">Plan a pilot {ico("up")}</a>
        <a href="#impact" class="btn btn-ghost">See where AI pays off</a>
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
      <h2 id="impact-title">Where AI pays off.</h2>
      <p class="lede">Four kinds of impact, each tied to a number we track with you from day one.</p>
    </div>
    <div class="impact">{impact_cards}</div>
  </div>
</section>

<section class="block night" aria-labelledby="pilot-title">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="pilot-title">Proof before you scale.</h2>
      <p class="lede">Every engagement starts small, on one workflow, with a number agreed up front.</p>
    </div>
    {PILOT}
  </div>
</section>

<section class="block" aria-labelledby="prod-title">
  <div class="wrap sb-home">
    <div>
      <h2 id="prod-title">SalesBot: our own AI, at work.</h2>
      <p class="lede">An AI sales assistant that answers questions, qualifies visitors and books meetings on your website, day and night.</p>
      <ul class="ticks">
        <li>{ico("check", "ico ico-sm")}Answers only from content you approve</li>
        <li>{ico("check", "ico ico-sm")}Books meetings into your team’s calendar</li>
        <li>{ico("check", "ico ico-sm")}Sends every lead to your CRM</li>
      </ul>
      <div class="hero-actions"><a class="btn" href="salesbot.html">Try the SalesBot demo {ico("up")}</a></div>
    </div>
    {SB_PREVIEW}
  </div>
</section>

{CTA}""")

# ---------- solutions ----------
sol_nav = "".join(f'<li><a href="#{cid}">{name.replace("&", "&amp;")}</a></li>' for cid, name, *_r in CAPS)
sol_secs = "".join(
  f'<section class="svc-sec" id="{cid}" aria-labelledby="h-{cid}"><span class="num">{name.replace("&", "&amp;")}</span>'
  f'<h2 id="h-{cid}">{outcome}</h2><p class="lede">{what}</p>'
  f'{PREVIEW[cid].replace(chr(34) + "pv", chr(34) + "pv pv-lg", 1)}'
  f'<div class="svc-items">' + "".join(f'<div class="svc-item"><h3>{t.replace("&", "&amp;")}</h3><p>{d}</p></div>' for t, d in uses) + '</div>'
  f'<p class="measure"><b>Impact we measure</b>{measure}</p>'
  f'<a class="link" href="contact.html?service={cid}&amp;engagement=pilot">Plan a pilot {ico("up", "ico ico-sm")}</a></section>'
  for cid, name, outcome, what, measure, uses in CAPS)

page("solutions.html", "AI & ML solutions — Ferrova Labs",
 "AI agents, generative AI, machine learning and MLOps from Ferrova Labs, each tied to a measurable business outcome.",
f"""<section class="page-hero has-ph" aria-labelledby="page-title">
  <div class="wrap ph-grid">
    <div>
      <p class="crumb"><a href="index.html">Home</a> / Solutions</p>
      <h1 id="page-title">Four ways AI moves the needle.</h1>
      <p class="lede">Each starts as a pilot on one workflow, judged against a number you already care about.</p>
    </div>
    <figure class="ph-frame">{photo("ai-data", "Two data specialists discussing model results on a laptop in front of a chalkboard of diagrams", "grade", sizes="(max-width: 900px) 100vw, 40vw", eager=True)}</figure>
  </div>
</section>
<div class="wrap svc-layout">
  <nav class="svc-nav" aria-label="Solutions"><ol>{sol_nav}</ol></nav>
  <div>{sol_secs}</div>
</div>

<section class="block night" aria-labelledby="trust-title">
  <div class="wrap">
    <div class="sec-head split">
      <h2 id="trust-title">Built to be trusted.</h2>
      <p class="lede">Impact only counts if the AI is safe to rely on.</p>
    </div>
    <ol class="process three">
      <li><h3>Your data stays yours</h3><p>Access controls, logging and hosting chosen with your security team.</p></li>
      <li><h3>Tested before it ships</h3><p>Test sets built from your real cases, checked on every change.</p></li>
      <li><h3>People stay in charge</h3><p>Approvals and hand-offs wherever a mistake would matter.</p></li>
    </ol>
  </div>
</section>
{CTA}""")

# ---------- contact ----------
svc_opts = "".join(f'<option value="{v}">{t.replace("&", "&amp;")}</option>' for v, t in [("unsure", "Not sure yet"), *SERVICE_NAMES.items()])
prod_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("none", "No, custom work"), ("salesbot", "SalesBot")])
eng_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("pilot", "Pilot"), ("project", "Project build"), ("team", "Dedicated team")])

page("contact.html", "Start a project — Ferrova Labs",
 "Tell Ferrova Labs where you want AI to make a difference. An AI engineer replies within one business day.",
f"""<section class="block night" aria-labelledby="page-title" style="padding-top:88px">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / Start a project</p>
    <div class="contact-grid">
      <div class="contact-aside">
        <h1 id="page-title" style="font-size:clamp(52px,7vw,112px);line-height:.95;margin-bottom:28px">Find your first AI win.</h1>
        <p class="lede">Tell us the work you’d like AI to take on, or the number you want to move. Here’s what happens next:</p>
        <ol class="next">
          <li><div><b>An AI engineer reads it</b><span>Someone who builds these systems, not a salesperson.</span></div></li>
          <li><div><b>We reply within one business day</b><span>With questions, and a time to talk if it’s a fit.</span></div></li>
          <li><div><b>You get a pilot proposal</b><span>The metric, the data we need, cost and timeline.</span></div></li>
        </ol>
        <figure class="ph-frame contact-ph">{photo("whiteboard", "Two people sketching a plan on a whiteboard", "grade", sizes="(max-width: 1060px) 100vw, 45vw")}</figure>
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
        <div class="field">
          <label for="f-product">Interested in SalesBot?</label>
          <select id="f-product" name="product">{prod_opts}</select>
        </div>
        <div class="field">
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

# ---------- salesbot ----------
page("salesbot.html", "SalesBot — AI sales assistant by Ferrova Labs",
 "SalesBot answers questions, qualifies leads and books meetings on your website around the clock, then sends every lead to your CRM.",
f"""<section class="page-hero night lab" aria-labelledby="page-title" style="padding-bottom:96px">
  <div class="wrap">
    <p class="crumb"><a href="index.html">Home</a> / SalesBot</p>
    <div class="sb-hero">
      <div>
        <h1 id="page-title">Your best salesperson never sleeps.</h1>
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
      <div><h2 id="how-title">Live on your site in days, not months.</h2></div>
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
    <div class="sec-head"><div><h2 id="feat-title">Everything a sales team wishes it had time for.</h2></div></div>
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
      <div><h2 id="plans-title">A plan for every size of team.</h2></div>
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
    <div><h2 id="faq-title">Before you ask.</h2></div>
    <div class="faq">
      <details><summary>Will it make things up?</summary><p>SalesBot answers only from the content you approve. If it doesn’t know, it says so and offers a person.</p></details>
      <details><summary>Does it work with our CRM and calendar?</summary><p>We connect it to the CRM and calendar tools you use during setup. Tell us yours when you book a demo.</p></details>
      <details><summary>How long does setup take?</summary><p>Most of the time goes into gathering your content and rules. We agree a timeline with you in the first call.</p></details>
      <details><summary>Can we customise it?</summary><p>Yes — tone, questions, hand-off rules and branding. And because we build AI for a living, we can add anything it doesn’t do yet.</p></details>
    </div>
  </div>
</section>
{CTA}""")

# ---------- 404 ----------
page("404.html", "Page not found — Ferrova Labs", "This page does not exist.",
f"""<section class="lost" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Error 404</p>
    <h1 id="page-title">Lost page.</h1>
    <p class="lede" style="margin-top:28px">The page you’re looking for doesn’t exist or has moved.</p>
    <div class="row"><a class="btn" href="index.html">Go to the homepage</a><a class="btn btn-ghost" href="solutions.html">See our solutions</a><a class="btn btn-ghost" href="contact.html">Start a project</a></div>
  </div>
</section>""", active="")
print("ok")
