#!/usr/bin/env python3
"""One-off generator for the Samadhan AI static pages (output: public/*.html)."""
import urllib.parse, html as html_lib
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
  <symbol id="i-trash" viewBox="0 0 24 24"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></symbol>
  <symbol id="i-bot" viewBox="0 0 24 24"><path d="M12 8V4H8"/><rect width="16" height="12" x="4" y="8" rx="2"/><path d="M2 14h2"/><path d="M20 14h2"/><path d="M15 13v2"/><path d="M9 13v2"/></symbol>
  <symbol id="i-code" viewBox="0 0 24 24"><path d="m18 16 4-4-4-4"/><path d="m6 8-4 4 4 4"/><path d="m14.5 4-5 16"/></symbol>
  <symbol id="i-flow" viewBox="0 0 24 24"><rect width="8" height="8" x="3" y="3" rx="2"/><path d="M7 11v4a2 2 0 0 0 2 2h4"/><rect width="8" height="8" x="13" y="13" rx="2"/></symbol>
  <symbol id="i-brain" viewBox="0 0 24 24"><path d="M12 13h4"/><path d="M12 18h6a2 2 0 0 1 2 2v1"/><path d="M12 8h8"/><path d="M12 9a4.17 4.17 0 0 1-3 4"/><path d="M16 8V5a2 2 0 0 1 2-2"/><path d="M6 18a4 4 0 0 1-2-7.465"/><path d="M6.004 5.125a4 4 0 0 0-2.526 5.77"/><path d="M6.294 6.294A3 3 0 1 1 12 5v13a4 4 0 1 1-7.967-.518"/><circle cx="16" cy="13" r=".5" fill="currentColor"/><circle cx="18" cy="3" r=".5" fill="currentColor"/><circle cx="20" cy="21" r=".5" fill="currentColor"/><circle cx="20" cy="8" r=".5" fill="currentColor"/></symbol>
  <symbol id="i-users" viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></symbol>
</svg>"""


def ico(name, cls="ico"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'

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
# The contact form is off until a form service is set up: the contact section shows an email card, and the readiness check
# emails its result. True brings the form (and its tests) back.
CONTACT_FORM = False
MAILTO = f"mailto:{CONTACT_EMAIL}?subject=" + "Project%20enquiry"
NAV = [("#services", "Services"), ("#pilots", "Pilots"), ("#check", "Readiness check"), ("#industries", "Industries"), ("#security", "Security"), ("#faq", "FAQ")]
FOOT_NAV = NAV[:5] + [("#approach", "Approach"), ("#engage", "Ways to work"), ("#faq", "FAQ")]
CTA = "Get a pilot proposal"

# Logo. Three concepts behind one switch; LOGO picks the one the whole site, the icons and the social card use.
#  "joined": an S made of two identical pieces put together, ivory and saffron, on an indigo tile. Samadhan comes from
#            sam + ā + dhā, "to put together": the mark is the name. Point-symmetric, so it sits square at any size.
#  "bindu":  one heavy S whose top bar ends in a saffron dot, the bindu, the point where the problem resolves.
#  "trace":  the S as a circuit trace, from an open ring (the problem) to a solid saffron dot (solved): AI engineering
#            that runs from a question to an answer. The default since 2026-12-13.
LOGO = "trace"
LOGOS = ("trace", "joined", "bindu")
INK_HEX, IVORY_HEX, SAFFRON_HEX = "#1A1F4B", "#F7F1E6", "#F28C1E"
def logo_paths(name=LOGO, top=IVORY_HEX, bottom=SAFFRON_HEX, small=False):
    """The mark's strokes on a 48-unit grid, without the tile."""
    if name == "trace":
        # At favicon size the ring's hole closes into a smudge, so there the ring is a solid end cap.
        ring = f'<circle cx="35.5" cy="11" r="4.6" fill="{top}"/>' if small else f'<circle cx="35.5" cy="11" r="3.6" fill="none" stroke="{top}" stroke-width="3"/>'
        return (f'<path d="M31.5 11H17.5L13 15.5V19.5L17.5 24H30.5L35 28.5V32.5L30.5 37H18" fill="none" stroke="{top}" stroke-width="5" stroke-linejoin="round"/>'
                + ring + f'<circle cx="13.5" cy="37" r="5" fill="{bottom}"/>')
    if name == "joined":
        return (f'<path d="M36 10H18a7 7 0 0 0 0 14h5.4" fill="none" stroke="{top}" stroke-width="7.5"/>'
                f'<path d="M24.6 24h5.4a7 7 0 0 1 0 14H12" fill="none" stroke="{bottom}" stroke-width="7.5"/>')
    return (f'<path d="M33 10H18a7 7 0 0 0 0 14h12a7 7 0 0 1 0 14H11" fill="none" stroke="{top}" stroke-width="7.5"/>'
            f'<circle cx="38.6" cy="10" r="4.2" fill="{bottom}"/>')
def logo_svg(name=LOGO, rx=11, size=None, tile=INK_HEX, **kw):
    """Standalone SVG: the mark on its tile. rx=0 gives a full-bleed square for app icons, which the OS rounds itself."""
    dims = f' width="{size}" height="{size}"' if size else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"{dims}><rect width="48" height="48" rx="{rx}" fill="{tile}"/>{logo_paths(name, **kw)}</svg>'
