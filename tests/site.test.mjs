// Run: npm test   (or: node --test tests/)
import { test, describe, before, after } from "node:test";
import assert from "node:assert/strict";
import { mkdtemp, readFile, readdir } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

const DATA_FILE = join(await mkdtemp(join(tmpdir(), "tl-data-")), "submissions.jsonl");
process.env.DATA_FILE = DATA_FILE;
const { createSite, SERVICES, ENGAGEMENTS, PRODUCTS } = await import("../server.mjs");
const { launch, chromePath } = await import("./browser.mjs");

const PAGES = (await readdir(new URL("../public/", import.meta.url))).filter(f => f.endsWith(".html"));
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
    assert.ok(PAGES.length >= 6, `expected at least 6 pages, found ${PAGES}`);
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
        const target = pathAndQuery.split("?")[0] || p;
        if (!ids[target]) { broken.push(`${p} → ${href} (no page)`); continue; }
        if (hash && !ids[target].has(hash)) broken.push(`${p} → ${href} (no #${hash})`);
      }
    }
    assert.deepEqual(broken, []);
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

  const PRACTICES = ["strategy", "design", "engineering", "ai-data", "cloud", "enterprise", "quality", "support"];

  test("every page's main navigation starts Home, Services and has one link to the contact page", async () => {
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const cls of ["nav", "menu-panel"]) {
        const nav = html.match(new RegExp(`<nav class="${cls}"[^>]*>([\\s\\S]*?)<\\/nav>`))[1];
        assert.match(nav, /^\s*<a href="index\.html"[^>]*>Home<\/a><a href="services\.html"/, `${p} ${cls}: should start Home, Services`);
        assert.equal(nav.match(/href="contact\.html"/g).length, 1, `${p} ${cls}: Contact and Start a project both link to contact.html`);
      }
    }
  });

  test("the homepage leads with what we do: all eight practices, before products", async () => {
    const html = await (await fetch(`${base}/index.html`)).text();
    const cards = [...html.matchAll(/<a class="practice" href="services\.html#([\w-]+)">/g)].map(m => m[1]);
    assert.deepEqual(cards, PRACTICES);
    assert.ok(html.indexOf('id="what-title"') < html.indexOf('id="prod-title"'), "practices must come before products");
    assert.ok(html.indexOf('id="what-title"') < html.indexOf('id="lab-title"'), "practices must come before the demo");
    for (const id of PRACTICES) assert.match(html, new RegExp(`class="hero-chips"[\\s\\S]*href="services\\.html#${id}"`), `hero chip for ${id}`);
  });

  test("every practice has its own photo with a description, on the homepage and the services page", async () => {
    const home = await (await fetch(`${base}/index.html`)).text();
    const svc = await (await fetch(`${base}/services.html`)).text();
    const srcs = new Set();
    for (const id of PRACTICES) {
      const card = home.match(new RegExp(`<a class="practice" href="services\\.html#${id}">([\\s\\S]*?)</a>`))[1];
      const img = card.match(/<img\b[^>]*>/)[0];
      assert.match(img, /\salt="[^"]{12,}"/, `${id}: practice photo needs a real description`);
      srcs.add(img.match(/\ssrc="([^"]+)"/)[1]);
      const sec = svc.match(new RegExp(`<section class="svc-sec" id="${id}"[\\s\\S]*?</section>`))[0];
      assert.ok(sec.includes(img.match(/\ssrc="([^"]+)"/)[1]), `${id}: services section should use the same photo as the homepage card`);
    }
    assert.equal(srcs.size, PRACTICES.length, "each practice needs a different photo");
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

  test("every page links to every main section of the site", async () => {
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const target of ["index.html", "products.html", "salesbot.html", "services.html", "ai.html", "about.html", "contact.html"])
        assert.ok(html.includes(`href="${target}`), `${p} is missing a link to ${target}`);
    }
  });

  test("unknown URL returns the 404 page", async () => {
    const r = await fetch(base + "/does-not-exist");
    assert.equal(r.status, 404);
    assert.match(await r.text(), /Lost page/);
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

  test("every option in the contact form is accepted by the server", async () => {
    const html = await (await fetch(base + "/contact.html")).text();
    const opts = name => [...html.split(`name="${name}"`)[1].split("</select>")[0].matchAll(/value="([^"]+)"/g)].map(m => m[1]);
    assert.deepEqual(opts("service").sort(), [...SERVICES].sort());
    assert.deepEqual(opts("engagement").sort(), [...ENGAGEMENTS].sort());
    assert.deepEqual(opts("product").sort(), [...PRODUCTS].sort());
  });

  test("unknown product is rejected; missing product defaults to none", async () => {
    const r = await post({ ...VALID, product: "free-stuff" });
    assert.equal(r.status, 400);
    assert.deepEqual((await r.json()).fields, ["product"]);
    assert.equal((await post(VALID)).status, 201);
    assert.equal((await stored()).at(-1).product, "none");
  });

  test("every product demo link names a product the server accepts", async () => {
    for (const p of PAGES) {
      const html = await (await fetch(`${base}/${p}`)).text();
      for (const [, v] of html.matchAll(/contact\.html\?[^"]*product=([a-z]+)/g)) assert.ok(PRODUCTS.includes(v), `${p}: product=${v}`);
    }
  });
});

describe("in the browser", { skip: !chromePath && "Chrome not found (set CHROME_PATH)" }, () => {
  let page;
  before(async () => { page = await launch(); });
  after(async () => { await page?.close(); });

  // Phone, large phone, tablet, iPad landscape / small laptop, desktop, large desktop.
  for (const [w, h] of [[320, 640], [390, 844], [768, 1024], [1024, 768], [1440, 900], [1920, 1080]]) {
    test(`all pages render at ${w}px without overflow, edge-touching text or script errors`, async () => {
      await page.viewport(w, h);
      for (const p of PAGES) {
        await page.open(`${base}/${p}`);
        const r = await page.js(`({ sw: document.documentElement.scrollWidth, iw: innerWidth, font: document.fonts.check('800 16px "Archivo"'), h1: !!document.querySelector("h1"),
          // text that sits flush against the screen edge (lost page margin)
          edge: [...document.querySelectorAll("main h1, main h2, main h3, main p, main a, main li, footer a, footer p")].filter(el => {
            const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
            return r.width && r.height && cs.visibility !== "hidden" && el.closest(".hp") === null && (r.left < 12 || r.right > innerWidth - 12);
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
    await page.js(`document.querySelector('.menu-panel a[href="services.html"]').dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true }))`);
    assert.equal(await page.js(`document.querySelector(".menu").open`), false);
  });

  test("demo tabs switch by click and arrow keys", async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/index.html`);
    await page.js(`document.getElementById("t-doc").click()`);
    assert.deepEqual(await page.js(`[document.getElementById("t-doc").getAttribute("aria-selected"), document.getElementById("p-doc").hidden, document.getElementById("p-agent").hidden]`), ["true", false, true]);
    await page.js(`document.getElementById("t-doc").dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }))`);
    assert.deepEqual(await page.js(`[document.activeElement.id, document.getElementById("p-app").hidden]`), ["t-app", false]);
    await page.js(`document.getElementById("t-app").dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }))`);
    assert.equal(await page.js(`document.activeElement.id`), "t-agent", "wraps around");
  });

  test("contact links prefill the form", async () => {
    await page.open(`${base}/contact.html?service=cloud&engagement=team`);
    assert.deepEqual(await page.js(`[document.getElementById("f-service").value, document.getElementById("f-engagement").value]`), ["cloud", "team"]);
    await page.open(`${base}/contact.html?service=bogus`);
    assert.equal(await page.js(`document.getElementById("f-service").value`), "unsure", "ignores unknown values");
  });

  test("product demo links prefill the product", async () => {
    await page.open(`${base}/contact.html?product=salesbot&engagement=unsure`);
    assert.equal(await page.js(`document.getElementById("f-product").value`), "salesbot");
  });

  test("SalesBot demo: qualifies the visitor and books a meeting", async () => {
    await page.viewport(1440, 900);
    await page.open(`${base}/salesbot.html`);
    const click = async label => {
      await page.sleep(800);
      const ok = await page.js(`(() => { const b = [...document.querySelectorAll(".sb-choices button")].find(b => b.textContent === ${JSON.stringify(label)}); if (!b) return false; b.click(); return true; })()`);
      assert.ok(ok, `choice "${label}" not offered`);
    };
    await click("How much does it cost?");
    await click("10–100 people");
    await page.sleep(800);
    assert.equal(await page.js(`document.querySelector('[data-lead="status"]').textContent`), "Qualified · Growth");
    await click("Yes, book a call");
    await click("Wed 14:30");
    await page.sleep(800);
    assert.equal(await page.js(`document.querySelector('[data-lead="status"]').textContent`), "Meeting booked");
    assert.match(await page.js(`document.querySelector(".sb-log").innerText`), /Booked!/);
    await page.js(`document.querySelector("[data-reset]").click()`);
    await page.sleep(800);
    assert.equal(await page.js(`document.querySelector('[data-lead="status"]').textContent`), "New visitor", "restart resets the lead");
    assert.equal(await page.js(`document.querySelectorAll(".sb-log .msg").length`), 1, "restart clears the chat");
  });

  test("empty submit flags required fields; fixing them clears the errors", async () => {
    await page.open(`${base}/contact.html`);
    await page.js(`document.getElementById("contact-form").requestSubmit()`);
    assert.deepEqual(await page.js(`[...document.querySelectorAll('[aria-invalid="true"]')].map(e => e.id)`), ["f-name", "f-email", "f-company"]);
    assert.equal(await page.js(`document.activeElement.id`), "f-name");
    await page.js(`for (const [id, v] of [["f-name","Ada"],["f-email","ada@example.com"],["f-company","AE"]]) { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event("input")); }`);
    assert.deepEqual(await page.js(`[...document.querySelectorAll('[aria-invalid="true"]')].map(e => e.id)`), []);
  });

  test("a real submission reaches the server and shows success", async () => {
    const before = (await stored()).length;
    await page.open(`${base}/contact.html?engagement=project`);
    await page.js(`for (const [id, v] of [["f-name","Grace Hopper"],["f-email","grace@example.com"],["f-company","COBOL Ltd"],["f-msg","Modernise a legacy system."]]) document.getElementById(id).value = v; document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(800);
    assert.match(await page.js(`document.getElementById("form-status").innerText`), /Request received/);
    assert.equal(await page.js(`document.getElementById("f-name").value`), "", "form resets");
    const row = (await stored()).at(-1);
    assert.equal((await stored()).length, before + 1);
    assert.deepEqual([row.name, row.engagement, row.service], ["Grace Hopper", "project", "unsure"]);
  });

  test("server-side rejection marks the field and keeps the input", async () => {
    await page.open(`${base}/contact.html`);
    await page.js(`const s = document.getElementById("f-service"); s.add(new Option("x", "tampered")); s.value = "tampered";
      for (const [id, v] of [["f-name","Ada"],["f-email","ada@example.com"],["f-company","AE"]]) document.getElementById(id).value = v;
      document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(600);
    assert.match(await page.js(`document.getElementById("form-status").innerText`), /check the highlighted fields/i);
    assert.equal(await page.js(`document.getElementById("f-service").getAttribute("aria-invalid")`), "true");
    assert.equal(await page.js(`document.getElementById("f-name").value`), "Ada");
  });

  test("network failure shows a recoverable error and keeps the input", async () => {
    await page.open(`${base}/contact.html`);
    await page.js(`window.fetch = () => Promise.reject(new TypeError("offline"));
      for (const [id, v] of [["f-name","Ada"],["f-email","ada@example.com"],["f-company","AE"]]) document.getElementById(id).value = v;
      document.getElementById("contact-form").requestSubmit(); true`);
    await page.sleep(300);
    assert.match(await page.js(`document.getElementById("form-status").innerText`), /not sent/);
    assert.equal(await page.js(`document.getElementById("f-company").value`), "AE");
    assert.equal(await page.js(`document.querySelector('#contact-form button[type="submit"]').disabled`), false, "button re-enabled");
  });
});
