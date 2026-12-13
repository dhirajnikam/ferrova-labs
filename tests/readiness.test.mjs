// Properties of the readiness score (public/readiness.js), checked over every possible set of answers: 5 areas x 4^6 answer sets.
import { test } from "node:test";
import assert from "node:assert/strict";
import { AREAS, QUESTIONS, BANDS, SETTLE, MAX_POINTS, score, band, result, summary } from "../public/readiness.js";

const ids = QUESTIONS.map(q => q.id);
function* allAnswers() {
  for (let n = 0; n < 4 ** ids.length; n++) {
    const a = {}; let k = n;
    for (const id of ids) { a[id] = k % 4; k = Math.floor(k / 4); }
    yield a;
  }
}
// The services the server accepts; site.test.mjs checks the form offers exactly these whenever the form is on.
const { SERVICES } = await import("../server.mjs");
const formServices = [...SERVICES];

test("hand-worked cases: all lowest 0, all highest 100, a mixed set 39 and 72", () => {
  const all = v => Object.fromEntries(ids.map(id => [id, v]));
  assert.equal(score(all(0)), 0);
  assert.equal(score(all(3)), 100);
  // 1+2+1+0+1+2 = 7 of 18 points = 38.9 -> 39, foundations, data gap first
  const mixed = { data: 1, process: 2, metric: 1, owner: 0, rules: 1, tech: 2 };
  assert.equal(score(mixed), 39);
  assert.equal(result("documents", mixed).band, "foundations");
  assert.equal(result("documents", mixed).start.service, "data");
  assert.equal(result("documents", mixed).start.name, "Data foundations sprint");
  // 3+2+2+2+1+3 = 13 of 18 = 72.2 -> 72, pilot, forecasting start
  const good = { data: 3, process: 2, metric: 2, owner: 2, rules: 1, tech: 3 };
  assert.equal(score(good), 72);
  assert.deepEqual([result("forecast", good).band, result("forecast", good).start.service], ["pilot", "ml"]);
  assert.deepEqual(result("forecast", good).gaps.map(g => g.id), ["rules"]);
});

test("precondition: no score or result until all six questions have a valid answer", () => {
  assert.equal(score({}), null);
  assert.equal(score(null), null);
  for (const id of ids) {
    const a = Object.fromEntries(ids.map(i => [i, 2]));
    for (const bad of [undefined, -1, 4, 1.5, "2", null]) { a[id] = bad; assert.equal(score(a), null, `${id}=${bad}`); assert.equal(result("ai", a), null); assert.equal(summary("ai", a), ""); }
  }
});

test("postcondition: score is round(100 x points / 18), an integer 0..100, and band follows the 40 and 75 cut-offs", () => {
  assert.equal(MAX_POINTS, 18);
  for (const a of allAnswers()) {
    const pts = ids.reduce((s, id) => s + a[id], 0), s = score(a);
    assert.equal(s, Math.round((100 * pts) / 18));
    assert.ok(Number.isInteger(s) && s >= 0 && s <= 100);
    assert.equal(band(s), s >= 75 ? "scale" : s >= 40 ? "pilot" : "foundations");
  }
});

test("invariant: raising any one answer never lowers the score", () => {
  for (const a of allAnswers()) {
    const s = score(a);
    for (const id of ids) if (a[id] < 3) assert.ok(score({ ...a, [id]: a[id] + 1 }) >= s, `${JSON.stringify(a)} +${id}`);
  }
});

test("invariant: every result names a first step whose service exists in the contact form, and gaps are exactly the answers worth 0 or 1", () => {
  assert.ok(formServices.length > 3, "found the form's service list");
  for (const a of allAnswers()) for (const { id: area } of AREAS) {
    const r = result(area, a);
    assert.ok(formServices.includes(r.start.service), `${area} ${JSON.stringify(a)} -> ${r.start.service}`);
    assert.ok(r.start.name);
    assert.deepEqual(r.gaps.map(g => g.id), ids.filter(id => a[id] <= 1));
  }
});