MARK = logo_svg().replace('<svg xmlns="http://www.w3.org/2000/svg"', '<svg class="mark" aria-hidden="true"')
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
   gets("Infrastructure defined as code and reviewed", "Monitoring, tested backups, and log retention set up to CERT-In rules", "A cost review with savings you can act on", "A migration plan with a rollback at every step")),
]
SERVICE_NAMES = {c[0]: c[1] for c in CAPS}

LD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org", "@type": "ProfessionalService", "name": f"{BRAND} AI", "url": SITE_URL,
    "logo": SITE_URL + "icon-512.png", "image": SITE_URL + "og.png",
    "slogan": "Your problem. Our samadhan.", "description": "AI services agency from India: AI agents and generative AI, machine learning, AI governance and compliance, data engineering, software development, and cloud and DevOps.",
    "knowsAbout": [c[1] for c in CAPS], **({"email": CONTACT_EMAIL} if CONTACT_EMAIL else {}), **({"sameAs": [u for _n, u in SOCIAL]} if SOCIAL else {}), "areaServed": "IN", "address": {"@type": "PostalAddress", "addressCountry": "IN"},
}) + "</script>"

# Hero trust line: every item restates a commitment already made elsewhere on the page.

# ---------- industries: name, service to prefill, starting points (capabilities, not client claims) ----------
INDUSTRIES = [
  ("Banking, NBFC & insurance", "ai", ["KYC and loan documents read and checked", "Fraud and unusual activity flagged early", "AI controls mapped to RBI’s FREE-AI framework"]),
  ("Manufacturing", "ml", ["Demand and inventory forecasts by plant and SKU", "Maintenance predicted from machine data", "Quality checks from line-camera images"]),
  ("Retail & D2C", "ai", ["Support agents on chat, email and WhatsApp, in Indian languages", "Store and SKU demand forecasting", "Product listings written and checked at scale"]),
  ("Healthcare & diagnostics", "ai", ["Claims and TPA paperwork turned into clean data", "Patient questions answered from approved content", "Health data handled under the DPDP Act"]),
  ("Logistics & supply chain", "ml", ["Invoices, e-way bills and delivery proofs read into your ERP", "Arrival-time and volume forecasts", "Exceptions flagged before customers call"]),
  ("SaaS & startups", "software", ["LLM features built into your product", "Evaluations and guardrails before launch", "Cloud and GPU spend kept in check"]),
]

# ---------- starter pilots: id, name, service, what it takes on, you bring, you get, the number it moves ----------
# Pre-scoped starting points, adapted to each client. Services, not products: no durations or prices until a proposal.
PILOTS = [
  ("docs", "Document AI pilot", "ai", "Invoices, GST bills, KYC files or claims read into clean data and checked against your rules.",
   "A few hundred real documents and the fields your team keys in today", "Extraction with a confidence score on every field, a review queue for the unsure ones, export to your ERP or sheet", "Minutes of manual entry per document · error rate"),
  ("support", "Support agent pilot", "ai", "Common customer questions answered on chat, email or WhatsApp, in English and Indian languages, with the rest handed to your team.",
   "Past tickets or chats and your help content", "An agent on one channel, tested on your real tickets, with clear hand-off rules", "First-reply time · share resolved without a person"),
  ("knowledge", "Knowledge assistant pilot", "ai", "Staff ask in plain words and get answers from your policies, manuals and SOPs, with the source linked.",
   "The documents people search today, and the questions they ask", "A private assistant with access rules, a source on every answer and an accuracy test", "Time to find an answer · questions sent to experts"),
  ("forecast", "Forecasting pilot", "ml", "Demand, stock, cash or volume forecast from your own history, by product, store or plant.",
   "Two or more years of sales, stock or volume history", "A forecast scored against your current method on months it never saw, in a sheet or dashboard", "Forecast error against today · stock-outs and excess stock"),
  ("foundations", "Data foundations sprint", "data", "The data one use case needs, brought into one tested place with one agreed definition for each number.",
   "Access to the systems involved and one person who knows them", "Pipelines with tests and alerts, a data quality report, and a list of what the pilot can rely on", "Data freshness · failed loads"),
  ("governance", "AI governance check", "compliance", "Your AI systems listed and mapped to the DPDP Act, MeitY’s guidelines and your sector regulator’s rules.",
   "A list of the AI tools in use and who owns each", "A risk register, a gap analysis and the documents that close the top gaps", "Systems assessed · open risks closed"),
]

# ---------- tools we build with: named as tools, never as partners ----------
TOOLS = [
  ("Models", ["OpenAI GPT", "Anthropic Claude", "Google Gemini", "Meta Llama", "Open models on your own servers"]),
  ("AI frameworks", ["LangGraph", "LlamaIndex", "PyTorch", "scikit-learn", "Hugging Face"]),
  ("Data", ["PostgreSQL + pgvector", "Snowflake", "Databricks", "BigQuery", "dbt", "Airflow"]),
  ("Cloud & delivery", ["AWS", "Microsoft Azure", "Google Cloud", "Docker", "Kubernetes", "Terraform"]),
]

