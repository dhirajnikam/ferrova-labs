// Run: npm test   (or: node --test tests/)
import { test, describe, before, after } from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, readFile, readdir } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

const DATA_FILE = join(await mkdtemp(join(tmpdir(), "tl-data-")), "submissions.jsonl");
process.env.DATA_FILE = DATA_FILE;
const { createSite, SERVICES, ENGAGEMENTS } = await import("../server.mjs");
const { launch, chromePath } = await import("./browser.mjs");

const PAGES = (await readdir(new URL("../public/", import.meta.url))).filter(f => f.endsWith(".html"));
// CONTACT_FORM in tools/build_pages.py: while it is off the page shows an email card, and the form's tests wait for it.
const FORM = (await readFile(new URL("../public/index.html", import.meta.url), "utf8")).includes('id="contact-form"');
const NOFORM = !FORM && "the contact form is off (CONTACT_FORM in tools/build_pages.py)";
let server, base;
before(async () => {
  server = createSite();
  await new Promise(r => server.listen(0, "127.0.0.1", r));
  base = `http://127.0.0.1:${server.address().port}`;
});
after(() => server.close());

const post = (body, headers = { "Content-Type": "application/json" }) =>
  fetch(base + "/api/contact", { method: "POST", headers, body: typeof body === "string" ? body : JSON.stringify(body) });
const stored = async () => (await readFile(DATA_FILE, "utf8").catch(() => "")).trim().split("\n").filter(Boolean).map(JSON.parse);
const VALID = { name: "Ada Lovelace", email: "ada@example.com", company: "Analytical Engines", service: "ai", engagement: "pilot", message: "Pilot an invoice agent." };

