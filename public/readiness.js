// AI readiness check: pure scoring, no DOM. Imported by site.js in the browser and by tests in Node.
// Every question has four answers worth 0, 1, 2 or 3 points. The score is the share of the 18 possible points, out of 100.

export const AREAS = [
  { id: "documents", label: "Documents and paperwork" },
  { id: "support", label: "Customer support" },
  { id: "forecast", label: "Forecasts and planning" },
  { id: "knowledge", label: "Finding answers in our files" },
  { id: "unsure", label: "Not sure yet" },
];

export const QUESTIONS = [
  { id: "data", q: "Where does the data for this work live today?",
    a: ["Paper, scans and inboxes", "Spreadsheets passed around", "In a system such as an ERP or CRM", "Clean, in one warehouse we query"],
    next: "Your data sits in a system but not in one place. Joining it into a warehouse is what lets a pilot become a product.",
    // One line per weak answer (0, 1), so a gap never says something the visitor did not answer.
    gap: ["Your data is on paper, in scans and inboxes. Turning it into usable records takes the first weeks of any pilot, so plan for that time.", "Your data is in spreadsheets passed around. Gathering it into one place takes the first weeks of a pilot, so plan for that time."] },
  { id: "process", q: "How clearly is the workflow defined?",
    a: ["It changes from person to person", "Everyone knows it, nobody wrote it down", "It is documented", "It is documented and measured"],
    next: "The workflow is written down but not measured. Timing a sample of today’s cases gives the pilot its baseline.",
    // One line per weak answer (0, 1), so a gap never says something the visitor did not answer.
    gap: ["The workflow changes from person to person. AI copies a process, so we would agree one version with the people who do it before building.", "Everyone knows the workflow but nobody wrote it down. AI copies a process, so we would write it down with the people who do it before building."] },
  { id: "metric", q: "Do you know the number this should move?",
    a: ["Not yet", "A rough idea", "A metric we track", "A metric with a baseline and a target"],
    next: "You track the metric but have no target. Agreeing the number a pilot must reach makes the go or no-go call easy.",
    // One line per weak answer (0, 1), so a gap never says something the visitor did not answer.
    gap: ["There is no agreed number yet. Without one nobody can say the pilot worked, so we would agree it and measure today’s baseline first.", "You have a rough idea of the number. We would agree the exact one and measure today’s baseline in the first week."] },
  { id: "owner", q: "Who would own the result inside your company?",
    a: ["No one yet", "Someone, part-time", "A named owner", "A named owner with a budget"],
    next: "There is an owner but no budget yet. Setting aside the cost to scale avoids a stall after a good pilot.",
    // One line per weak answer (0, 1), so a gap never says something the visitor did not answer.
    gap: ["Nobody owns it yet. Pilots without an owner stall after the demo, so name one person who decides go or no-go.", "The owner is part-time. Pilots stall when nobody has the time to decide, so give them the hours to call go or no-go."] },
  { id: "rules", q: "What rules do you have for data and AI?",
    a: ["None", "Informal habits", "A written policy", "A policy, mapped to the DPDP Act and reviewed"],
    next: "There is a written policy. Mapping it to the DPDP Act before personal data moves keeps the pilot clear of trouble.",
    // One line per weak answer (0, 1), so a gap never says something the visitor did not answer.
    gap: ["There are no data rules yet. Personal data in a pilot falls under the DPDP Act, so we would map what data is used and who sees it before it moves.", "Data rules are informal. Personal data in a pilot falls under the DPDP Act, so we would map what data is used and who sees it before it moves."] },
  { id: "tech", q: "How do you run software today?",
    a: ["Off-the-shelf tools, no IT team", "A small IT team or one vendor", "Our own engineers", "Our own engineers, on the cloud, with automated releases"],
    next: "You have engineers but no automated releases. A release pipeline keeps the system safe to change after handover.",
    // One line per weak answer (0, 1), so a gap never says something the visitor did not answer.
    gap: ["There is no IT team in-house. We would plan the handover and support from day one, so the system keeps running after we leave.", "A small IT team or one vendor runs your software. We would plan the handover and support with them from day one, so the system keeps running after we leave."] },
];

export const MAX_POINTS = QUESTIONS.length * 3;