# ---------- promises the owner has not confirmed yet ----------
# Each line below is a commitment to clients. They stay off the page, the FAQ and llms.txt until the owner confirms them:
# set PROMISES_CONFIRMED = True (after checking each line against your contracts) and rebuild.
PROMISES_CONFIRMED = True
UNCONFIRMED = []
def promise(item, text):
    """Keep an unconfirmed promise out of the built site, and list it so the build says what is waiting."""
    if PROMISES_CONFIRMED: return item
    UNCONFIRMED.append(text); return None

# How fast we reply is a promise too: the hero, the contact steps, llms.txt and the success message all use REPLY.
REPLY_FAST = promise(True, "Reply time: an engineer replies within one business day (IST)")
PROOF = [x for x in [promise("Fixed scope, agreed before we start", "Hero: fixed scope, agreed before we start"),
         "Go or no-go on your own numbers",
         promise("Data hosted in India when it must stay here", "Hero: data hosted in India when it must stay here"),
         "An engineer replies within one business day" if REPLY_FAST else "An engineer reads every request"] if x]

# ---------- security: how client data is handled ----------
SECURITY = [x for x in [
  ("shield", "Your cloud, or India", "We work inside your own cloud account. When data must stay in India, we host it in Indian regions such as Mumbai or Hyderabad."),
  ("users", "Your security team decides", "Access controls, logging and hosting are chosen with your security team before any data moves."),
  promise(("check", "Logged and tested", "Access is logged, and every change runs the test set built from your real cases before it ships."), "Security: access logged, every change tested before it ships"),
  promise(("users", "Named people only", "Only the people on your project get access, each with their own login, removed when the engagement ends."), "Security: named people only, access removed at the end"),
  promise(("brain", "Not used to train models", "We do not use your data to train models for anyone else. The model APIs we pick have terms that do not train on it."), "Security: data not used to train models"),
  promise(("file", "Less personal data", "We mask or leave out personal data that a use case does not need, and map the rest under the DPDP Act."), "Security: personal data masked or left out"),
  promise(("trash", "Deleted at the end", "When the work is handed over, the copies of your data we hold are deleted, and we confirm it in writing."), "Security: data deleted at handover, confirmed in writing"),
] if x]

# ---------- FAQ: the questions a buyer asks before sending the form ----------
FAQ = [
  ("How much does a pilot cost?", "It depends on the workflow and the data involved, so we don’t publish a rate card. You get a written proposal with the scope, cost and timeline to agree before any work starts" + (", and nothing beyond it is billed without your approval" if promise(1, "FAQ: nothing beyond the proposal is billed without approval") else "") + "."),
  ("How long does it take?", "A pilot covers one workflow, so it is measured in weeks, not quarters. Your proposal fixes the exact dates before work starts."),
  ("Do we need clean data, or a lot of it?", "No. We start with the data you have and measure its quality in the first weeks. If it isn’t good enough, you learn that early, along with what it would take to fix."),
  ("Where does our data go?", "Where your security team agrees. We can work in your own cloud account or in Indian regions such as Mumbai or Hyderabad, and the access rules are set with your security team." + (" We sign your NDA before you share any data." if promise(1, "FAQ: we sign your NDA before you share data") else "")),  # OWNER: confirm before setting PROMISES_CONFIRMED
  promise(("Who owns what you build?", "You do. The code, models trained on your data, prompts and documentation are handed over to your team at the end of the engagement."), "FAQ: you own the code, models, prompts and documentation"),  # OWNER: confirm before setting PROMISES_CONFIRMED
  ("What if the pilot misses the number?", "Then you get a clear no-go, with the reasons and what would have to change, before you spend on a full build. That is why we start small."),
  ("Do you work with startups and smaller teams?", "Yes. A pilot on one workflow suits a ten-person startup as well as an enterprise team."),
  ("Which languages can the AI work in?", "English, Hindi, Marathi, Tamil and other Indian languages, for chat, documents and search."),
]
FAQ = [x for x in FAQ if x]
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
<link rel="stylesheet" href="fonts.css">
{f'<link rel="canonical" href="{SITE_URL}">' if home else '<meta name="robots" content="noindex">'}
<link rel="icon" href="favicon.ico?v=4" sizes="48x48">
<link rel="icon" href="favicon.svg?v=4" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png?v=4">
<link rel="manifest" href="site.webmanifest?v=4">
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
    <nav aria-label="Footer">{"".join(f'<a href="{foot_p}{h}">{t}</a>' for h, t in FOOT_NAV)}<a href="{foot_p}#about">About</a><a href="{foot_p}#contact">Contact</a></nav>
    {social_links("social")}
    <p><a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> · © <span id="year">2026</span> {BRAND} AI, India · <span lang="hi">समाधान</span> means solution · <a href="privacy.html">Privacy</a> · <a href="brand.html">Brand</a></p>
  </div>