describe("pages and links", () => {
  test("every page is served as HTML", async () => {
    for (const p of PAGES.filter(p => p !== "404.html")) {
      const r = await fetch(`${base}/${p}`);
      assert.equal(r.status, 200, p);
      assert.match(r.headers.get("content-type"), /text\/html/, p);
    }
    assert.equal((await fetch(base + "/")).status, 200, "/ serves index.html");
  });

  test("every internal link points to an existing page and section", async () => {
    const ids = {};
    for (const p of PAGES) ids[p] = new Set([...(await (await fetch(`${base}/${p}`)).text()).matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
    const broken = [];
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const [, href] of html.matchAll(/<a\b[^>]*\shref="([^"]+)"/g)) {
        if (/^(https?:|mailto:|tel:)/.test(href)) continue;
        const [pathAndQuery, hash] = href.replace(/&amp;/g, "&").split("#");
        const target = pathAndQuery.split("?")[0].replace(/^\//, "") || p;
        if (/\.svg$/.test(target)) { if (!(await fetch(`${base}/${target}`)).ok) broken.push(`${p} → ${href} (no file)`); continue; }
        if (!ids[target]) { broken.push(`${p} → ${href} (no page)`); continue; }
        if (hash && !ids[target].has(hash)) broken.push(`${p} → ${href} (no #${hash})`);
      }
    }
    assert.deepEqual(broken, []);
  });

  test("a malformed address gets the 404 page, not a server error", async () => {
    const { request } = await import("node:http");
    const u = new URL(base);
    const status = await new Promise((ok, bad) => request({ host: u.hostname, port: u.port, path: "/%", method: "GET" }, r => { r.resume(); ok(r.statusCode); }).on("error", bad).end());
    assert.equal(status, 404);
  });

  test("every stylesheet and script a page loads exists", async () => {
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const [, src] of html.matchAll(/(?:<link rel="stylesheet" href|<script src)="([^"]+)"/g)) {
        if (/^https?:/.test(src)) continue;
        assert.equal((await fetch(`${base}/${src}`)).status, 200, `${p} → ${src}`);
      }
    }
  });

  const SOLUTIONS = ["ai", "ml", "compliance", "data", "software", "cloud"];

  test("it is one page: navigation jumps to sections; only the 404, brand and privacy pages are separate", async () => {
    assert.deepEqual([...PAGES].sort(), ["404.html", "brand.html", "index.html", "privacy.html"]);
    const html = await (await fetch(`${base}/index.html`)).text();
    for (const cls of ["nav", "menu-panel"]) {
      const nav = html.match(new RegExp(`<nav class="${cls}"[^>]*>([\\s\\S]*?)<\\/nav>`))[1];
      assert.deepEqual([...nav.matchAll(/href="([^"]+)"/g)].map(m => m[1].replace(/^mailto:.*/, "mailto")), ["#services", "#pilots", "#industries", "#approach", "#security", "#faq", FORM ? "#contact" : "mailto"], cls);
    }
    assert.match(html, /A self-assessment, not an audit\. It runs in your browser and sends nothing/, "check states its limit");
    assert.match(html, /Tools we use, not partnerships or endorsements/, "tools row disclaims partnership");
    for (const id of ["services", "check", "check-app", "pilots", "industries", "approach", "engage", "security", "faq", "contact", FORM ? "contact-form" : "contact-mail"]) assert.match(html, new RegExp(`id="${id}"`), id);
    assert.match(html, /<dialog class="check-dlg" id="check"/, "the readiness check is a dialog");
    const lost = await (await fetch(`${base}/404.html`)).text();
    assert.match(lost, /href="\/index\.html#contact"/, "404 links back into the page");
  });

  test("services lead with impact: six tabs, AI first, each panel with use cases, deliverables, a metric and a contact link", async () => {
    const html = await (await fetch(`${base}/index.html`)).text();
    const svc = html.match(/<div class="tabs svc-tabs"[\s\S]*?<\/section>/)[0];
    const rows = [...svc.matchAll(/<div class="panel" role="tabpanel" id="([\w-]+)"[^>]*>([\s\S]*?)(?=<div class="panel"|<\/section>)/g)];
    assert.deepEqual(rows.map(m => m[1]), SOLUTIONS);
    assert.match(svc, /<button type="button" role="tab" id="tab-ai" aria-controls="ai" aria-selected="true">/, "first service selected");
    for (const [, id, row] of rows) {
      assert.equal(row.match(/<li><b>/g)?.length, 3, `${id}: three use cases`);
      assert.equal(row.match(/<ul class="gets">[\s\S]*?<\/ul>/)?.[0].match(/<li>/g)?.length, 4, `${id}: four deliverables`);
      assert.match(row, /Impact we measure<\/span>[^<]{10,}/, `${id}: measured impact`);
      assert.match(row, new RegExp(FORM ? `href="#contact" data-service="${id}" data-engagement="pilot"` : `href="mailto:info@samadhanai\\.in\\?subject=[^"]+" data-mail data-service="${id}" data-engagement="pilot"`), `${id}: pilot link`);
    }
    assert.ok(html.indexOf('id="services"') < html.indexOf('id="approach"'), "services come before approach");
    assert.doesNotMatch(html, /SalesBot/, "pure services: no products");
    assert.doesNotMatch(html, /most clients|our clients|trusted by|#\d{4}(?![\da-f])/i, "no claims about clients we cannot show, no mock data");
    assert.doesNotMatch(html.replace(/<[^>]*>/g, " "), /\d+\s?%/, "no unproven percentage claims in visible text");
  });

  test("buyers see industries, pilot contents and answers before the contact section", async () => {
    const html = await (await fetch(`${base}/index.html`)).text();
    const at = id => html.indexOf(`id="${id}"`);
    assert.ok(at("services") < at("industries") && at("engage") < at("faq") && at("faq") < at("contact"), "section order");
    const cards = [...html.matchAll(/<article class="ind">([\s\S]*?)<\/article>/g)];
    assert.equal(cards.length, 6, "six industries");
    for (const [card] of cards) {
      assert.equal(card.match(/<li>/g)?.length, 3, "three starting points per industry");
      assert.match(card, FORM ? /href="#contact" data-industry="[^"]+" data-service="(ai|ml|compliance|data|software|cloud)" data-engagement="pilot"/ : /href="mailto:[^"]+" data-mail data-industry="[^"]+" data-service="(ai|ml|compliance|data|software|cloud)" data-engagement="pilot"/, "industry links name a real service");
    }
    assert.equal(html.match(/<details class="qa"/g)?.length, html.match(/"@type": "Question"/g)?.length, "every FAQ is in the FAQPage data");
    const faq = JSON.parse(html.match(/<script type="application\/ld\+json">(\{"@context": "https:\/\/schema.org", "@type": "FAQPage"[\s\S]*?)<\/script>/)[1]);
    assert.ok(faq.mainEntity.length >= 6 && faq.mainEntity.every(q => q.name.endsWith("?") && q.acceptedAnswer.text.length > 40));
    assert.match(html, /class="includes"[\s\S]*?<ul class="gets">(\s*<li>[\s\S]*?<\/li>){6}/, "pilot contents listed");
    assert.match(html, /<ul class="proof"/, "hero trust line");
  });

  test("no Hindi on the site: no Devanagari, no Hindi name story, no Hindi font", async () => {
    const files = [...PAGES, "llms.txt", "fonts.css", "site.webmanifest"];
    for (const f of files) {
      const t = await (await fetch(`${base}/${f}`)).text();
      assert.doesNotMatch(t, /[\u0900-\u097F]/, `${f}: Devanagari text`);
      assert.doesNotMatch(t, /Hindi|samadhan means|means solution|dhā|Tiro Devanagari|lang="hi"/i, `${f}: Hindi left`);
    }
    assert.ok(!(await readdir(new URL("../public/fonts/", import.meta.url))).some(f => /Tiro|Devanagari/.test(f)), "Hindi font file removed");
  });

  test("the tagline inspires: no problem/samadhan slogan, the same line in the hero, meta and structured data", async () => {
    const html = await (await fetch(`${base}/index.html`)).text();
    const h1 = html.match(/<h1 id="hero-title">([\s\S]*?)<\/h1>/)[1].replace(/<[^>]+>/g, "");
    assert.doesNotMatch(h1, /problem|samadhan|behind|struggl|fail/i);
    const ld = JSON.parse(html.match(/<script type="application\/ld\+json">(\{"@context": "https:\/\/schema.org", "@type": "ProfessionalService"[\s\S]*?)<\/script>/)[1]);
    assert.equal(ld.slogan.replace(/\s+/g, " "), h1.replace(/\s+/g, " ").trim());
    assert.match(html, new RegExp(`og:image:alt" content="[^"]*${h1.trim().split(" ")[0]}`));
    for (const p of PAGES) assert.doesNotMatch(await (await fetch(`${base}/${p}`)).text(), /Your problem|Our samadhan|A demo is not a samadhan/i, p);
  });

  test("Pune and Mumbai are named in the hero, the contact section, the footer, the structured data, privacy and llms.txt", async () => {
    const html = await (await fetch(`${base}/index.html`)).text();
    const cities = s => ["Pune", "Mumbai"].every(c => s.includes(c));
    assert.ok(cities(html.match(/<p class="eyebrow loc">[\s\S]*?<\/p>/)[0]), "hero");
    assert.ok(cities(html.match(/<ul class="locs"[\s\S]*?<\/ul>/)[0]), "contact");
    assert.ok(cities(html.match(/<p class="foot-loc">[\s\S]*?<\/p>/)[0]), "footer");
    const ld = JSON.parse(html.match(/<script type="application\/ld\+json">(\{"@context": "https:\/\/schema.org", "@type": "ProfessionalService"[\s\S]*?)<\/script>/)[1]);
    assert.deepEqual(ld.address.map(a => a.addressLocality), ["Pune", "Mumbai"]);
    assert.ok(cities(await (await fetch(`${base}/privacy.html`)).text()), "privacy");
    assert.ok(cities(await (await fetch(`${base}/llms.txt`)).text()), "llms.txt");
    assert.doesNotMatch(html, /Road|Floor|Tower/, "no invented address");
    assert.deepEqual([...new Set([...html.matchAll(/\+91[\s\d]{8,}/g)].map(m => m[0].replace(/\s/g, "")))], ["+912235951704"], "only the owner's phone number");
    assert.equal(html.match(/href="tel:\+912235951704"/g)?.length, 2, "contact card and footer call it");
    assert.equal(ld.telephone, "+91 22 3595 1704", "structured data");
  });

  test("nothing honest was lost in the shorter page: every service, pilot, industry, security line and FAQ is still there", async () => {
    const html = await (await fetch(`${base}/index.html`)).text();
    assert.equal(html.match(/<article class="pilot" id="p-/g)?.length, 6, "six pilots");
    assert.equal(html.match(/<article class="ind">/g)?.length, 6, "six industries");
    assert.equal(html.match(/role="tabpanel" id="(ai|ml|compliance|data|software|cloud)"/g)?.length, 6, "six services");
    assert.equal(html.match(/<details class="qa"/g)?.length, 8, "eight FAQ answers");
    assert.equal((html.match(/<div class="secs">([\s\S]*?)<\/div><\/div>\s*<div class="frameworks">/)?.[1].match(/<h3>/g) || []).length, 8, "seven security practices and the questionnaire tile");
    assert.match(html, /class="model main"[\s\S]*?class="model"[\s\S]*?class="model"/, "three ways to work");
    assert.match(html, /<li>DPDP Act &amp; Rules 2025<\/li>/, "frameworks row");
    assert.match(html, /Example run/, "the hero console says it is an example");
    // Pinned to the page before the redesign (9b8d07f), so an item removed from the build and the page together still fails here.
    for (const t of ["Document AI pilot", "Support agent pilot", "Knowledge assistant pilot", "Forecasting pilot", "Data foundations sprint", "AI governance check",
      "Banking, NBFC &amp; insurance", "Manufacturing", "Retail &amp; D2C", "Healthcare &amp; diagnostics", "Logistics &amp; supply chain", "SaaS &amp; startups",
      "Your cloud, or India", "Your security team decides", "Logged and tested", "Named people only", "Not used to train models", "Less personal data", "Deleted at the end",
      "How much does a pilot cost?", "What if the pilot misses the number?", "Who owns what you build?", "Where does our data go?",
      "Find", "Prove", "Scale", "Dedicated team", "Every pilot includes", "governance through every layer", "Impact we measure", "Tools we use, not partnerships or endorsements"])
      assert.ok(html.includes(t), `missing: ${t}`);
  });

  test("every image exists, has alt text and a responsive srcset", async () => {
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const [tag] of html.matchAll(/<img\b[^>]*>/g)) {
        assert.match(tag, /\salt="[^"]*"/, `${p}: img without alt`);
        const urls = [tag.match(/\ssrc="([^"]+)"/)[1], ...[...(tag.match(/srcset="([^"]+)"/)?.[1] ?? "").matchAll(/(\S+)\s+\d+w/g)].map(m => m[1])];
        assert.ok(urls.length > 1, `${p}: img without srcset`);
        for (const u of urls) assert.equal((await fetch(`${base}/${u}`)).status, 200, `${p} → ${u}`);
      }
    }
  });

  test("llms.txt describes the company factually and links to every service and page", async () => {
    const r = await fetch(`${base}/llms.txt`);
    assert.equal(r.status, 200);
    assert.match(r.headers.get("content-type"), /text\/plain/);
    const txt = await r.text();
    assert.match(txt, /^# Samadhan AI\n\n> /, "llmstxt.org format: H1 then a summary blockquote");
    for (const id of [...SOLUTIONS, "approach", "engage", "security", "contact"]) assert.ok(txt.includes(`index.html#${id})`), `llms.txt missing #${id}`);
    assert.doesNotMatch(txt, /most famous|world'?s best|#1|number one|leading|certified/i, "no unverifiable claims");
  });

  test("icons, social card and crawler files exist and every page links them", async () => {
    for (const [f, type] of [["favicon.ico", /icon/], ["favicon.svg", /svg/], ["apple-touch-icon.png", /png/], ["icon-192.png", /png/], ["icon-512.png", /png/], ["og.png", /png/], ["robots.txt", /text\/plain/], ["sitemap.xml", /xml/], ["site.webmanifest", /manifest/]]) {
      const r = await fetch(`${base}/${f}`);
      assert.equal(r.status, 200, f);
      assert.match(r.headers.get("content-type"), type, f);
    }
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const href of ["favicon.ico", "favicon.svg", "apple-touch-icon.png", "site.webmanifest"]) assert.ok(html.includes(`href="${p === "404.html" ? "/" : ""}${href}?v=4"`), `${p} missing ${href}`);
      assert.match(html, /og:image" content="https:\/\/[^"]+\/og\.png"/, p);
    }
    for (const icon of JSON.parse(await (await fetch(`${base}/site.webmanifest`)).text()).icons) assert.equal((await fetch(`${base}/${icon.src}`)).status, 200, icon.src);
  });

  test("the old name and product pages are gone", async () => {
    for (const p of PAGES) assert.doesNotMatch(await (await fetch(`${base}/${p}`)).text(), /Ferrova|Teravon|SalesBot/, p);
  });

  test("unknown URL returns the 404 page", async () => {
    const r = await fetch(base + "/does-not-exist");
    assert.equal(r.status, 404);
    assert.match(await r.text(), /Page not found/);
  });

  test("path traversal cannot read files outside public/", async () => {
    for (const path of ["/../server.mjs", "/%2e%2e/server.mjs", "/..%2fpackage.json", "/../data/submissions.jsonl"]) {
      const r = await fetch(base + path);
      assert.notEqual(r.status, 200, path);
      assert.doesNotMatch(await r.text(), /createServer|"scripts"/, path);
    }
  });
});

describe("contact API", () => {
  test("valid request is stored and returns 201", async () => {
    const before = (await stored()).length;
    const r = await post(VALID);
    assert.equal(r.status, 201);
    const rows = await stored();
    assert.equal(rows.length, before + 1);
    assert.equal(rows.at(-1).email, "ada@example.com");
    assert.ok(rows.at(-1).receivedAt);
  });

  test("missing fields are rejected with their names", async () => {
    const r = await post({ service: "ai", engagement: "pilot" });
    assert.equal(r.status, 400);
    assert.deepEqual((await r.json()).fields, ["name", "email", "company"]);
  });

  test("invalid email is rejected", async () => {
    const r = await post({ ...VALID, email: "not-an-email" });
    assert.equal(r.status, 400);
    assert.deepEqual((await r.json()).fields, ["email"]);
  });

  test("unknown service or engagement is rejected", async () => {
    const r = await post({ ...VALID, service: "hacking", engagement: "free" });
    assert.equal(r.status, 400);
    assert.deepEqual((await r.json()).fields, ["service", "engagement"]);
  });

  test("over-long message is rejected", async () => {
    const r = await post({ ...VALID, message: "x".repeat(2001) });
    assert.equal(r.status, 400);
    assert.deepEqual((await r.json()).fields, ["message"]);
  });

  test("honeypot submissions look successful but are not stored", async () => {
    const before = (await stored()).length;
    const r = await post({ ...VALID, website: "http://spam.example" });
    assert.equal(r.status, 201);
    assert.equal((await stored()).length, before);
  });

  test("wrong method, content type, size and JSON are refused", async () => {
    assert.equal((await fetch(base + "/api/contact")).status, 405);
    assert.equal((await post("name=x", { "Content-Type": "application/x-www-form-urlencoded" })).status, 415);
    assert.equal((await post("{not json")).status, 400);
    assert.equal((await post({ ...VALID, message: "x".repeat(20000) })).status, 413);
  });

  test("every option in the contact form is accepted by the server", { skip: NOFORM }, async () => {
    const html = await (await fetch(base + "/index.html")).text();
    const opts = name => [...html.split(`name="${name}"`)[1].split("</select>")[0].matchAll(/value="([^"]+)"/g)].map(m => m[1]);
    assert.deepEqual(opts("service").sort(), [...SERVICES].sort());
    assert.deepEqual(opts("engagement").sort(), [...ENGAGEMENTS].sort());
  });
});

// A run without Chrome would skip every check, prefill and form test, so it fails unless the skip is asked for.
test("Chrome is available for the browser tests, or SKIP_BROWSER=1 says to skip them", () => {
  assert.ok(chromePath || process.env.SKIP_BROWSER === "1", "Chrome not found: set CHROME_PATH, or SKIP_BROWSER=1 to skip the browser tests on purpose");
});

describe("in the browser", { skip: !chromePath && "Chrome not found (set CHROME_PATH)" }, () => {
  let page;
  before(async () => { page = await launch(); });
  const openCheck = async () => {
    await page.js(`document.querySelector('.hero a[data-open-check]').click(); true`);
    assert.equal(await page.js(`document.getElementById("check").open`), true, "the hero button opens the check");
  };

  after(async () => { await page?.close(); });

  // Phone, large phone, tablet, iPad landscape / small laptop, desktop, large desktop.
  for (const [w, h] of [[280, 653], [320, 640], [390, 844], [768, 1024], [1024, 768], [1440, 900], [1920, 1080]]) {
    test(`all pages render at ${w}px without overflow, edge-touching text or script errors`, async () => {
      await page.viewport(w, h);
      for (const p of PAGES) {
        await page.open(`${base}/${p}`);
        const r = await page.js(`({ sw: document.documentElement.scrollWidth, iw: innerWidth, font: [...document.fonts].some(f => f.family.replace(/"/g, "") === "Hanken Grotesk" && f.status === "loaded"), h1: !!document.querySelector("h1"),
          // text that sits flush against the screen edge (lost page margin)
          edge: [...document.querySelectorAll("main h1, main h2, main h3, main p, main a, main li, footer a, footer p")].filter(el => {
            const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
            return r.width && r.height && cs.visibility !== "hidden" && el.closest(".hp") === null && el.closest(".cards, .marquee, .secs, .tabbar") === null && (r.left < 12 || r.right > innerWidth - 12);
          }).slice(0, 3).map(el => el.tagName + ' "' + el.textContent.trim().slice(0, 30) + '"') })`);
        assert.ok(r.sw <= r.iw, `${p} overflows at ${w}px (${r.sw} > ${r.iw})`);
        assert.deepEqual(r.edge, [], `${p} has text touching the screen edge at ${w}px`);
        assert.ok(r.h1, `${p} has no h1`);
        assert.ok(r.font, `${p} display font not loaded`);
        assert.deepEqual(page.errors, [], `${p} threw`);
      }
    });
  }

  test("every visible link and button has readable text contrast", async () => {
    await page.viewport(1440, 900);
    const fails = [];
    for (const p of PAGES) {
      await page.open(`${base}/${p}`);
      fails.push(...await page.js(`(() => {
        const rgb = s => (s.match(/[\\d.]+/g) || []).map(Number);
        const lum = ([r, g, b]) => [r, g, b].map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
        const bg = el => { for (; el; el = el.parentElement) { const c = rgb(getComputedStyle(el).backgroundColor); if (c.length === 3 || (c[3] ?? 1) > 0.5) return c.slice(0, 3); } return [255, 255, 255]; };
        return [...document.querySelectorAll("main a, main button, footer a")].filter(el => el.offsetParent && el.innerText.trim()).map(el => {
          const a = lum(rgb(getComputedStyle(el).color).slice(0, 3)), b = lum(bg(el));
          const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
          return ratio < 4.5 ? "${p}: " + el.innerText.trim().slice(0, 30) + " (" + ratio.toFixed(2) + ")" : null;
        }).filter(Boolean);
      })()`));
    }
    assert.deepEqual(fails, []);
  });

  test("every photo on every page actually loads and renders", async () => {
    await page.viewport(1440, 900);
    const broken = [];
    for (const p of PAGES) {
      await page.open(`${base}/${p}`);
      broken.push(...await page.js(`(async () => {
        const imgs = [...document.images];
        imgs.forEach(i => { i.loading = "eager"; });
        await Promise.all(imgs.map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
        return imgs.filter(i => !i.naturalWidth).map(i => "${p}: " + i.getAttribute("src"));
      })()`));
    }
    assert.deepEqual(broken, []);
  });

  test("mobile menu opens and closes after choosing a link", async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await page.js(`document.querySelector(".menu summary").click()`);
    assert.equal(await page.js(`document.querySelector(".menu").open`), true);
    await page.js(`document.querySelector('.menu-panel a[href="#services"]').dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true }))`);
    assert.equal(await page.js(`document.querySelector(".menu").open`), false);
  });

  test("on phones the call-to-action bar waits until the hero buttons are passed, hides over the swipe rows and the contact section, and opens the check until a result exists", async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    const away = async y => { await page.js(`scrollTo({ top: ${y}, behavior: "instant" }); true`); await page.sleep(300); return page.js(`document.querySelector(".mcta").classList.contains("away")`); };
    assert.equal(await away(0), true, "hidden while hero buttons show");
    assert.equal(await away(`document.getElementById("approach").getBoundingClientRect().top + scrollY + 300`), false, "shown mid-page");
    assert.equal(await away(`document.getElementById("${FORM ? "contact-form" : "contact-mail"}").getBoundingClientRect().top + scrollY`), true, "hidden over the form");
    assert.equal(await away(`document.getElementById("pilots").getBoundingClientRect().top + scrollY + 200`), true, "hidden over the pilots");
    await away(`document.getElementById("approach").getBoundingClientRect().top + scrollY + 300`);
    assert.equal(await page.js(`document.querySelector(".mcta").getAttribute("href")`), "#check", "leads to the check first");
    await page.js(`document.querySelector(".mcta").click(); true`);
    assert.equal(await page.js(`document.getElementById("check").open`), true, "the bar opens the check");
    for (const v of [0, 1, 2, 1, 0, 1, 2]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    assert.deepEqual(await page.js(`[document.querySelector(".mcta").getAttribute("href"), document.querySelector(".mcta").textContent.trim()]`), ["#contact", FORM ? "Send my result" : "Email my result"]);
    await page.js(`document.getElementById("check").close(); document.querySelector(".mcta").click(); true`);
    if (!FORM) {
      assert.equal(await page.js(`document.getElementById("check").open`), true, "Email my result reopens the check");
      const r = await page.js(`(() => { const b = document.querySelector('.ck-mail').getBoundingClientRect(); return [b.height > 0, b.top >= 0 && b.bottom <= innerHeight]; })()`);
      assert.deepEqual(r, [true, true], "the emailed result shows on screen");
    }
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    assert.equal(await page.js(`getComputedStyle(document.querySelector(".mcta")).display`), "none", "no bar on desktop");
  });

  test("contact links prefill the form", { skip: NOFORM }, async () => {
    await page.open(`${base}/index.html?service=ml&engagement=team`);
    assert.deepEqual(await page.js(`[document.getElementById("f-service").value, document.getElementById("f-engagement").value]`), ["ml", "team"]);
    await page.open(`${base}/index.html?service=bogus`);
    assert.equal(await page.js(`document.getElementById("f-service").value`), "unsure", "ignores unknown values");
  });

  test("a service's contact link prefills the form, and links to a service show its tab", { skip: NOFORM }, async () => {
    await page.open(`${base}/index.html`);
    await page.js(`document.querySelector('a[data-service="cloud"]').click(); true`);
    assert.deepEqual(await page.js(`[document.getElementById("f-service").value, document.getElementById("f-engagement").value]`), ["cloud", "pilot"]);
    await page.js(`location.hash = "#ml"; true`);
    await page.sleep(200);
    assert.equal(await page.js(`document.getElementById("ml").hidden`), false);
  });

  test("empty submit flags required fields; fixing them clears the errors", { skip: NOFORM }, async () => {
    await page.open(`${base}/index.html`);
    await page.js(`document.getElementById("contact-form").requestSubmit()`);
    assert.deepEqual(await page.js(`[...document.querySelectorAll('[aria-invalid="true"]')].map(e => e.id)`), ["f-name", "f-email", "f-company"]);
    assert.equal(await page.js(`document.activeElement.id`), "f-name");
    await page.js(`for (const [id, v] of [["f-name","Ada"],["f-email","ada@example.com"],["f-company","AE"]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input")); }`);
    assert.deepEqual(await page.js(`[...document.querySelectorAll('[aria-invalid="true"]')].map(e => e.id)`), []);
  });

  test("a real submission reaches the server and shows success", { skip: NOFORM }, async () => {
    const before = (await stored()).length;
    await page.open(`${base}/index.html?engagement=project`);
    await page.js(`for (const [id, v] of [["f-name","Grace Hopper"],["f-email","grace@example.com"],["f-company","COBOL Ltd"],["f-msg","Modernise a legacy system."]]) document.getElementById(id).value = v; document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(800);
    assert.match(await page.js(`document.getElementById("form-status").innerText`), /Request received/);
    assert.equal(await page.js(`document.getElementById("f-name").value`), "", "form resets");
    const row = (await stored()).at(-1);
    assert.equal((await stored()).length, before + 1);
    assert.deepEqual([row.name, row.engagement, row.service], ["Grace Hopper", "project", "unsure"]);
  });

  test("server-side rejection marks the field and keeps the input", { skip: NOFORM }, async () => {
    await page.open(`${base}/index.html`);
    await page.js(`const s = document.getElementById("f-service"); s.add(new Option("x", "tampered")); s.value = "tampered";
      for (const [id, v] of [["f-name","Ada"],["f-email","ada@example.com"],["f-company","AE"]]) document.getElementById(id).value = v;
      document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(600);
    assert.match(await page.js(`document.getElementById("form-status").innerText`), /check the highlighted fields/i);
    assert.equal(await page.js(`document.getElementById("f-service").getAttribute("aria-invalid")`), "true");
    assert.equal(await page.js(`document.getElementById("f-name").value`), "Ada");
  });

  test("network failure shows a recoverable error and keeps the input", { skip: NOFORM }, async () => {
    await page.open(`${base}/index.html`);
    await page.js(`window.fetch = () => Promise.reject(new TypeError("offline"));
      for (const [id, v] of [["f-name","Ada"],["f-email","ada@example.com"],["f-company","AE"]]) document.getElementById(id).value = v;
      document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(300);
    assert.match(await page.js(`document.getElementById("form-status").innerText`), /not sent/);
    assert.equal(await page.js(`document.getElementById("f-company").value`), "AE");
    assert.equal(await page.js(`document.querySelector('#contact-form button[type="submit"]').disabled`), false, "button re-enabled");
  });

  test("readiness check: six keyboard answers give the hand-worked score, and the result appears with no extra action after the last Next", async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await openCheck();
    const pick = i => page.js(`(() => { const r = document.querySelectorAll('#check-app input[type=radio]')[${i}]; r.checked = true; r.dispatchEvent(new Event("change", { bubbles: true })); document.querySelector('[data-ck=next]').click(); return true; })()`);
    assert.equal(await page.js(`document.querySelector('[data-ck=next]').disabled`), true, "Next waits for an answer");
    await pick(3); // area: finding answers in our files
    for (const v of [3, 2, 2, 2, 1, 3]) await pick(v); // 13 of 18 points = 72
    const r = await page.js(`({ dial: document.querySelector('.ck-dial')?.getAttribute('aria-label'), band: document.querySelector('.ck-band')?.textContent, start: document.querySelector('.ck-start b')?.textContent, gaps: document.querySelectorAll('.ck-gaps li').length, focus: document.activeElement.classList.contains('ck-result'), round: getComputedStyle(document.querySelector('.ck-dial')).borderRadius, ring: getComputedStyle(document.querySelector('.ck-dial')).backgroundImage.includes('conic') })`);
    assert.deepEqual([r.round, r.ring], ["50%", true], "the score dial keeps its ring in every band");
    delete r.round; delete r.ring;
    await page.sleep(1200);
    assert.equal(await page.js(`document.querySelector('.ck-dial b').textContent`), "72", "the count-up lands on the score");
    assert.deepEqual(r, { dial: "Score 72 out of 100", band: "Ready for a focused pilot", start: "Knowledge assistant pilot", gaps: 1, focus: true });
    assert.deepEqual(page.errors, []);
  });

  test("readiness check: Back keeps earlier answers, and Start again clears them", async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    await openCheck();
    await page.js(`document.querySelectorAll('#check-app input')[1].click(); document.querySelector('[data-ck=next]').click(); document.querySelectorAll('#check-app input')[2].click(); document.querySelector('[data-ck=next]').click(); document.querySelector('[data-ck=back]').click(); true`);
    assert.equal(await page.js(`document.querySelectorAll('#check-app input')[2].checked`), true, "answer kept after Back");
    await page.js(`document.querySelector('[data-ck=back]').click(); true`);
    assert.equal(await page.js(`document.querySelector('[data-ck=back]').hidden`), true, "no Back on the first step");
  });

  test("readiness check: Send this to an engineer fills the service, engagement and message in the form", { skip: NOFORM }, async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    for (const v of [0, 1, 2, 1, 0, 1, 2]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); true`);
    const f = await page.js(`({ service: document.getElementById('f-service').value, engagement: document.getElementById('f-engagement').value, msg: document.getElementById('f-msg').value, focus: document.activeElement.id })`);
    assert.equal(f.service, "data");
    assert.equal(f.engagement, "project", "a foundations result starts as a project, not a pilot");
    assert.match(f.msg, /^AI readiness self-check: 39\/100, start with the foundations\.\nArea: Documents and paperwork\. Suggested start: Data foundations sprint\./);
    assert.equal(f.focus, "f-name");
    assert.match(await page.js(`document.getElementById('form-note').textContent`), /Your result is attached/);
  });

  test("every starter pilot's button prefills its service", { skip: NOFORM }, async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    const msg = await page.js(`document.querySelector('#p-docs a[href="#contact"]').click(); document.getElementById('f-msg').value`);
    assert.equal(msg, "We would like to scope the Document AI pilot.");
    const got = await page.js(`[...document.querySelectorAll('.pilot a[href="#contact"]')].map(a => { a.click(); return [a.closest('.pilot').id, document.getElementById('f-service').value, document.getElementById('f-engagement').value]; })`);
    assert.deepEqual(got, [["p-docs", "ai", "pilot"], ["p-support", "ai", "pilot"], ["p-knowledge", "ai", "pilot"], ["p-forecast", "ml", "pilot"], ["p-foundations", "data", "project"], ["p-governance", "compliance", "project"]]);
  });

  test("readiness check: Send keeps a message the visitor already typed, and a later pilot click is added, not hidden", { skip: NOFORM }, async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    await page.js(`document.getElementById('f-msg').value = 'Our invoices take 4 days.'; true`);
    for (const v of [0, 3, 3, 3, 3, 3, 3]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); true`);
    let msg = await page.js(`document.getElementById('f-msg').value`);
    assert.match(msg, /^Our invoices take 4 days\.\n\nAI readiness self-check: 100\/100/);
    await page.js(`document.querySelector('[data-ck=again]').click(); true`);
    assert.equal(await page.js(`document.getElementById('form-note').classList.contains('show')`), false, "Start again clears the attached note");
    for (const v of [0, 3, 3, 3, 3, 3, 3]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); true`);
    msg = await page.js(`document.getElementById('f-msg').value`);
    assert.equal(msg.match(/AI readiness self-check/g).length, 1, "sending twice keeps one summary");
    assert.match(msg, /^Our invoices take 4 days\./);
    await page.js(`document.querySelector('#p-forecast a[href="#contact"]').click(); true`);
    msg = await page.js(`document.getElementById('f-msg').value`);
    assert.match(msg, /\nAlso interested in: Forecasting pilot\.$/);
    assert.equal(await page.js(`document.querySelector('#form-note b').textContent`), "The Forecasting pilot is in your message.", "a later prefill replaces the note with its own");
  });

  test("readiness check: the suggested step links to its pilot card", async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    await openCheck();
    for (const v of [0, 0, 1, 1, 1, 1, 1]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    assert.deepEqual(await page.js(`[document.querySelector('.ck-start b').textContent, document.querySelector('.ck-start a')?.getAttribute('href')]`), ["Data foundations sprint", "#p-foundations"]);
    assert.ok(await page.js(`!!document.querySelector('#p-foundations')`));
    await page.js(`document.querySelector('.ck-start a').click(); true`);
    await page.sleep(400);
    const r = await page.js(`[document.getElementById('check').open, !document.getElementById('pilot-list').hidden, document.querySelector('#p-foundations .pl-more').open, document.getElementById('p-foundations').getBoundingClientRect().top]`);
    assert.deepEqual(r.slice(0, 3), [false, true, true], "the check closes, the pilots tab shows and the card opens");
    assert.ok(r[3] >= 0 && r[3] < 900, `the card is on screen (${r[3]})`);
    assert.deepEqual(page.errors, []);
  });

  test("static hosting (no form endpoint): submit hands the request to email, says nothing is sent yet, and offers the email again and a copy", { skip: NOFORM }, async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html?static`);
    await page.js(`for (const [id, v] of [["f-name","Grace Hopper"],["f-email","grace@example.com"],["f-company","COBOL Ltd"],["f-msg","Modernise a legacy system."]]) document.getElementById(id).value = v; document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(700);
    const r = await page.js(`({ cls: document.getElementById('form-status').className, title: document.querySelector('#form-status b')?.textContent, href: document.querySelector('#form-status a.mailto')?.getAttribute('href'), copy: !!document.querySelector('#form-status button.copy') })`);
    assert.equal(r.title, "One more step: send the email.");
    assert.match(r.cls, /bad/, "not shown as a success");
    assert.ok(r.copy, "copy button offered");
    const u = new URL(r.href);
    assert.equal(u.protocol + u.pathname, "mailto:info@samadhanai.in");
    assert.equal(u.searchParams.get("subject"), "Project enquiry: COBOL Ltd");
    assert.match(u.searchParams.get("body"), /^Name: Grace Hopper\nEmail: grace@example\.com\nCompany: COBOL Ltd\n[\s\S]*Modernise a legacy system\.$/);
  });

  test("after Send my request the answer is on screen and focused, at phone and laptop sizes", { skip: NOFORM }, async () => {
    for (const [w, h] of [[390, 844], [1280, 720]]) {
      await page.viewport(w, h);
      await page.open(`${base}/index.html?static`);
      await page.js(`for (const [id, v] of [["f-name","Grace"],["f-email","g@example.com"],["f-company","COBOL Ltd"]]) document.getElementById(id).value = v; document.getElementById("contact-form").querySelector("button[type=submit]").scrollIntoView({ block: "end", behavior: "instant" }); document.getElementById("contact-form").requestSubmit(); true`);
      await page.sleep(800);
      const r = await page.js(`(() => { const b = document.getElementById("form-status").getBoundingClientRect(); return { top: b.top, bottom: b.bottom, h: innerHeight, focused: document.activeElement.id }; })()`);
      assert.ok(r.top >= 72 && r.bottom <= r.h, `status on screen at ${w}x${h}: ${JSON.stringify(r)}`);
      assert.equal(r.focused, "form-status");
    }
  });

  test("readiness check: Start again takes the old result out of the form, and a long message keeps only the score lines", { skip: NOFORM }, async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    await page.js(`document.getElementById('f-msg').value = 'Hello.'; true`);
    for (const v of [0, 0, 0, 0, 0, 0, 0]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); document.querySelector('[data-ck=again]').click(); true`);
    assert.deepEqual(await page.js(`[document.getElementById('f-msg').value, document.getElementById('f-service').value, document.getElementById('f-engagement').value]`), ["Hello.", "unsure", "unsure"]);
    await page.js(`document.getElementById('f-msg').value = 'x'.repeat(1900); true`);
    for (const v of [0, 0, 0, 0, 0, 0, 0]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); true`);
    const r = await page.js(`({ len: document.getElementById('f-msg').value.length, lines: document.getElementById('f-msg').value.split('\\n').length, note: document.getElementById('form-note').textContent })`);
    assert.ok(r.len <= 2000, `message ${r.len} characters`);
    assert.match(r.note, /shortened to fit your message/);
    // a note typed under the result survives a second Send and a restart
    await page.open(`${base}/index.html`);
    for (const v of [0, 0, 0, 0, 0, 0, 0]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); document.getElementById('f-msg').value += '\\n\\nCall me Tuesday.'; document.querySelector('[data-ck=send]').click(); true`);
    let m = await page.js(`document.getElementById('f-msg').value`);
    assert.equal(m.match(/AI readiness self-check/g).length, 1);
    assert.match(m, /Call me Tuesday\./);
    await page.js(`document.querySelector('#p-forecast a[href="#contact"]').click(); document.querySelector('[data-ck=again]').click(); true`);
    m = await page.js(`document.getElementById('f-msg').value`);
    assert.doesNotMatch(m, /AI readiness self-check/, "restart after a pilot click still removes the result");
    assert.match(m, /Call me Tuesday\.\n+Also interested in: Forecasting pilot\./);
  });

  test("the main button is on the first screen of small and sideways phones, and the menu closes on an outside tap", async () => {
    for (const [w, h] of [[280, 653], [320, 568], [360, 640], [640, 360], [844, 390]]) {
      await page.viewport(w, h);
      await page.open(`${base}/index.html`);
      const b = await page.js(`document.querySelector('.hero .actions .btn').getBoundingClientRect().bottom`);
      assert.ok(b <= h, `hero button bottom ${b} on a ${w}x${h} screen`);
    }
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await page.js(`document.querySelector('.menu').open = true; document.querySelector('h1').click(); true`);
    assert.equal(await page.js(`document.querySelector('.menu').open`), false);
  });

  test("after a successful send the attached note goes and the phone bar leads to the check again", { skip: NOFORM }, async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    for (const v of [0, 1, 2, 1, 0, 1, 2]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.js(`document.querySelector('[data-ck=send]').click(); for (const [id, v] of [["f-name","Grace Hopper"],["f-email","grace@example.com"],["f-company","COBOL Ltd"]]) document.getElementById(id).value = v; document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(900);
    const r = await page.js(`({ note: document.getElementById('form-note').classList.contains('show'), status: document.querySelector('#form-status b')?.textContent, bar: document.querySelector('.mcta').getAttribute('href') })`);
    assert.deepEqual(r, { note: false, status: "Request received.", bar: "#check" });
  });

  test("no request leaves the site on load, the privacy page is linked, and on static hosting the button says it writes an email", async () => {
    for (const f of PAGES) assert.doesNotMatch(await readFile(new URL(`../public/${f}`, import.meta.url), "utf8"), /fonts\.googleapis|fonts\.gstatic/, f);
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html?static`);
    if (FORM) assert.equal(await page.js(`document.querySelector('#contact-form button[type=submit]').textContent.trim()`), "Write the email for me");
    assert.equal(await page.js(`[...document.querySelectorAll('a[href="privacy.html"]')].length >= 2`), true);
    assert.equal(await page.js(`performance.getEntriesByType('resource').filter(e => !e.name.startsWith(location.origin)).length`), 0);
  });
  test("with the form off, the contact section is an email card and the check emails its result without opening a mail app here", { skip: FORM && "the contact form is on" }, async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await openCheck();
    const card = await page.js(`document.querySelector('#contact-mail a.btn').getAttribute('href')`);
    assert.equal(card, "mailto:info@samadhanai.in?subject=Project%20enquiry");
    for (const v of [3, 3, 2, 2, 2, 1, 3]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    assert.equal(await page.js(`document.querySelector('[data-ck=send]').textContent.trim()`), "Email this to an engineer");
    await page.js(`document.querySelector('[data-ck=send]').click(); true`);
    const r = await page.js(`({ href: document.querySelector('.ck-mail').dataset.href, said: document.querySelector('.ck-mail').textContent, url: location.href })`);
    const u = new URL(r.href);
    assert.equal(u.protocol + u.pathname, "mailto:info@samadhanai.in");
    assert.equal(u.searchParams.get("subject"), "AI readiness check: 72/100");
    assert.match(u.searchParams.get("body"), /^AI readiness self-check: 72\/100[\s\S]*Suggested start: Knowledge assistant pilot[\s\S]*Name:\nCompany:/);
    assert.match(r.said, /Nothing reaches us until you send it/);
    assert.equal(await page.js(`document.querySelector('.ck-mail .ck-copy')?.textContent`), "Copy my result", "a fallback for webmail users");
    await page.js(`navigator.clipboard.writeText = () => Promise.reject(new Error("no clipboard")); document.querySelector('.ck-mail .ck-copy').click(); true`);
    await page.sleep(100);
    assert.match(await page.js(`document.querySelector('.ck-mail .ck-text')?.value || ""`), /^AI readiness self-check: 72\/100/, "with no clipboard the result shows, to copy by hand");
    for (const [w, h] of [[320, 568], [844, 390]]) {
      await page.viewport(w, h);
      await page.js(`scrollTo(0, 0); document.querySelector('[data-ck=send]').click(); true`);
      const b = await page.js(`(() => { const r = document.querySelector('.ck-mail').getBoundingClientRect(); return [r.top, r.bottom]; })()`);
      assert.ok(b[0] >= 0 && b[1] <= h && b[1] > b[0], `status on screen at ${w}x${h}: ${b}`);
    }
    await page.viewport(390, 844);
    assert.ok(!r.url.startsWith("mailto:"), "the test browser stays on the page");
    await page.js(`document.querySelector('[data-ck=again]').click(); true`);
    assert.deepEqual(page.errors, []);
  });
  test("with the form off, every contact button is its own email naming the pilot, service or ask it carries", { skip: FORM && "the contact form is on" }, async () => {
    const html = await (await fetch(base + "/index.html")).text();
    const links = [...html.matchAll(/<a [^>]*data-mail[^>]*>/g)].map(m => m[0]);
    assert.ok(links.length >= 20, `${links.length} email buttons`);
    assert.doesNotMatch(html, /<a class="[^"]*" href="#contact"/, "no button still jumps to the contact section");
    for (const a of links) {
      const u = new URL(a.match(/href="([^"]+)"/)[1].replaceAll("&amp;", "&"));
      assert.equal(u.protocol + u.pathname, "mailto:info@samadhanai.in", a);
      const subject = u.searchParams.get("subject"), body = u.searchParams.get("body");
      assert.ok(subject && body.includes("Name:"), a);
      const pilot = a.match(/data-pilot="([^"]+)"/)?.[1];
      if (pilot) assert.equal(subject, pilot);
      if (/data-ask=/.test(a)) assert.equal(subject, "Security questions");
    }
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    const y = await page.js(`scrollY`);
    await page.js(`document.querySelector('#p-forecast a[data-mail]').click(); true`);
    assert.equal(await page.js(`scrollY`), y, "the click does not travel the page");
    assert.equal(await page.js(`location.protocol`), "http:", "the test browser stays on the page");
    const bar = await page.js(`(() => { const b = document.querySelector('.mailbar.show'); if (!b) return null; const r = b.getBoundingClientRect(); return { text: b.innerText, top: r.top, bottom: r.bottom }; })()`);
    assert.ok(bar, "the click answers on the page");
    assert.match(bar.text, /No email app\? Write to info@samadhanai\.in/);
    assert.match(bar.text, /Copy address/);
    assert.ok(bar.top >= 0 && bar.bottom <= 844, `bar on screen: ${bar.top}-${bar.bottom}`);
    const industry = await page.js(`document.querySelector('.ind a[data-mail]').getAttribute('href')`);
    assert.match(decodeURIComponent(industry.replaceAll("&amp;", "&")), /subject=Banking, NBFC & insurance: use case/, "industry buttons name the industry");
  });

  test("the readiness check dialog closes on Escape and gives focus back to the button that opened it, and #check opens it on arrival", async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    await openCheck();
    await page.js(`document.querySelectorAll('#check-app .ck-opt')[1].click(); document.querySelector('.ck-honest').click(); true`);
    assert.equal(await page.js(`document.getElementById('check').open`), true, "clicks inside the check keep it open");
    await page.js(`document.querySelector('#check-app input').focus(); document.getElementById('check').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); document.getElementById('check').requestClose ? document.getElementById('check').requestClose() : document.getElementById('check').close(); true`);
    await page.sleep(100);
    assert.deepEqual(await page.js(`[document.getElementById('check').open, document.activeElement.matches('.hero a[data-open-check]')]`), [false, true]);
    await page.open(`${base}/index.html#check`);
    assert.equal(await page.js(`document.getElementById('check').open`), true, "a #check link from elsewhere opens it");
    await page.js(`document.querySelector('[data-close-check]').click(); true`);
    assert.equal(await page.js(`document.getElementById('check').open`), false, "the close button closes it");
    await page.open(`${base}/index.html#industries`);
    assert.equal(await page.js(`document.getElementById('industries').hidden`), false, "a link to a tab panel shows it");
    await page.open(`${base}/index.html#cloud`);
    assert.equal(await page.js(`document.getElementById('cloud').hidden`), false, "a link to a service shows its tab");
    assert.deepEqual(page.errors, []);
  });

  test("the check dialog header stays pinned at the top while its body scrolls, at laptop and phone sizes", async () => {
    for (const [w, h] of [[1440, 900], [390, 844]]) {
      await page.viewport(w, h);
      await page.open(`${base}/index.html`);
      await openCheck();
      const r = await page.js(`(() => { const d = document.getElementById('check'), hd = d.querySelector('.dlg-head'); d.scrollTop = 100000; const dt = d.getBoundingClientRect().top, ht = hd.getBoundingClientRect(); return { pos: getComputedStyle(hd).position, scrolled: d.scrollTop, gap: Math.abs(ht.top - dt), vis: ht.height > 0 }; })()`);
      assert.equal(r.pos, "sticky");
      assert.ok(r.vis);
      if (r.scrolled > 0) assert.ok(r.gap < 2, `header ${r.gap}px from the dialog top at ${w}px`);
    }
    assert.deepEqual(page.errors, []);
  });

  test("an early result shows the first of three stages, not a low mark, and the email still carries the score", async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await openCheck();
    for (const v of [0, 0, 0, 0, 0, 0, 0]) await page.js(`document.querySelectorAll('#check-app input')[${v}].click(); document.querySelector('[data-ck=next]').click(); true`);
    await page.sleep(300);
    const r = await page.js(`({ dial: document.querySelector('.ck-dial').textContent.replace(/\\s+/g, ' '), label: document.querySelector('.ck-dial').getAttribute('aria-label') })`);
    assert.deepEqual({ ...r, dial: r.dial.trim() }, { dial: "Step 1of 3 stages", label: "Stage 1 of 3: foundations" });
    if (!FORM) {
      await page.js(`document.querySelector('[data-ck=send]').click(); true`);
      assert.equal(new URL(await page.js(`document.querySelector('.ck-mail').dataset.href`)).searchParams.get("subject"), "AI readiness check: 0/100");
    }
    assert.deepEqual(page.errors, []);
  });

  test("the hero console plays a run, stops for a person to approve, ends on its pilot, and the visitor can pick another run", async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await page.sleep(3200);
    const r = await page.js(`({ approve: !!document.querySelector('.con-approve'), jc: getComputedStyle(document.querySelector('.foot-meta')).justifyContent, over: document.documentElement.scrollWidth > innerWidth })`);
    assert.equal(r.approve, true, "the run waits on Approve");
    assert.match(r.jc, /flex-start|start|normal/);
    assert.equal(r.over, false);
    await page.js(`document.querySelector('.con-approve').focus(); document.querySelector('.con-approve').click(); true`);
    await page.sleep(1000);
    assert.equal(await page.js(`document.querySelector('.con-cta')?.getAttribute('href')`), "#p-docs", "the run ends on its pilot card");
    assert.equal(await page.js(`document.activeElement.className`), "con-cta", "focus moves to the pilot link, not the page");
    await page.js(`document.querySelector('.con-chips [data-run="forecast"]').click(); true`);
    await page.sleep(400);
    assert.deepEqual(await page.js(`[document.querySelector('.con-agent').textContent, document.querySelector('.con-chips [data-run="forecast"]').getAttribute('aria-pressed')]`), ["Forecasting agent", "true"]);
    assert.deepEqual(page.errors, []);
  });

  test("on phones the security questionnaire button sits under its heading, not on it", async () => {
    for (const w of [320, 390]) {
      await page.viewport(w, 800);
      await page.open(`${base}/index.html`);
      const r = await page.js(`(() => { const h = document.querySelector('.sec-cta h3').getBoundingClientRect(), b = document.querySelector('.sec-cta .btn').getBoundingClientRect(); return { below: b.top >= h.bottom - 1 }; })()`);
      assert.equal(r.below, true, `overlap at ${w}px`);
    }
  });

  test("a slow second click on the same spot does not answer the next question unread", async () => {
    await page.viewport(390, 844);
    await page.open(`${base}/index.html`);
    await openCheck();
    await page.sleep(500);
    const tap = () => page.js(`document.querySelectorAll('#check-app .ck-opt')[0].dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 })); true`);
    await tap();
    await page.sleep(300);
    assert.match(await page.js(`document.querySelector('.ck-count').textContent`), /Question 1 of 6/, "the first click answered and moved on");
    await tap();
    await page.sleep(500);
    assert.match(await page.js(`document.querySelector('.ck-count').textContent`), /Question 1 of 6/, "the second click, 80 ms after the step appeared, was ignored");
    assert.equal(await page.js(`document.querySelector('#check-app input:checked')`), null);
  });

  test("tabs work by keyboard: arrows move between tabs and show their panel", async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    const r = await page.js(`(() => { document.getElementById('tab-ai').focus(); document.querySelector('.svc-tabs [role=tablist]').dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true }));
      return [document.activeElement.id, document.getElementById('ml').hidden, document.getElementById('ai').hidden]; })()`);
    assert.deepEqual(r, ["tab-ml", false, true]);
  });

  test("the home page is short: at most 7 screens on a laptop and 12 on a phone", async () => {
    for (const [w, h, max] of [[1440, 900, 7], [390, 844, 12]]) {
      await page.viewport(w, h);
      await page.open(`${base}/index.html`);
      const screens = await page.js(`document.documentElement.scrollHeight`) / h;
      assert.ok(screens <= max, `${screens.toFixed(1)} screens at ${w}x${h}, at most ${max}`);
    }
  });

  test("the 404 page keeps its styles and links at any depth", async () => {
    const res = await fetch(`${base}/a/b/c`);
    assert.equal(res.status, 404);
    const html = await res.text();
    assert.match(html, /href="\/styles\.css"/);
    assert.doesNotMatch(html, /(href|src)="(?![\/#]|https?:|mailto:|tel:|data:)/, "no relative links left");
  });
});