// Where each area starts once the basics are in place. Values are service ids in the contact form's select.
// Names and card ids match the starter pilot cards on the page, so the suggestion links to what it involves.
const START = {
  documents: { name: "Document AI pilot", service: "ai", card: "p-docs" },
  support: { name: "Support agent pilot", service: "ai", card: "p-support" },
  forecast: { name: "Forecasting pilot", service: "ml", card: "p-forecast" },
  knowledge: { name: "Knowledge assistant pilot", service: "ai", card: "p-knowledge" },
  unsure: { name: "A pilot on your highest-volume workflow", service: "ai", card: "" },
};
const FOUNDATIONS = { name: "Data foundations sprint", service: "data", card: "p-foundations" };
const GOVERNANCE = { name: "AI governance check", service: "compliance", card: "p-governance" };
const SCOPING = { name: "Pilot scoping: owner, target and handover agreed first", service: "unsure", card: "" };

export const BANDS = {
  // Band text speaks about the score only, never about a named area, so it cannot contradict the gaps listed under it.
  foundations: { min: 0, title: "Start with the foundations", text: "Some basics a pilot depends on are missing. Fixing them first gives the pilot that follows a fair chance." },
  pilot: { min: 40, title: "Ready for a focused pilot", text: "Enough is in place to prove one use case in your business, and the pilot itself can close what is left." },
  scale: { min: 75, title: "Ready to pilot fast and scale", text: "Most of what a pilot needs is in place. Close the points below inside the pilot and it can move fast." },
};

// Shown instead of the foundations band when the score is in pilot range but the number to move or the owner is missing.
export const SETTLE = { title: "One thing to settle before a pilot", text: "The score is in pilot range, but nobody can call a pilot a success without a person who decides and a number to move. Settle that first, then the pilot can start." };

const isAnswer = v => Number.isInteger(v) && v >= 0 && v <= 3;

/** Score out of 100, or null until all six questions have a valid answer. */
export function score(answers) {
  if (!answers || !QUESTIONS.every(({ id }) => isAnswer(answers[id]))) return null;
  const points = QUESTIONS.reduce((sum, { id }) => sum + answers[id], 0);
  return Math.round((100 * points) / MAX_POINTS);
}

export function band(s) {
  return s >= BANDS.scale.min ? "scale" : s >= BANDS.pilot.min ? "pilot" : "foundations";
}

/** Full result for an area and answers, or null until every question is answered. */
export function result(area, answers) {
  const s = score(answers);
  if (s === null) return null;
  // No number to move or no owner means nobody can call the pilot a success, whatever the total: start before the pilot.
  const held = answers.metric === 0 || answers.owner === 0;
  const b = held ? "foundations" : band(s);
  // A pilot-range score held back only by the number or the owner says so, and its first step settles exactly that.
  const settle = held && band(s) !== "foundations";
  const gaps = QUESTIONS.filter(({ id }) => answers[id] <= 1).map(({ id, gap }) => ({ id, text: gap[answers[id]] }));
  // With no weak spots, the answers worth 2 say what would lift the score, so a middle score never goes unexplained.
  const next = gaps.length ? [] : QUESTIONS.filter(({ id }) => answers[id] === 2).map(({ id, next }) => ({ id, text: next }));
  const weakRules = answers.rules <= 1;
  let start;
  if (settle) start = SCOPING;
  else if (b === "foundations") {
    // Data and process gaps come first: you cannot govern data you have not gathered. With both in place the step is named after the gaps.
    start = answers.data <= 1 || answers.process <= 1 ? FOUNDATIONS : weakRules ? GOVERNANCE : SCOPING;
  } else {
    start = Object.hasOwn(START, area) ? START[area] : START.unsure;
  }
  const text = settle ? SETTLE.text : b === "scale" && !gaps.length ? "Most of what a pilot needs is in place, so it can move fast." : BANDS[b].text;
  return { score: s, band: b, title: settle ? SETTLE.title : BANDS[b].title, text, gaps, next, start, engagement: b === "foundations" ? "project" : "pilot" };
}

/** The message placed in the contact form when the visitor chooses to send the result. */
export function summary(area, answers) {
  const r = result(area, answers);
  if (!r) return "";
  const areaLabel = (AREAS.find(x => x.id === area) ?? AREAS.at(-1)).label;
  const lines = [
    `AI readiness self-check: ${r.score}/100, ${r.title.toLowerCase()}.`,
    `Area: ${areaLabel}. Suggested start: ${r.start.name}.`,
    ...QUESTIONS.map(({ id, q, a }) => `- ${q} ${a[answers[id]]}`),
  ];
  return lines.join("\n");
}