</footer>
{f'<a class="mcta btn btn-accent away" href="#check-app">Check your AI readiness {ico("arrow", "ico ico-sm")}</a>' if home else ""}
<script src="site.js" defer></script>
{'<script type="module" src="check.js"></script>' if home else ""}
</body>
</html>"""
    if not CONTACT_FORM: html = mail_links(html)
    # The 404 page is served at any depth (/a/b), so its own files and links start at the site root.
    if file == "404.html": html = re.sub(r'(href|src)="(?![/#]|https?:|mailto:|data:)([^"]+)"', r'\1="/\2"', html)
    with open(os.path.join(OUT, file), "w") as f:
        f.write(html)

# With the form off, every button that would have prefilled the form becomes its own email, written for what was clicked,
# so the visitor never travels the page to a blank one. Plain text links to #contact (footer "Contact") still jump there.
ENGAGE_SUBJECT = {"pilot": "Pilot proposal", "project": "Project enquiry", "team": "Dedicated team enquiry"}
def mail_href(attrs):
    get = lambda k: (re.search(f'data-{k}="([^"]*)"', attrs) or [None, None])[1]
    pilot, service, ask, eng, industry = get("pilot"), get("service"), get("ask"), get("engagement"), get("industry")
    industry = industry and html_lib.unescape(industry)
    if industry: subject, line = f"{industry}: use case", f"We would like to discuss an AI use case in {industry.lower()}."
    elif pilot: subject, line = pilot, f"We would like to scope the {pilot}."
    elif ask: subject, line = "Security questions", ask
    elif service in SERVICE_NAMES: subject, line = f"{SERVICE_NAMES[service]}: pilot proposal", f"We would like a pilot proposal for {SERVICE_NAMES[service]}."
    else: subject = ENGAGE_SUBJECT.get(eng, "Pilot proposal"); line = f"We would like to talk about a {subject.split()[0].lower()}{' team' if eng == 'team' else ''}."
    body = f"{line}\n\n{'' if ask else 'What we would like AI to improve:' + chr(10) + chr(10)}Name:\nCompany:\n"
    q = lambda t: urllib.parse.quote(t, safe="")
    return f"mailto:{CONTACT_EMAIL}?subject={q(subject)}&amp;body={q(body)}"
def mail_links(html):
    def sub(m):
        tag = m.group(0)
        if "class=" not in tag: return tag
        return re.sub(r'href="(?:index\.html)?#contact"', f'href="{mail_href(tag)}" data-mail', tag)
    return re.sub(r'<a [^>]*href="(?:index\.html)?#contact"[^>]*>', sub, html)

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

pilot_cards = "".join(
  f'<article class="pilot" id="p-{pid}"><p class="tag">{i + 1:02} · {esc(SERVICE_NAMES[sid])}</p><h3>{name}</h3><p class="pl-what">{what}</p>'
  f'<details class="pl-more" open><summary>What it involves</summary><dl><div><dt>You bring</dt><dd>{bring}</dd></div><div><dt>You get</dt><dd>{get}</dd></div><div><dt>The number it moves</dt><dd>{moves}</dd></div></dl></details>'
  f'{to_contact("Scope this " + {"foundations": "sprint", "governance": "check"}.get(pid, "pilot"), sid, engagement="project" if pid in ("foundations", "governance") else "pilot").replace(" data-engagement", f' data-pilot="{name}" data-engagement')}</article>'
  for i, (pid, name, sid, what, bring, get, moves) in enumerate(PILOTS))

svc_opts = "".join(f'<option value="{v}">{esc(t)}</option>' for v, t in [("unsure", "Not sure yet"), *SERVICE_NAMES.items()])
eng_opts = "".join(f'<option value="{v}">{t}</option>' for v, t in [("unsure", "Not sure yet"), ("pilot", "Pilot"), ("project", "Project"), ("team", "Dedicated team")])
# The contact block: the form, or an email card while the form is off.
MAIL_CARD_HTML = f"""<div class="form mail-card" id="contact-mail">
      <h3>Email an engineer</h3>
      <p>Write a few lines: the work you want AI to take on or the number you want to move, your company, and the best way to reach you.</p>
      <a class="btn btn-accent" href="{MAILTO}">{ico("mail")}{CONTACT_EMAIL}</a>
      <small>{ico("shield", "ico ico-sm")}We use your details only to reply to you. <a href="privacy.html">How we handle them</a></small>
    </div>"""
CONTACT_FORM_HTML = f"""<form class="form" id="contact-form" action="{FORM_ENDPOINT or "/api/contact"}" method="post" novalidate{f' data-endpoint' if FORM_ENDPOINT else ""}{' data-reply-fast' if REPLY_FAST else ""}{f' data-email="{CONTACT_EMAIL}"' if CONTACT_EMAIL else ""}>
      <div class="status note" id="form-note" role="status"></div>
      <noscript><p class="field full">This form needs JavaScript. Write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> instead.</p></noscript>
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
        <textarea id="f-msg" name="message" maxlength="2000" aria-describedby="e-msg"></textarea>
        <span class="err" id="e-msg">{ico("alert", "ico ico-sm")}Shorten this to 2,000 characters.</span>
      </div>
      <div class="hp" aria-hidden="true"><label for="f-website">Website</label><input id="f-website" name="website" tabindex="-1" autocomplete="off"></div>
      <div class="status" id="form-status" role="status" aria-live="polite" tabindex="-1"></div>
      <div class="form-foot">
        <button class="btn btn-accent" type="submit">Send my request</button>
        <small>{ico("shield", "ico ico-sm")}We use these details only to reply to you. <a href="privacy.html">How we handle them</a></small>
      </div>
    </form>"""

page("index.html", f"{BRAND} AI: AI services agency from India",
 f"{BRAND} AI is an AI services agency from India. Samadhan means solution: we build AI agents, machine learning, data platforms, cloud and software, and get AI ready for compliance, each tied to a measurable business outcome.",
f"""<section class="hero" aria-labelledby="hero-title">
  <div class="wrap">
    <p class="eyebrow">AI services agency · Built in India</p>
    <div class="hero-grid">
      <h1 id="hero-title">Your problem. <em>Our samadhan.</em></h1>
      <div class="hero-side">
        <p class="lede">We build <b>AI agents, document automation and machine learning</b> for Indian businesses, with the data, cloud and software underneath, and prove each one on your own data before you scale.</p>
        <div class="actions"><a href="#check-app" class="btn btn-accent">Check your AI readiness {ico("arrow", "ico ico-sm")}</a>{to_contact(CTA, cls="btn btn-line")}</div>
        <ul class="proof" aria-label="How we work">{"".join(f'<li>{ico("check", "ico ico-sm")}{t}</li>' for t in PROOF)}</ul>
      </div>
    </div>
    <ul class="index" aria-label="Services">{"".join(f'<li><a href="#{cid}"><span>{i + 1:02}</span>{esc(name)}</a></li>' for i, (cid, name, *_r) in enumerate(CAPS))}</ul>
  </div>
