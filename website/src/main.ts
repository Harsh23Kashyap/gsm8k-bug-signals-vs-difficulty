import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

type Method = "gr_mean" | "proportion_correct" | "prediction_variance" | "fleiss_kappa";
interface Item { id: string; invalid: boolean; ranks: Record<Method, number>; values?: Record<string, number> }
interface ChartRow { score: string; claim: string; point: number; lo: number; hi: number; labels: string[] }
interface Site extends StudyData {
  n_eval: number; n_invalid: number; n_llms: number; budget: number;
  found_at_budget: Record<Method, number>;
  split_cases: { only_gr_mean: string[]; only_proportion_correct: string[] };
  saved_case: string;
  chart: { rows: ChartRow[]; margin: number; margin_label: string };
  items: Item[];
  source: { items: string; items_sha256: string; extension_sha256: string };
}

const NAMES: Record<string, string> = {
  gr_mean: "Gaussian Rank Mean", proportion_correct: "Proportion correct", prediction_variance: "Prediction variance",
  fleiss_kappa: "Fleiss' kappa", tetrachoric: "Tetrachoric correlation", scalability_zij: "Scalability", item_total_corr: "Item-total correlation",
};
const COMPARE: { value: Method; label: string }[] = [
  { value: "proportion_correct", label: "Proportion correct (our control)" },
  { value: "prediction_variance", label: "Prediction variance (paper baseline)" },
  { value: "fleiss_kappa", label: "Fleiss' kappa (paper baseline)" },
];
const PREFS_KEY = "study-125-bench";
const SVGNS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const benchDetails = document.querySelector<HTMLDetailsElement>("#bench-details")!;
// The bench opens by default where it fits beside its list; on narrow screens it waits behind its summary.
if (window.matchMedia("(min-width: 60em)").matches) benchDetails.open = true;
document.querySelectorAll<HTMLAnchorElement>('a[href="#bench"]').forEach((a) => a.addEventListener("click", () => { benchDetails.open = true; }));
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function h<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}
function s(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function checkShape(raw: StudyData): Site {
  const d = raw as Site;
  if (!Array.isArray(d.items) || d.items.length !== d.n_eval || !d.found_at_budget || !d.split_cases || !d.chart) throw new Error("unexpected data shape");
  return d;
}

function claimValues(d: Site, id: string): string[] {
  const c = d.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.display_values;
}

/* "40 of 66" style strings for the four rankings, taken from claim C5's display values. */
function foundLabel(d: Site, m: Method): string {
  const dv = claimValues(d, "C5");
  const index: Record<Method, number> = { gr_mean: 3, proportion_correct: 5, prediction_variance: 6, fleiss_kappa: 7 };
  const label = dv[index[m]];
  if (Number(label) !== d.found_at_budget[m] || Number(dv[4]) !== d.n_invalid) throw new Error("claim C5 and data disagree");
  return `${label} of ${dv[4]} invalid read`;
}

function rail(d: Site, m: Method, selected: Item | null, height: number): SVGElement {
  const w = 120, top = 6, x = 48, rw = 32, inner = height - 12, step = inner / d.n_eval;
  const y = (rank: number) => top + (rank - 0.5) * step;
  const label = `${NAMES[m]} reading order of ${d.n_eval} held-out items. ${foundLabel(d, m)}.` + (selected ? ` Selected item at rank ${selected.ranks[m]}.` : "");
  const svg = s("svg", { viewBox: `0 0 ${w} ${height}`, class: "rail", role: "img", "aria-label": label, preserveAspectRatio: "xMinYMin meet", style: `height: ${Math.round(height * 0.9)}px` });
  svg.append(s("rect", { x, y: top, width: rw, height: inner, class: "rail-body" }));
  svg.append(s("rect", { x: x - 6, y: top, width: rw + 12, height: d.budget * step, rx: 2, class: "swipe" }));
  for (const it of d.items) if (it.invalid) svg.append(s("line", { x1: x, x2: x + rw, y1: y(it.ranks[m]), y2: y(it.ranks[m]), class: "tick" }));
  const cut = top + d.budget * step;
  svg.append(s("line", { x1: x - 12, x2: x + rw + 12, y1: cut, y2: cut, class: "cut" }));
  if (selected) {
    const ys = y(selected.ranks[m]);
    svg.append(s("line", { x1: x - 8, x2: x + rw + 8, y1: ys, y2: ys, class: "halo" }));
    svg.append(s("line", { x1: x - 8, x2: x + rw + 8, y1: ys, y2: ys, class: "marker-line" }));
    svg.append(s("path", { d: `M${x - 26},${ys - 7} L${x - 12},${ys} L${x - 26},${ys + 7} Z`, class: "marker" }));
  }
  return svg;
}

function railPair(d: Site, methods: Method[], selected: Item | null, height: number): HTMLElement {
  const wrap = h("div", { class: "rails" });
  for (const m of methods) {
    const col = h("div", { class: "rail-col" });
    col.append(h("p", { class: "rail-name", id: `rail-name-${m}` }, NAMES[m]));
    col.append(h("p", { class: "rail-count" }, foundLabel(d, m)));
    col.append(rail(d, m, selected, height));
    if (selected) {
      const inside = selected.ranks[m] <= d.budget;
      col.append(h("p", { class: "rail-rank" }, `rank ${selected.ranks[m]}, ${inside ? "read" : "not read"}`));
    }
    wrap.append(col);
  }
  return wrap;
}

function legend(d: Site): HTMLElement {
  const ul = h("ul", { class: "legend" });
  for (const [cls, text] of [["key-swipe", `first ${d.budget} read (${claimValues(d, "C5")[0]}%)`], ["key-tick", "invalid item"], ["key-marker", "selected item"]]) {
    const li = h("li");
    li.append(h("span", { class: `key ${cls}`, "aria-hidden": "true" }), document.createTextNode(text));
    ul.append(li);
  }
  return ul;
}

function correctCount(d: Site, it: Item): string {
  const pc = it.values?.proportion_correct ?? 0;
  return `${Math.round(pc * d.n_llms)} of ${d.n_llms} LLMs answered it correctly`;
}

function renderSaved(d: Site, byId: Map<string, Item>): void {
  const it = byId.get(d.saved_case)!;
  const body = document.querySelector<HTMLElement>("#saved-body")!;
  body.replaceChildren(
    railPair(d, ["gr_mean", "proportion_correct"], it, 240),
    legend(d),
    h("p", {}, `Item ${it.id.slice(0, 8)} is marked invalid by GSM8K-Platinum; ${correctCount(d, it)}. Of ${d.n_eval} held-out items, a reviewer reads the first ${d.budget}.`),
  );
}

function renderChart(d: Site): void {
  const list = document.querySelector<HTMLElement>("#chart-rows")!;
  const lo = -0.05, hi = 0.1, w = 300, x = (v: number) => ((v - lo) / (hi - lo)) * w;
  list.replaceChildren();
  for (const row of d.chart.rows) {
    const li = h("li", { class: `chart-row${row.score === "gr_mean" ? " lead-row" : ""}` });
    const name = row.score === "gr_mean" ? "Gaussian Rank Mean (registered primary)" : NAMES[row.score];
    li.append(h("span", { class: "chart-name" }, name));
    const svg = s("svg", { viewBox: `0 0 ${w} 28`, class: "interval", role: "img", "aria-label": `${name}: ${row.labels[0]}, 95% interval ${row.labels[1]} to ${row.labels[2]}` });
    svg.append(s("line", { x1: x(0), x2: x(0), y1: 2, y2: 26, class: "zero" }));
    svg.append(s("line", { x1: x(d.chart.margin), x2: x(d.chart.margin), y1: 2, y2: 26, class: "margin" }));
    svg.append(s("line", { x1: x(row.lo), x2: x(row.hi), y1: 14, y2: 14, class: "ci" }));
    svg.append(s("circle", { cx: x(row.point), cy: 14, r: 5, class: "pt" }));
    li.append(svg);
    li.append(h("span", { class: "chart-vals" }, `${row.labels[0]} (${row.labels[1]} to ${row.labels[2]})`));
    list.append(li);
  }
}

interface Prefs { compare: Method; caseIndex: number }

function renderBench(d: Site, byId: Map<string, Item>): void {
  const cases = [...d.split_cases.only_gr_mean, ...d.split_cases.only_proportion_correct].map((id) => byId.get(id)!);
  const stored = readPrefs<Prefs>(PREFS_KEY, { compare: "proportion_correct", caseIndex: 0 });
  let compare: Method = COMPARE.some((c) => c.value === stored.compare) ? stored.compare : "proportion_correct";
  let current = Number.isInteger(stored.caseIndex) && stored.caseIndex >= 0 && stored.caseIndex < cases.length ? stored.caseIndex : 0;

  const bench = h("div", { class: "bench" });
  const listCol = h("div", { class: "cases" });
  const buttons: HTMLButtonElement[] = [];
  const groups: [string, number, number][] = [
    [`Read only in Gaussian Rank Mean order (${d.split_cases.only_gr_mean.length})`, 0, d.split_cases.only_gr_mean.length],
    [`Read only in proportion correct order (${d.split_cases.only_proportion_correct.length})`, d.split_cases.only_gr_mean.length, cases.length],
  ];
  for (const [label, from, to] of groups) {
    listCol.append(h("p", { class: "group-label" }, label));
    const ul = h("ul", { class: "case-list" });
    for (let i = from; i < to; i++) {
      const it = cases[i];
      const b = h("button", { type: "button", class: "case", "data-case-index": String(i), "aria-pressed": "false", "aria-describedby": "case-key" });
      b.append(h("span", { class: "case-id" }, it.id.slice(0, 8)), h("span", { class: "case-ranks" }, `${it.ranks.gr_mean} vs ${it.ranks.proportion_correct}`));
      b.addEventListener("click", () => { playback.pause(); select(i); });
      buttons.push(b);
      const li = h("li");
      li.append(b);
      ul.append(li);
    }
    listCol.append(ul);
  }
  listCol.append(h("p", { class: "group-label", id: "case-key" }, `Each row: item, then its rank by Gaussian Rank Mean vs proportion correct, out of ${d.n_eval}`));

  const main = h("div", { class: "bench-main" });
  const controls = h("div", { class: "controls" });
  const field = h("div", { class: "field" });
  field.append(h("label", { for: "compare" }, "Compare the Gaussian Rank Mean with"));
  const picker = h("select", { id: "compare" });
  for (const c of COMPARE) picker.append(h("option", { value: c.value }, c.label));
  picker.value = compare;
  picker.addEventListener("change", () => { compare = picker.value as Method; draw(); save(); });
  field.append(picker);
  const play = h("button", { type: "button", id: "play", class: "btn" }, `Play the ${cases.length} cases`);
  const next = h("button", { type: "button", id: "next", class: "btn" }, "Next case");
  controls.append(field, play, next);
  const playState = h("p", { id: "playstate", "aria-live": "polite" }, "Step-through stopped");
  const railsBox = h("div", { id: "bench-rails" });
  const evidence = h("dl", { class: "evidence pair-list", id: "evidence" });
  const exportRow = h("div", { class: "export-row" });
  const exportBtn = h("button", { type: "button", id: "export", class: "btn btn-primary" }, "Export review slip");
  exportRow.append(exportBtn, h("p", {}, "A JSON slip with this item's ranks, values, the data hash and claim ids. Check it with website/tools/check_export.py."));
  main.append(controls, playState, railsBox, legend(d), evidence, exportRow);
  bench.append(listCol, main);
  app.replaceChildren(bench);

  let playing = false;
  const playback = new Playback(cases.length, 1600, (i) => select(i), (st) => {
    playing = st === "playing";
    play.textContent = st === "playing" ? "Pause" : `Play the ${cases.length} cases`;
    playState.textContent = st === "playing" ? `Step-through playing, case ${current + 1} of ${cases.length}` : st === "done" ? "Step-through done" : `Step-through paused at case ${current + 1} of ${cases.length}`;
  });
  play.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    if (current >= cases.length - 1) playback.jump(0);
    else playback.jump(current);
    playback.play();
  });
  if (reducedMotion.matches) play.hidden = true;
  next.addEventListener("click", () => { playback.pause(); select((current + 1) % cases.length); });

  function save(): void { writePrefs(PREFS_KEY, { compare, caseIndex: current }); }

  function select(i: number): void {
    current = i;
    buttons.forEach((b, j) => b.setAttribute("aria-pressed", j === i ? "true" : "false"));
    draw();
    save();
  }

  function row(term: string, value: string, id?: string): void {
    evidence.append(h("dt", {}, term), h("dd", id ? { id } : {}, value));
  }

  function draw(): void {
    const it = cases[current];
    railsBox.replaceChildren(railPair(d, ["gr_mean", compare], it, 420));
    const v = it.values!;
    const readOrNot = (m: Method) => (it.ranks[m] <= d.budget ? "read" : "not read");
    evidence.replaceChildren();
    row("Item", it.id, "ev-id");
    row("GSM8K-Platinum label", "invalid");
    row("Answered correctly", `${Math.round(v.proportion_correct * d.n_llms)} of ${d.n_llms} LLMs`);
    row(`Rank by ${NAMES.gr_mean}`, `${it.ranks.gr_mean} of ${d.n_eval}, ${readOrNot("gr_mean")} within ${d.budget}`, "ev-rank-gr");
    row(`Rank by ${NAMES[compare]}`, `${it.ranks[compare]} of ${d.n_eval}, ${readOrNot(compare)} within ${d.budget}`, "ev-rank-compare");
    row(`${NAMES.gr_mean} score`, v.gr_mean.toFixed(3));
    row(NAMES.tetrachoric, v.tetrachoric.toFixed(3));
    row(NAMES.scalability_zij, v.scalability_zij.toFixed(3));
    row(NAMES.item_total_corr, v.item_total_corr.toFixed(3));
    row("Score after the difficulty fit", v.gr_resid.toFixed(3));
  }

  exportBtn.addEventListener("click", () => {
    const it = cases[current];
    downloadJson(`review-slip-${it.id}.json`, {
      item_id: it.id, platinum_label: "invalid", n_eval: d.n_eval, budget: d.budget, comparison: compare,
      ranks: { gr_mean: it.ranks.gr_mean, [compare]: it.ranks[compare] },
      read_within_budget: { gr_mean: it.ranks.gr_mean <= d.budget, [compare]: it.ranks[compare] <= d.budget },
      values: it.values, source_items_sha256: d.source.items_sha256,
    }, d, ["C5", "C6"]);
  });

  buttons.forEach((b, j) => b.setAttribute("aria-pressed", j === current ? "true" : "false"));
  draw();
}

function render(raw: StudyData): void {
  const d = checkShape(raw);
  const byId = new Map(d.items.map((it) => [it.id, it]));
  renderSaved(d, byId);
  renderChart(d);
  renderBench(d, byId);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.classList.remove("is-loaded");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Data loaded";
    status.classList.add("is-loaded");
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = [...document.querySelectorAll<HTMLElement>("h1")].find((item) => item.getClientRects().length > 0)!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
