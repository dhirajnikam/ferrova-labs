// Tidewell Labs site server: serves ./public and accepts contact requests.
// Run: node server.mjs   (PORT=8080 node server.mjs to change port)
// Submissions are appended to ./data/submissions.jsonl, one JSON object per line.
// ponytail: file-based store and no rate limiting; swap appendFile for email/CRM and add a rate limit before heavy public traffic.
import { createServer } from "node:http";
import { readFile, appendFile, mkdir } from "node:fs/promises";
import { join, normalize, extname, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = dirname(fileURLToPath(import.meta.url));
const PUBLIC = join(ROOT, "public");
const DATA_FILE = process.env.DATA_FILE || join(ROOT, "data", "submissions.jsonl");
const MAX_BODY = 16 * 1024;

const TYPES = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml", ".ico": "image/x-icon", ".png": "image/png", ".webp": "image/webp", ".txt": "text/plain; charset=utf-8" };
export const SERVICES = ["ai", "engineering", "design", "strategy", "cloud", "enterprise", "quality", "support", "unsure"];
export const ENGAGEMENTS = ["pilot", "project", "team", "unsure"];
export const PRODUCTS = ["none", "salesbot", "supportdesk", "docflow", "pulse", "fieldops"];
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function validate(b) {
  const s = v => (typeof v === "string" ? v.trim() : "");
  const out = { name: s(b.name), email: s(b.email), company: s(b.company), service: s(b.service), engagement: s(b.engagement), product: s(b.product) || "none", message: s(b.message) };
  const bad = [];
  if (!out.name || out.name.length > 120) bad.push("name");
  if (!EMAIL.test(out.email) || out.email.length > 254) bad.push("email");
  if (!out.company || out.company.length > 160) bad.push("company");
  if (!SERVICES.includes(out.service)) bad.push("service");
  if (!ENGAGEMENTS.includes(out.engagement)) bad.push("engagement");
  if (!PRODUCTS.includes(out.product)) bad.push("product");
  if (out.message.length > 2000) bad.push("message");
  return { out, bad };
}

const json = (res, code, obj) => { res.writeHead(code, { "Content-Type": "application/json" }); res.end(JSON.stringify(obj)); };

async function contact(req, res) {
  if (req.method !== "POST") { res.setHeader("Allow", "POST"); return json(res, 405, { error: "Use POST." }); }
  if (!(req.headers["content-type"] || "").includes("application/json")) return json(res, 415, { error: "Send JSON." });
  let size = 0; const chunks = [];
  for await (const c of req) { size += c.length; if (size > MAX_BODY) return json(res, 413, { error: "Request too large." }); chunks.push(c); }
  let body;
  try { body = JSON.parse(Buffer.concat(chunks).toString("utf8")); } catch { return json(res, 400, { error: "Invalid JSON.", fields: [] }); }
  if (!body || typeof body !== "object") return json(res, 400, { error: "Invalid request.", fields: [] });
  if (body.website) return json(res, 201, { ok: true }); // honeypot: bots fill the hidden field; pretend success, store nothing
  const { out, bad } = validate(body);
  if (bad.length) return json(res, 400, { error: "Some fields are missing or invalid.", fields: bad });
  await mkdir(dirname(DATA_FILE), { recursive: true });
  await appendFile(DATA_FILE, JSON.stringify({ ...out, receivedAt: new Date().toISOString() }) + "\n");
  return json(res, 201, { ok: true });
}

async function serveFile(res, file, code = 200) {
  const body = await readFile(file);
  res.writeHead(code, { "Content-Type": TYPES[extname(file)] || "application/octet-stream" });
  res.end(body);
}

export function createSite() {
  return createServer(async (req, res) => {
    try {
      const url = new URL(req.url, "http://x");
      if (url.pathname === "/api/contact") return await contact(req, res);
      if (req.method !== "GET" && req.method !== "HEAD") return json(res, 405, { error: "Method not allowed." });
      let path = decodeURIComponent(url.pathname);
      if (path.endsWith("/")) path += "index.html";
      const file = normalize(join(PUBLIC, path));
      if (!file.startsWith(PUBLIC + "/") || !TYPES[extname(file)]) return await serveFile(res, join(PUBLIC, "404.html"), 404);
      try { await serveFile(res, file); }
      catch { await serveFile(res, join(PUBLIC, "404.html"), 404); }
    } catch (err) {
      console.error(err);
      if (!res.headersSent) json(res, 500, { error: "Server error." });
    }
  });
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const port = Number(process.env.PORT) || 8080;
  createSite().listen(port, () => console.log(`Tidewell Labs running at http://localhost:${port}`));
}
