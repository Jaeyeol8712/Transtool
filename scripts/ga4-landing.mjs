// 네이버·다음 검색 유입 랜딩 페이지별 일자 세션 (보강 효과 비교용, 읽기 전용) — 2026-12-11
import fs from "fs";
const PROPERTY = process.env.GA4_PROPERTY_ID || "546783366", TOKEN = process.env.GOOGLE_ACCESS_TOKEN;
const days = +(process.env.DAYS || 45);
const body = { dateRanges: [{ startDate: `${days}daysAgo`, endDate: "yesterday" }],
  dimensions: [{ name: "date" }, { name: "landingPage" }, { name: "sessionSource" }], metrics: [{ name: "sessions" }], limit: 100000,
  dimensionFilter: { filter: { fieldName: "sessionSource", stringFilter: { matchType: "PARTIAL_REGEXP", value: "naver|daum|google|bing", caseSensitive: false } } } };
const r = await fetch(`https://analyticsdata.googleapis.com/v1beta/properties/${PROPERTY}:runReport`, { method: "POST",
  headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" }, body: JSON.stringify(body) });
if (!r.ok) { console.log("GA4", r.status, (await r.text()).slice(0, 300)); process.exit(1); }
const rows = ((await r.json()).rows || []).map((x) => [...x.dimensionValues.map((v) => v.value), +x.metricValues[0].value]);
fs.mkdirSync("_land", { recursive: true });
fs.writeFileSync("_land/landing.json", JSON.stringify(rows));
console.log("rows", rows.length);
