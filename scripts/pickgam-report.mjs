#!/usr/bin/env node
/**
 * 픽 감별사(pickgam.com) 보고 숫자 모으기 — 매일 아침 GitHub Actions에서 실행
 *   GA4 속성 571963020 + 서치 콘솔(pickgam.com)
 *   결과: _pg/latest.json (pickgam-report 브랜치에 쌓임) → '픽 감별사 보고판' 아티팩트가 매일 가져감
 * 인증은 어라운드툴과 같은 서비스 계정(키 없는 인증). 이 계정이 GA4 속성·서치 콘솔에 '뷰어'로 있어야 숫자가 나옵니다.
 */
import { mkdirSync, writeFileSync } from "node:fs";

const PROPERTY = process.env.PICKGAM_GA4_PROPERTY || "571963020";
const TOKEN = process.env.GOOGLE_ACCESS_TOKEN;
const ERR = [];
const kst = () => { const d = new Date(Date.now() + 9 * 3600e3); return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())); };
const iso = (d) => d.toISOString().slice(0, 10);
const add = (d, n) => new Date(d.getTime() + n * 864e5);
const T = kst(), Y = add(T, -1);

async function ga(start, end, dims, mets, filter, limit = 200) {
  const body = { dateRanges: [{ startDate: iso(start), endDate: iso(end) }], dimensions: dims.map((name) => ({ name })),
    metrics: mets.map((name) => ({ name })), limit };
  if (filter) body.dimensionFilter = filter;
  const r = await fetch(`https://analyticsdata.googleapis.com/v1beta/properties/${PROPERTY}:runReport`, {
    method: "POST", headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) throw new Error(`GA4 ${r.status} ${(await r.text()).slice(0, 160)}`);
  return ((await r.json()).rows || []).map((x) => [...(x.dimensionValues || []).map((v) => v.value), ...(x.metricValues || []).map((v) => +v.value)]);
}
const safe = async (name, f) => { try { return await f(); } catch (e) { ERR.push(`${name}: ${e.message}`); return null; } };
const CLICK = { filter: { fieldName: "eventName", inListFilter: { values: ["affiliate_click", "coupang_click"] } } };   // 네이버 + 쿠팡
const COUPANG = { filter: { fieldName: "eventName", stringFilter: { value: "coupang_click" } } };

async function gsc(start, end, dims) {
  const sites = await (await fetch("https://www.googleapis.com/webmasters/v3/sites", { headers: { Authorization: `Bearer ${TOKEN}` } })).json();
  const site = (sites.siteEntry || []).map((x) => x.siteUrl).find((u) => /pickgam\.com/.test(u));
  if (!site) throw new Error("서치 콘솔 pickgam.com 접근 권한 없음");
  const r = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
    method: "POST", headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ startDate: iso(start), endDate: iso(end), dimensions: dims, rowLimit: 50 }) });
  return ((await r.json()).rows || []).map((x) => [...x.keys, x.clicks, x.impressions, Math.round(x.position * 10) / 10]);
}

