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
    gap: "Your data is scattered. A pilot will spend its first weeks collecting it, so we would start by bringing it into one place." },
  { id: "process", q: "How clearly is the workflow defined?",
    a: ["It changes from person to person", "Everyone knows it, nobody wrote it down", "It is documented", "It is documented and measured"],
    next: "The workflow is written down but not measured. Timing a sample of today’s cases gives the pilot its baseline.",
    gap: "The workflow is not written down. AI copies a process, so we would map it with the people who do it before building." },
  { id: "metric", q: "Do you know the number this should move?",
    a: ["Not yet", "A rough idea", "A metric we track", "A metric with a baseline and a target"],
    next: "You track the metric but have no target. Agreeing the number a pilot must reach makes the go or no-go call easy.",
    gap: "There is no agreed number yet. Without one nobody can say the pilot worked, so we would agree it and measure today’s baseline first." },
  { id: "owner", q: "Who would own the result inside your company?",
    a: ["No one yet", "Someone, part-time", "A named owner", "A named owner with a budget"],
    next: "There is an owner but no budget yet. Setting aside the cost to scale avoids a stall after a good pilot.",
    gap: "Nobody owns it yet. Pilots without an owner stall after the demo, so name one person who decides go or no-go." },
  { id: "rules", q: "What rules do you have for data and AI?",
    a: ["None", "Informal habits", "A written policy", "A policy, mapped to the DPDP Act and reviewed"],
    next: "There is a written policy. Mapping it to the DPDP Act before personal data moves keeps the pilot clear of trouble.",
    gap: "Data rules are informal. Personal data in a pilot falls under the DPDP Act, so we would map what data is used and who sees it before it moves." },
  { id: "tech", q: "How do you run software today?",
    a: ["Off-the-shelf tools, no IT team", "A small IT team or one vendor", "Our own engineers", "Our own engineers, on the cloud, with automated releases"],
    next: "You have engineers but no automated releases. A release pipeline keeps the system safe to change after handover.",
    gap: "There is little in-house engineering. We would plan the handover and support from day one, so the system keeps running after we leave." },
];

export const MAX_POINTS = QUESTIONS.length * 3;

// Where each area starts once the basics are in place. Values are service ids in the contact form's select.
const START = {
  documents: { name: "Document AI pilot", service: "ai" },
  support: { name: "Support agent pilot", service: "ai" },
  forecast: { name: "Forecasting pilot", service: "ml" },
  knowledge: { name: "Knowledge assistant pilot", service: "ai" },
  unsure: { name: "A pilot on your highest-volume workflow", service: "ai" },
};

export const BANDS = {
  foundations: { min: 0, title: "Start with the foundations", text: "AI would struggle here today. A short foundations sprint fixes the gaps below first, so the pilot that follows can succeed." },
  pilot: { min: 40, title: "Ready for a focused pilot", text: "You have enough in place to prove one use case on your own data. The points below are what stands between you and a higher score." },
  scale: { min: 75, title: "Ready to pilot fast and scale", text: "Your data, process and ownership are in good shape. A pilot can move quickly to a go or no-go, with a plan to scale already in view." },
};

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
  const b = band(s);
  const gaps = QUESTIONS.filter(({ id }) => answers[id] <= 1).map(({ id, gap }) => ({ id, text: gap }));
  // With no weak spots, the answers worth 2 say what would lift the score, so a middle score never goes unexplained.
  const next = gaps.length ? [] : QUESTIONS.filter(({ id }) => answers[id] === 2).map(({ id, next }) => ({ id, text: next }));
  const weakRules = answers.rules <= 1;
  let start;
  if (b === "foundations") {
    // Data and process gaps come before governance: you cannot govern data you have not gathered.
    const dataFirst = answers.data <= 1 || answers.process <= 1 || !weakRules;
    start = dataFirst ? { name: "Data and workflow foundations sprint", service: "data" } : { name: "AI governance and DPDP readiness check", service: "compliance" };
  } else {
    start = START[area] || START.unsure;
  }
  return { score: s, band: b, title: BANDS[b].title, text: BANDS[b].text, gaps, next, start, engagement: b === "foundations" ? "project" : "pilot" };
}

/** The message placed in the contact form when the visitor chooses to send the result. */
export function summary(area, answers) {
  const r = result(area, answers);
  if (!r) return "";
  const areaLabel = (AREAS.find(x => x.id === area) || AREAS.at(-1)).label;
  const lines = [
    `AI readiness self-check: ${r.score}/100, ${r.title.toLowerCase()}.`,
    `Area: ${areaLabel}. Suggested start: ${r.start.name}.`,
    ...QUESTIONS.map(({ id, q, a }) => `- ${q} ${a[answers[id]]}`),
  ];
  return lines.join("\n");
}