</section>

<section class="sec alt check-sec" id="check" aria-labelledby="check-title">
  <div class="wrap check-grid">
    <div class="sec-head">
      {kicker("01", "Readiness check")}
      <h2 id="check-title">Is your business <em>ready for AI?</em></h2>
      <p class="lede">Pick an area, then six questions: about a minute. You get a score, the gaps that would slow a pilot down, and the first step we would suggest.</p>
      <ol class="ck-areas" id="ck-areas" aria-label="What the check looks at">{"".join(f"<li><span>{i + 1:02}</span>{t}</li>" for i, t in enumerate(["Your data", "The workflow", "The number to move", "Who owns it", "Data rules", "Engineering"]))}</ol>
      <p class="ck-honest">{ico("shield", "ico ico-sm")}<span>A self-assessment, not an audit. It runs in your browser and sends nothing unless you choose to share the result.</span></p>
    </div>
    <div class="check" id="check-app"{"" if CONTACT_FORM else f' data-email="{CONTACT_EMAIL}"'}><noscript><p>The check needs JavaScript. <a href="#contact">Tell us about your project</a> and an engineer will assess it with you.</p></noscript></div>
  </div>
</section>

<section class="sec" id="services" aria-labelledby="services-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("02", "Services")}
      <h2 id="services-title">Six services. <em>One measure: impact.</em></h2>
      <p class="lede">AI first, with the data, cloud, software and compliance work that makes it last. Each one is tied to a number we track with you.</p>
    </div>
    <div class="svc-list">{svc_rows}</div>
  </div>
</section>



<section class="sec" id="pilots" aria-labelledby="pilots-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("03", "Starter pilots")}
      <h2 id="pilots-title">Six pilots, <em>ready to scope.</em></h2>
      <p class="lede">Pre-scoped starting points that we shape around your workflow and data. Each one ends with a go or no-go on the number it moves.</p>
    </div>
    <p class="pl-swipe" aria-hidden="true">Swipe for all six →</p>
    <div class="pilots">{pilot_cards}</div>
  </div>
</section>

<section class="sec alt" id="industries" aria-labelledby="ind-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("04", "Industries")}
      <h2 id="ind-title">Where AI pays off <em>in your business.</em></h2>
      <p class="lede">Common starting points we build for. Each one can become a pilot, with the number it has to move agreed up front.</p>
    </div>
    <div class="inds">{"".join(f'<article class="ind"><p class="tag">{i + 1:02}</p><h3>{esc(name)}</h3><ul>' + "".join(f"<li>{t}</li>" for t in items) + f'</ul>{to_contact("Discuss your use case", sid).replace(" data-service=", f' data-industry="{esc(name)}" data-service=')}</article>' for i, (name, sid, items) in enumerate(INDUSTRIES))}</div>
  </div>
</section>

<section class="sec dark" id="foundations" aria-labelledby="stack-title">
  <div class="wrap">
    <div class="stack-grid">
      <div class="sec-head">
        {kicker("05", "Foundations")}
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
    <div class="tools">
      <p>Tools we build with<br><small>Tools we use, not partnerships or endorsements</small></p>
      <dl>{"".join(f'<div><dt>{g}</dt><dd>{" · ".join(esc(t) for t in items)}</dd></div>' for g, items in TOOLS)}</dl>
    </div>
  </div>
</section>

<section class="sec" id="approach" aria-labelledby="approach-title">
  <div class="wrap approach">
    <div>
      <div class="sec-head">
        {kicker("06", "Approach")}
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
    <div>{ico("shield")}<h3>Your data, your rules</h3><p>Access controls, logging and hosting chosen with your security team.</p></div>
    <div>{ico("check")}<h3>Measured on your cases</h3><p>A test set built from your real cases scores the pilot against the agreed number.</p></div>
    <div>{ico("users")}<h3>People stay in charge</h3><p>Approvals and hand-offs wherever a mistake would matter.</p></div>
  </div>
</section>

