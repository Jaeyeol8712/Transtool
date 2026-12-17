// 주요 이벤트(키 이벤트) 상세: 어떤 글·버튼에서, 어디서 온 누가 (읽기 전용, 수동) — 2026-12-17
import fs from "fs";
const PROPERTY = process.env.GA4_PROPERTY_ID || "546783366", TOKEN = process.env.GOOGLE_ACCESS_TOKEN;
const S = process.env.START || "today", E = process.env.END || "today";
async function run(dims, metrics, extra = {}) {
  const r = await fetch(`https://analyticsdata.googleapis.com/v1beta/properties/${PROPERTY}:runReport`, { method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ dateRanges: [{ startDate: S, endDate: E }], dimensions: dims.map((name) => ({ name })),
      metrics: metrics.map((name) => ({ name })), limit: 1000, ...extra }) });
  if (!r.ok) return { error: r.status + " " + (await r.text()).slice(0, 300) };
  const j = await r.json();
  return (j.rows || []).map((x) => Object.fromEntries([...dims.map((d, i) => [d, x.dimensionValues[i].value]), ...metrics.map((m, i) => [m, +x.metricValues[i].value])]));
}
const KE = { metricFilter: { filter: { fieldName: "keyEvents", numericFilter: { operation: "GREATER_THAN", value: { int64Value: "0" } } } } };
const out = {
  range: [S, E],
  byEvent: await run(["eventName"], ["keyEvents", "totalUsers"], KE),
  detail: await run(["eventName", "pagePath", "linkId", "sessionSourceMedium", "searchTerm", "deviceCategory", "city", "browser", "dateHour"], ["keyEvents", "totalUsers"], KE),
  people: await run(["eventName", "pagePath", "linkId"], ["keyEvents", "totalUsers"], KE),
};
fs.mkdirSync("_kc", { recursive: true });
fs.writeFileSync("_kc/keyclick.json", JSON.stringify(out, null, 1));
console.log(JSON.stringify(out.byEvent));