test("postcondition: a result always explains itself: gaps when any answer is 0 or 1, otherwise the answers worth 2 as next steps, and a foundations band starts as a project", () => {
  for (const a of allAnswers()) {
    const r = result("documents", a);
    const low = ids.filter(id => a[id] <= 1), two = ids.filter(id => a[id] === 2);
    assert.deepEqual(r.next.map(n => n.id), low.length ? [] : two);
    if (r.score < 100) assert.ok(r.gaps.length + r.next.length > 0, `score ${r.score} with nothing to explain it`);
    assert.equal(r.engagement, r.band === "foundations" ? "project" : "pilot");
  }
  const allTwo = Object.fromEntries(ids.map(id => [id, 2]));
  assert.equal(score(allTwo), 67);
  assert.equal(result("documents", allTwo).next.length, 6);
});

test("invariant: band text names no area, so it never contradicts a listed gap; low scores with data and process in place get a step named after the gaps", () => {
  const areaWords = /data|process|workflow|owner|rules|engineer/i;
  for (const b of [...Object.values(BANDS), SETTLE]) assert.doesNotMatch(b.text, areaWords, b.title);
  for (const a of allAnswers()) {
    const r = result("documents", a);
    if (r.band !== "foundations") continue;
    const settle = band(r.score) !== "foundations";  // forced down by the number or the owner alone
    const want = settle || !(a.data <= 1 || a.process <= 1 || a.rules <= 1) ? "unsure" : a.data <= 1 || a.process <= 1 ? "data" : "compliance";
    if (settle) assert.equal(r.title, "One thing to settle before a pilot", JSON.stringify(a));
    assert.equal(r.start.service, want, JSON.stringify(a));
  }
  assert.equal(result("constructor", Object.fromEntries(ids.map(id => [id, 3]))).start.service, "ai", "an unknown area falls back");
});

test("postcondition: the summary sent to the form states the score, the first step and every answer, under the form's 2000-character limit", () => {
  for (const a of allAnswers()) {
    const t = summary("support", a), r = result("support", a);
    assert.ok(t.startsWith(`AI readiness self-check: ${r.score}/100`));
    assert.ok(t.includes(r.start.name));
    for (const q of QUESTIONS) assert.ok(t.includes(q.a[a[q.id]]));
    assert.ok(t.length < 2000);
  }
});

test("no number to move or no owner keeps the result at foundations, with a step before any pilot", () => {
  let n = 0;
  for (const answers of allAnswers()) {
    if (answers.metric !== 0 && answers.owner !== 0) continue;
    const r = result("documents", answers);
    assert.equal(r.band, "foundations", JSON.stringify(answers));
    assert.equal(r.engagement, "project");
    n++;
  }
  assert.equal(n, 4096 - 9 * 256);
});

test("the band text never points at points below when there are none", () => {
  for (const answers of allAnswers()) {
    const r = result("support", answers);
    if (!r.gaps.length && !r.next.length) assert.doesNotMatch(r.text, /below/, JSON.stringify(answers));
  }
});

test("invariant: a gap line speaks for the answer given: 'Nobody' or 'no agreed number' only for the lowest answer, and every weak answer has its own line", () => {
  for (const q of QUESTIONS) {
    assert.equal(q.gap.length, 2, q.id);
    assert.notEqual(q.gap[0], q.gap[1], q.id);
  }
  for (const a of allAnswers()) {
    for (const g of result("documents", a).gaps) {
      assert.equal(g.text, QUESTIONS.find(q => q.id === g.id).gap[a[g.id]]);
      if (/^Nobody owns|no agreed number/.test(g.text)) assert.equal(a[g.id], 0, `${g.id}=${a[g.id]}: ${g.text}`);
    }
  }
  // Round 5's case: a part-time owner and a rough number are named as such.
  const r = result("documents", { data: 3, process: 3, metric: 1, owner: 1, rules: 0, tech: 0 });
  assert.deepEqual(r.gaps.map(g => g.text.split(".")[0]), ["You have a rough idea of the number", "The owner is part-time", "There are no data rules yet", "There is no IT team in-house"]);
});