<section class="sec alt" id="engage" aria-labelledby="engage-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("07", "Ways to work")}
      <h2 id="engage-title">Start small. <em>Grow when it pays.</em></h2>
    </div>
    <div class="models">
      <article class="model main"><p class="tag">Recommended first step</p><h3>Pilot</h3><p>A short project that proves one AI use case on your own data, with a go or no-go at the end.</p>{to_contact("Plan a pilot")}</article>
      <article class="model"><p class="tag">Fixed milestones</p><h3>Project</h3><p>A system taken from specification to launch: AI, data platform, app or cloud migration.</p>{to_contact("Scope a project", engagement="project")}</article>
      <article class="model"><p class="tag">Month to month</p><h3>Dedicated team</h3><p>AI, data, cloud and software engineers working as part of your team.</p>{to_contact("Build a team", engagement="team")}</article>
    </div>
    <div class="includes">
      <div><h3>Every pilot includes</h3><p>One workflow, one agreed number, and a decision you can defend at the end.</p>{to_contact(CTA, cls="btn btn-accent")}</div>
      <ul class="gets">{"".join(f'<li>{ico("check", "ico ico-sm")}{t}</li>' for t in ["A workflow chosen with you, and the number it has to move", "A baseline measured on your real data", "A working system on your data, not a slide deck", "A scorecard against the agreed number", "A go or no-go report, with the cost to scale", "Documentation and findings for your team"])}</ul>
    </div>
  </div>
</section>

<section class="sec dark{" sec-compact" if len(SECURITY) < 4 else ""}" id="security" aria-labelledby="security-title">
  <div class="wrap">
    <div class="sec-head">
      {kicker("08", "Security")}
      <h2 id="security-title">Your cloud, <em>your rules.</em></h2>
      <p class="lede">{"What we do on every engagement." if PROMISES_CONFIRMED else "Where your data lives and who decides how it is handled."} Anything else is agreed in writing with your security team.</p>
      <a class="btn btn-line sec-ask" href="#contact" data-engagement="unsure" data-ask="Please send your answers to our security questionnaire.">Ask for our security answers</a>
    </div>
    <div class="secs">{"".join(f'<div>{ico(i)}<h3>{t}</h3><p>{d}</p></div>' for i, t, d in SECURITY)}</div>
  </div>
</section>

