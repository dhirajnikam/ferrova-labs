// Minimal headless-Chrome driver over the DevTools protocol (no dependencies).
import { spawn } from "node:child_process";
import { mkdtemp, readFile, rm } from "node:fs/promises";
import { existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const CANDIDATES = [
  process.env.CHROME_PATH,
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
].filter(Boolean);
export const chromePath = CANDIDATES.find(p => existsSync(p));
const sleep = ms => new Promise(r => setTimeout(r, ms));

export async function launch() {
  const dir = await mkdtemp(join(tmpdir(), "tl-chrome-"));
  const proc = spawn(chromePath, ["--headless=new", "--enable-automation", "--remote-debugging-port=0", "--hide-scrollbars", "--no-first-run", `--user-data-dir=${dir}`, "about:blank"], { stdio: "ignore" });
  let port;
  for (let i = 0; i < 80 && !port; i++) {
    await sleep(100);
    try { port = (await readFile(join(dir, "DevToolsActivePort"), "utf8")).split("\n")[0]; } catch {}
  }
  if (!port) throw new Error("Chrome did not start");
  const targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  const ws = new WebSocket(targets.find(t => t.type === "page").webSocketDebuggerUrl);
  await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = bad; });
  let id = 0; const pending = new Map(); const errors = [];
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    if (m.method === "Runtime.exceptionThrown") errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  };
  const cmd = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await cmd("Runtime.enable");
  await cmd("Page.enable");

  const page = {
    errors,
    async js(expression) {
      const r = await cmd("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
      if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || "eval failed");
      return r.result.result.value;
    },
    async viewport(width, height, mobile = width < 700) {
      await cmd("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile });
    },
    async open(url) {
      errors.length = 0;
      await cmd("Page.navigate", { url });
      for (let i = 0; i < 100; i++) { await sleep(100); if (await page.js("document.readyState") === "complete") break; }
      await page.js("document.fonts.ready.then(() => true)");
    },
    async screenshot() { return Buffer.from((await cmd("Page.captureScreenshot", { format: "png" })).result.data, "base64"); },
    sleep,
    async close() { ws.close(); proc.kill(); await sleep(200); await rm(dir, { recursive: true, force: true }); },
  };
  return page;
}