const s28 = add(T, -28), s7 = add(T, -7);
const out = {
  made: new Date().toISOString(), day: iso(Y), property: PROPERTY,
  // 날짜별: 날짜, 사용자, 방문, 조회
  daily: await safe("날짜별", () => ga(s28, Y, ["date"], ["totalUsers", "sessions", "screenPageViews"], null, 40)),
  // 날짜별 구매 상자 클릭: 날짜, 클릭, 누른 사람
  clicksDaily: await safe("날짜별 클릭", () => ga(s28, Y, ["date"], ["eventCount", "totalUsers"], CLICK, 40)),
  // 날짜별 쿠팡 클릭(쿠팡 파트너스 링크만): 날짜, 클릭, 누른 사람
  coupangDaily: await safe("날짜별 쿠팡 클릭", () => ga(s28, Y, ["date"], ["eventCount", "totalUsers"], COUPANG, 40)),
  // 최근 7일 글별: 주소, 제목, 조회, 사용자, 평균 참여 시간(초)
  posts7: await safe("글별 조회", () => ga(s7, Y, ["pagePath", "pageTitle"], ["screenPageViews", "totalUsers", "userEngagementDuration"], null, 100)),
  // 최근 7일 글별 클릭: 주소, 클릭, 누른 사람
  postClicks7: await safe("글별 클릭", () => ga(s7, Y, ["pagePath"], ["eventCount", "totalUsers"], CLICK, 100)),
  // 최근 7일 클릭 위치 (GA4 맞춤 측정기준 link_place·cta_index 등록 뒤부터 나옴)
  place7: await safe("클릭 위치", () => ga(s7, Y, ["customEvent:link_place", "customEvent:cta_index"], ["eventCount"], CLICK, 20)),
  // 최근 14일 주요 클릭 한 건씩: 날짜, 시, 주소, 제목, 위치, 상자번호, 매체, 기기, 브라우저, 도시, 클릭 수
  keyClicks: await safe("주요 클릭", async () => {
    const base = ["date", "hour", "pagePath", "pageTitle"], tail = ["sessionSourceMedium", "deviceCategory", "browser", "city", "eventName"];
    try { return await ga(add(T, -14), Y, [...base, "customEvent:link_place", "customEvent:cta_index", ...tail], ["eventCount"], CLICK, 300); }
    catch (e) { const r = await ga(add(T, -14), Y, [...base, ...tail], ["eventCount"], CLICK, 300); return r.map((x) => [...x.slice(0, 4), "", "", ...x.slice(4)]); }
  }),
  // 최근 7일 유입 채널: 채널, 방문, 클릭 이벤트 없음
  channels7: await safe("유입 채널", () => ga(s7, Y, ["sessionDefaultChannelGroup"], ["sessions", "totalUsers"], null, 20)),
  sources7: await safe("유입 매체", () => ga(s7, Y, ["sessionSourceMedium"], ["sessions"], null, 20)),
  // AI 답변에서 넘어온 방문(최근 28일): 날짜, 출처, 방문, 사용자
  ai28: await safe("AI 유입", () => ga(s28, Y, ["date", "sessionSource"], ["sessions", "totalUsers"],
    { filter: { fieldName: "sessionSource", stringFilter: { matchType: "PARTIAL_REGEXP", value: "chatgpt|openai|perplexity|gemini|bard|copilot|claude|you\\.com|wrtn|cue" } } }, 200)),
  // 글 속 '직접 확인' 도구 사용(최근 7일): 주소, 결과(ok/ng), 횟수
  tool7: await safe("도구 사용", () => ga(s7, Y, ["pagePath", "customEvent:tool_result"], ["eventCount"],
    { filter: { fieldName: "eventName", stringFilter: { value: "tool_use" } } }, 50).catch(() => ga(s7, Y, ["pagePath"], ["eventCount"],
    { filter: { fieldName: "eventName", stringFilter: { value: "tool_use" } } }, 50))),
  // 구글 검색(2~3일 늦음): 검색어, 클릭, 노출, 순위 / 글별
  gscQueries: await safe("구글 검색어", () => gsc(add(T, -10), add(T, -3), ["query"])),
  gscPages: await safe("구글 글별", () => gsc(add(T, -10), add(T, -3), ["page"])),
  gscDaily: await safe("구글 날짜별", () => gsc(s28, add(T, -3), ["date"])),
};
// 브랜드 검색(픽 감별사·pickgam) — AI 답변에서 이름을 보고 직접 찾아온 신호
out.brandQueries = (out.gscQueries || []).filter((r) => /픽\s*감별사|pickgam/i.test(r[0]));
out.errors = ERR;
mkdirSync("_pg", { recursive: true });
writeFileSync("_pg/latest.json", JSON.stringify(out));
writeFileSync(`_pg/${iso(Y)}.json`, JSON.stringify(out));
console.log(`픽 감별사 보고 ${iso(Y)} · 오류 ${ERR.length}개`, ERR);