<section class="sec" id="faq" aria-labelledby="faq-title">
  <div class="wrap faq-grid">
    <div class="sec-head">
      {kicker("09", "Questions")}
      <h2 id="faq-title">Before you <em>get in touch.</em></h2>
      <p class="lede">Straight answers to what buyers ask us first. Anything else, {"ask in the form" if CONTACT_FORM else "email us"}.</p>
    </div>
    <div class="faq">{"".join(f'<details class="qa"{" open" if i == 0 else ""}><summary>{q}<span class="pm" aria-hidden="true"></span></summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ))}</div>
  </div>
</section>

<section class="sec alt" id="about" aria-labelledby="about-title">
  <div class="wrap">
    <div class="name-grid">
      <div>
        {kicker("10", "The name")}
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
  <div class="wrap contact-grid">
    <div>
      {kicker("11", "Start a project")}
      <h2 id="contact-title">Find your <em>first AI win.</em></h2>
      <p class="lede">Tell us the work you’d like AI to take on, or the number you want to move.</p>
      <ol class="next">
        <li><b>An engineer reads it</b><span>Someone who builds these systems, not a salesperson.</span></li>
        <li><b>{"We reply within one business day (IST)" if REPLY_FAST else "We reply by email"}</b><span>With questions, and a time to talk if it’s a fit.</span></li>
        <li><b>You get a pilot proposal</b><span>The metric, the data we need, cost and timeline.</span></li>
      </ol>
      {f'<p class="alt-contact">{ico("mail")}<span>Prefer email? <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></span></p>' if CONTACT_FORM else ""}
      {social_links("social social-contact")}
    </div>
    {CONTACT_FORM_HTML if CONTACT_FORM else MAIL_CARD_HTML}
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

# ---------- brand sheet: both logo concepts, lockups, clear space, colours (noindex) ----------
LOGO_NOTES = {"trace": ("Trace S", "The S drawn as a circuit trace. It starts at an open ring, the problem, and ends in a solid saffron dot, the problem solved: AI engineering that runs from a question to a working answer."),
              "joined": ("Joined S", "Two identical pieces put together into one S. Samadhan comes from <i>sam + ā + dhā</i>, to put together, so the mark is the name. It turns 180° onto itself, so it sits square at every size."),
              "bindu": ("Bindu S", "One heavy S whose top bar ends in a saffron dot, the bindu: the point where a problem resolves.")}
def concept(name):
    title, note = LOGO_NOTES[name]
    on = name == LOGO
    return (f'<article class="bconcept{" on" if on else ""}"><p class="tag">{"In use" if on else "Alternative"}</p>'
            f'<div class="btile">{logo_svg(name, size=160)}</div><h3>{title}</h3><p>{note}</p>'
            f'<a class="link" href="logo-{name}.svg" download>Download SVG {ico("arrow", "ico ico-sm")}</a></article>')
def lockup(cls, top, bottom, tile):
    return (f'<div class="block {cls}"><span class="brand">{logo_svg(top=top, bottom=bottom, tile=tile).replace("<svg xmlns", "<svg class=\"mark\" aria-hidden=\"true\" xmlns")}{WORDMARK}</span></div>')
SWATCHES = [("Indigo ink", INK_HEX, "Text, the tile, dark sections"), ("Ivory paper", IVORY_HEX, "Page background, the trace and ring"), ("Saffron", SAFFRON_HEX, "The one accent: the dot, buttons"), ("Deep saffron", "#A84B00", "Saffron for text on ivory (4.5:1)"), ("Night", "#141838", "Footer and dark panels"), ("Leaf", "#0F5A1C", "Status only: ticks, done, success. Never decoration")]
PRIVACY_CONTACT = ("It asks for your name, work email and company, the kind of help you need and a message. " + ("It is sent to our form service and read by our team, only to reply to you." if FORM_ENDPOINT else "On this site it opens your own email app with the request written out, so it reaches us only if you press send there, and we read it only to reply to you.")) if CONTACT_FORM else "When you email us, we read it only to reply to you. You choose what to write."
page("privacy.html", f"Privacy: {BRAND} AI", f"What the {BRAND} AI website collects and how to reach us about it.",
f"""<section class="hero brand-hero" aria-labelledby="page-title">
  <div class="wrap prose">
    <p class="eyebrow">Privacy</p>
    <h1 id="page-title">What this site <em>collects.</em></h1>
    <h2>{"The contact form" if CONTACT_FORM else "Email"}</h2>
    <p>{PRIVACY_CONTACT}</p>
    <h2>The readiness check</h2>
    <p>It runs in your browser. Your answers are not sent anywhere unless you choose {"Send this to an engineer, which copies them into the contact form" if CONTACT_FORM else "Email this to an engineer, which opens your own email app with them written out, so they reach us only if you press send there"}.</p>
    <h2>What else loads</h2>
    <p>The fonts, images and scripts come from this site. There are no analytics, advertising or tracking scripts, and no cookies. The site is hosted on GitHub Pages, which keeps its own access logs.</p>
    <h2>Your data, your call</h2>
    <p>To see, correct or delete what you sent us, write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
  </div>
</section>""", home=False)

page("brand.html", f"Brand: {BRAND} AI", f"The {BRAND} AI logo, colours and how to use them.",
f"""<section class="hero brand-hero" aria-labelledby="page-title">
  <div class="wrap">
    <p class="eyebrow">Brand</p>
    <h1 id="page-title">From problem <em>to solved.</em></h1>
    <p class="lede">The {BRAND} AI logo, the colours around it and the few rules that keep it looking the same everywhere.</p>
    <div class="bconcepts">{"".join(concept(n) for n in (LOGO, *[x for x in LOGOS if x != LOGO]))}</div>
  </div>
</section>
<section class="sec alt" aria-labelledby="use-title">
  <div class="wrap">
    <div class="sec-head">{kicker("01", "Using it")}<h2 id="use-title">Lockups <em>and limits.</em></h2></div>
    <div class="blocks">
      {lockup("light", IVORY_HEX, SAFFRON_HEX, INK_HEX)}
      {lockup("dark", IVORY_HEX, SAFFRON_HEX, "#2B3270")}
      {lockup("mono", IVORY_HEX, IVORY_HEX, INK_HEX)}
    </div>
    <ul class="brules">
      <li><b>Clear space</b>Keep a quarter of the tile’s width empty on every side.</li>
      <li><b>Smallest size</b>16 px on screen, 6 mm in print. Below that, use the name alone.</li>
      <li><b>One colour</b>Ivory on indigo, or indigo on ivory, when saffron cannot print.</li>
      <li><b>Never</b>Stretch it, recolour the ring, trace or dot, add shadows or put it on a busy photo.</li>
    </ul>
    <div class="sizes" aria-label="The mark at 64, 32 and 16 pixels">{"".join(f'<span>{logo_svg(size=px)}<small>{px} px</small></span>' for px in (64, 32, 16))}</div>
  </div>
</section>
<section class="sec" aria-labelledby="col-title">
  <div class="wrap">
    <div class="sec-head">{kicker("02", "Colour")}<h2 id="col-title">Ivory, indigo, <em>one saffron.</em></h2></div>
    <ul class="swatches">{"".join(f'<li><span style="background:{hx}"></span><b>{n}</b><code>{hx}</code><small>{u}</small></li>' for n, hx, u in SWATCHES)}</ul>
    <p class="btype">Headings in <b>Fraunces</b>, text in <b>Hanken Grotesk</b>, labels in <b>JetBrains Mono</b>.</p>
  </div>
</section>""", home=False)

# Icon sources follow the logo switch, so tools/make_icons.sh renders whichever mark is in use.
for name in LOGOS:
    with open(os.path.join(OUT, f"logo-{name}.svg"), "w") as f: f.write(logo_svg(name) + "\n")
with open(os.path.join(OUT, "favicon.svg"), "w") as f: f.write(logo_svg(rx=10, small=True) + "\n")
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(TOOLS_DIR, "icon.svg"), "w") as f: f.write(logo_svg(rx=0) + "\n")
og_path = os.path.join(TOOLS_DIR, "og.svg")
og = open(og_path).read()
og = re.sub(r'<g id="mark"[^\n]*</g>|<g transform="translate\(96 96\) scale\(2\.5\)">[^\n]*</g>',
            f'<g id="mark" transform="translate(96 96) scale(2.5)"><rect width="48" height="48" rx="11" fill="{INK_HEX}"/>{logo_paths()}</g>', og, count=1)
with open(og_path, "w") as f: f.write(og)

# ---------- llms.txt (llmstxt.org format: a plain summary for AI assistants and crawlers) ----------
U = SITE_URL + "index.html"
def bullets(items): return "\n".join(f"- {t}" for t in items)
llms = f"""# {BRAND} AI

> {BRAND} AI is an AI services agency based in India. The name comes from samadhan (समाधान), Hindi and Marathi for "solution". We design, build and run AI agents, generative AI and machine learning systems, together with the data engineering, cloud infrastructure and software development they depend on, and we help clients make AI systems ready for regulation such as India's DPDP Act and the EU AI Act. We are based in India and work with clients in India. Every engagement is tied to a business metric agreed at the start.

Key facts:

- The name: samadhan means a solution in Hindi; in Marathi it also means contentment, the calm when something is properly resolved; its Sanskrit root (sam + ā + dhā) means to put together. Our principles follow from it: problem first, solved means running in production, settled not just shipped.

- We sell services (consulting and engineering), not software products or licences.
- We build AI that works in English and Indian languages, for documents such as GST invoices and KYC records.
- The recommended first step is a short pilot on one workflow, scored on the client's real data, ending in a go or no-go decision.
- After a pilot, clients continue with a fixed-milestone project or a dedicated team billed month to month.
- We work on AWS, Azure and Google Cloud, including Indian regions (Mumbai, Hyderabad, Delhi) for data residency, and align to India's DPDP Act 2023 and DPDP Rules 2025, MeitY's India AI Governance Guidelines (November 2025), RBI's FREE-AI framework (August 2025), CERT-In's incident-reporting directions, ISO/IEC 42001, ISO/IEC 27001, the EU AI Act, GDPR and the OWASP Top 10 for LLM applications. Aligning to a framework is not a certification.
- Contact is {"through the form on the website or " if CONTACT_FORM else ""}by email at {CONTACT_EMAIL}{"".join(f", {n}: {u}" for n, u in SOCIAL)}; an engineer{" replies within one business day (IST)" if REPLY_FAST else ", not a salesperson, reads and answers each request"}.

## Services

""" + "\n".join(f"- [{name}]({U}#{cid}): {what} Typical work: {'; '.join(t for t, _d in uses)}. Measured by: {measure}." for cid, name, _, what, measure, uses, _p in CAPS) + f"""

## How we work

- [Approach]({U}#approach): three steps. Find: pick one workflow, measure it today and agree the number it has to move. Prove: a working system on real data, scored against that number, ending in go or no-go. Scale: production on solid data and cloud foundations, with impact reported monthly.
- [Safeguards]({U}#approach): access controls, logging and hosting chosen with the client's security team; test sets built from real cases to score each pilot; human approvals wherever a mistake would matter.
- [Foundations]({U}#foundations): AI is built on software, cloud and data layers, with governance across all of them.

## Industries

""" + "\n".join(f"- [{name}]({U}#industries): {'; '.join(items)}." for name, _s, items in INDUSTRIES) + f"""

## Starter pilots

""" + "\n".join(f"- [{name}]({U}#pilots): {what} The client brings: {bring}. They get: {get}. Measured by: {moves}." for _i, name, _s, what, bring, get, moves in PILOTS) + f"""

## AI readiness check

- [Readiness check]({U}#check): six questions in the browser (data, workflow, the number to move, ownership, data rules, engineering) give a score out of 100, the gaps to fix first and a suggested first step. It is a self-assessment, not an audit, and sends nothing unless the visitor chooses to share the result {"through the contact form" if CONTACT_FORM else "by email"}.

## Security

""" + "\n".join(f"- [{t}]({U}#security): {d}" for _i, t, d in SECURITY) + f"""

## Tools we build with

""" + "\n".join(f"- {g}: {', '.join(items)}." for g, items in TOOLS) + f"""
- These are tools we use, not partnerships or endorsements.

## Ways to work

- [Pilot]({U}#engage): agreed scope, proves one AI use case on the client's own data, ends in go or no-go. Recommended first step.
- [Project]({U}#engage): a system taken from specification to launch on fixed milestones (AI, data platform, app or cloud migration).
- [Dedicated team]({U}#engage): AI, data, cloud and software engineers working inside the client's team, month to month.

## Frequently asked questions

""" + "\n".join(f"- [{q}]({U}#faq) {a}" for q, a in FAQ) + f"""

## Contact

- [Start a project]({U}#contact): describe the work you want AI to take on, or the number you want to move. An engineer, not a salesperson, replies{" within one business day" if REPLY_FAST else ""} with questions and, if it fits, a pilot proposal (metric, data needed, cost and timeline).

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
# Icons follow the logo: render them when the tools are here, so a LOGO flip is one command.
import shutil, subprocess
if os.path.abspath(OUT) == os.path.join(os.path.dirname(TOOLS_DIR), "public") and shutil.which("rsvg-convert"):
    subprocess.run(["sh", os.path.join(TOOLS_DIR, "make_icons.sh")], check=True)
else:
    print("icons not rendered: needs rsvg-convert and Pillow, and the output folder public/ (run tools/make_icons.sh)")
if UNCONFIRMED:
    print("Left off the site until confirmed (PROMISES_CONFIRMED in tools/build_pages.py):\n" + "\n".join("  - " + t for t in UNCONFIRMED))
print("ok")
