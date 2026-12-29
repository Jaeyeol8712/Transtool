#!/usr/bin/env node
/**
 * 추천 모음 성과 보고서 (시각형 HTML) — 일간·주간·월간·분기·연간
 *
 *   node scripts/ga4-report.mjs                 오늘(한국 날짜) 기준으로 보낼 보고서를 자동 판단
 *   node scripts/ga4-report.mjs --type weekly   특정 보고서만
 *   node scripts/ga4-report.mjs --mock          GA 없이 가짜 숫자로 화면 확인
 *
 * 자동 판단 (매일 08:13 실행)
 *   일간  매일      — 어제 + 최근 3일 비교 + 최근 7일 추이
 *   주간  수요일    — 지난주 월~일 + 최근 4주
 *   월간  매월 3일  — 지난달 1일~말일 + 최근 4주·최근 3개월 누적
 *   분기  1·4·7·10월 3일 — 지난 분기 + 직전 분기 비교
 *   연간  1월 3일   — 지난해 1~12월
 * 결과: _cta/reports/<종류>-<기간>.html, _cta/today.json (오늘 만든 보고서 목록), _cta/cta-latest.md (요약)
 *
 * 숫자 기준: GA4. '본 사람·누른 사람' = 같은 기기·브라우저를 한 사람으로 센 값, '중복' = 횟수 − 사람 수.
 * (GA4는 IP 주소를 제공하지 않습니다.) 버튼 클릭은 site.js 의 'cta_click' 이벤트(link_id = cta-<글>-top|mid|end|pop).
 */
import crypto from "node:crypto";
import { mkdirSync, writeFileSync, readFileSync, existsSync } from "node:fs";

const args = process.argv.slice(2);
const opt = (k) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const MOCK = args.includes("--mock");
const PROPERTY = process.env.GA4_PROPERTY_ID || "546783366";
const TITLES = existsSync("_cta/titles.json") ? JSON.parse(readFileSync("_cta/titles.json", "utf8")) : {};
const title = (slug) => TITLES[slug] || slug;

// ───────── 날짜 (한국 시간) ─────────
const kstToday = () => { const d = new Date(Date.now() + 9 * 3600e3); return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())); };
const TODAY = opt("--date") ? new Date(opt("--date") + "T00:00:00Z") : kstToday();
const iso = (d) => d.toISOString().slice(0, 10);
const add = (d, n) => new Date(d.getTime() + n * 864e5);
const ymd = (d) => iso(d).replace(/-/g, "");
const md_ = (d) => `${d.getUTCMonth() + 1}.${d.getUTCDate()}`;
const DOW = ["일", "월", "화", "수", "목", "금", "토"];
const monthStart = (y, m) => new Date(Date.UTC(y, m, 1));
const monthEnd = (y, m) => new Date(Date.UTC(y, m + 1, 0));

// ───────── GA4 / 서치 콘솔 ─────────
let TOKEN = null;
const ERRORS = [];
async function token() {
  if (TOKEN) return TOKEN;
  if (process.env.GOOGLE_ACCESS_TOKEN) return (TOKEN = process.env.GOOGLE_ACCESS_TOKEN);
  const raw = process.env.GA_SERVICE_ACCOUNT || process.env.GSC_SERVICE_ACCOUNT;
  if (!raw) throw new Error("구글 인증 설정 없음");
  const sa = JSON.parse(raw);
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
  const now = Math.floor(Date.now() / 1000);
  const uns = b64({ alg: "RS256", typ: "JWT" }) + "." + b64({ iss: sa.client_email,
    scope: "https://www.googleapis.com/auth/analytics.readonly https://www.googleapis.com/auth/webmasters.readonly",
    aud: "https://oauth2.googleapis.com/token", iat: now, exp: now + 3600 });
  const jwt = uns + "." + crypto.sign("RSA-SHA256", Buffer.from(uns), sa.private_key).toString("base64url");
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: jwt }) });
  return (TOKEN = (await r.json()).access_token);
}
async function ga(start, end, dims, mets, filter, limit = 5000) {
  const body = { dateRanges: [{ startDate: iso(start), endDate: iso(end) }], dimensions: dims.map((name) => ({ name })),
    metrics: mets.map((name) => ({ name })), limit };
  if (filter) body.dimensionFilter = filter;
  let r;
  for (let attempt = 0; attempt < 5; attempt++) {   // 동시 요청 한도(429)면 잠시 쉬었다 다시
    r = await fetch(`https://analyticsdata.googleapis.com/v1beta/properties/${PROPERTY}:runReport`, {
      method: "POST", headers: { Authorization: `Bearer ${await token()}`, "Content-Type": "application/json" }, body: JSON.stringify(body) });
    if (r.status !== 429) break;
    await new Promise((ok) => setTimeout(ok, 1500 * (attempt + 1)));
  }
  if (!r.ok) throw new Error(`GA4 ${r.status} ${(await r.text()).slice(0, 160)}`);
  return ((await r.json()).rows || []).map((x) => ({ d: (x.dimensionValues || []).map((v) => v.value), m: (x.metricValues || []).map((v) => +v.value) }));
}
const F = {
  shop: { filter: { fieldName: "pagePath", stringFilter: { matchType: "BEGINS_WITH", value: "/shop-" } } },
  land: { filter: { fieldName: "landingPage", stringFilter: { matchType: "BEGINS_WITH", value: "/shop-" } } },
  cta: { andGroup: { expressions: [{ filter: { fieldName: "eventName", stringFilter: { value: "cta_click" } } },
    { filter: { fieldName: "linkId", stringFilter: { matchType: "BEGINS_WITH", value: "cta-" } } }] } },
  anyCta: { filter: { fieldName: "eventName", inListFilter: { values: ["cta_click", "inner_click"] } } },   // 2026-12-26 우리 글로 가는 카드 클릭은 inner_click 으로 나뉨
};
const slugOf = (p) => p.replace(/^\/shop-|\.html$|\?.*$/g, "");

// 기간 하나의 숫자 모음
async function collect(start, end, bucket) {
  if (MOCK) return mock(start, end, bucket);
  const bdim = { day: "date", week: "isoYearIsoWeek", month: "yearMonth" }[bucket];
  const jobs = [
    () => ga(start, end, [], ["screenPageViews", "totalUsers"], F.shop),
    () => ga(start, end, [], ["eventCount", "totalUsers"], F.cta),
    () => ga(start, end, [bdim], ["screenPageViews", "totalUsers"], F.shop),
    () => ga(start, end, [bdim], ["eventCount", "totalUsers"], F.cta),
    () => ga(start, end, ["pagePath"], ["screenPageViews", "totalUsers"], F.shop),
    () => ga(start, end, ["linkId"], ["eventCount", "totalUsers"], F.anyCta),
    () => ga(start, end, ["sessionSourceMedium"], ["sessions", "totalUsers"], F.land, 50),
    () => ga(start, end, ["pageReferrer", "landingPage"], ["sessions"], { andGroup: { expressions: [F.land,
      { filter: { fieldName: "pageReferrer", stringFilter: { matchType: "PARTIAL_REGEXP", value: "search\\.naver\\.com|search\\.daum\\.net|search\\.zum\\.com" } } }] } }, 1000),
    // 사람 수는 더하면 부풀려지므로(한 사람이 여러 줄에 잡힘) 묶음마다 따로 조회
    () => ga(start, end, ["pagePath"], ["eventCount", "totalUsers"], F.cta),
    () => ga(start, end, ["sessionDefaultChannelGroup"], ["eventCount", "totalUsers"], F.cta, 50),
    () => ga(start, end, ["sessionSourceMedium"], ["eventCount", "totalUsers"], F.cta, 50),
    () => ga(start, end, ["searchTerm", "sessionSourceMedium"], ["eventCount", "totalUsers"], F.cta, 200),
  ];
  const settled = [];
  for (const job of jobs) { try { settled.push({ status: "fulfilled", value: await job() }); } catch (e) { settled.push({ status: "rejected", reason: e }); } }
  try {
    const rows = await ga(start, end, ["sessionDefaultChannelGroup", "sessionSourceMedium", "searchTerm", "landingPage", "linkId"], ["eventCount", "totalUsers"], F.cta, 2000);
    var clickSrc = rows.map((r) => { const m = r.d[4].match(/^cta-(.+)-(top|mid|close|end|pop)$/) || [];
      return { channel: r.d[0], source: r.d[1], keyword: r.d[2], landing: r.d[3], post: m[1] || r.d[4], pos: m[2] === "close" ? "end" : m[2] || "", clicks: r.m[0], users: r.m[1] }; });
  } catch (e) { ERRORS.push(`버튼 누른 사람 유입: ${e.message}`); var clickSrc = []; }
  const NAMES = ["합계 조회", "합계 클릭", "기간별 조회", "기간별 클릭", "글별 조회", "버튼별 클릭", "유입 매체", "검색어", "글별 누른 사람", "채널별 누른 사람", "매체별 누른 사람", "검색어별 누른 사람"];
  const [tv, tc, sv, sc, pv, pc, src, ref, pcu, chu, sru, kwu] = settled.map((x, i) => { if (x.status === "fulfilled") return x.value; ERRORS.push(`${NAMES[i]}: ${x.reason.message}`); return []; });
  const tot = { views: tv[0]?.m[0] || 0, viewers: tv[0]?.m[1] || 0, clicks: tc[0]?.m[0] || 0, clickers: tc[0]?.m[1] || 0 };
  const series = {};
  for (const r of sv) (series[r.d[0]] ||= blank()).views = r.m[0], series[r.d[0]].viewers = r.m[1];
  for (const r of sc) (series[r.d[0]] ||= blank()).clicks = r.m[0], series[r.d[0]].clickers = r.m[1];
  const posts = {};
  for (const r of pv) { const p = (posts[slugOf(r.d[0])] ||= postBlank()); p.views += r.m[0]; p.viewers += r.m[1]; }
  for (const r of pc) {
    let m = r.d[0].match(/^cta-(.+)-(top|mid|close|end|pop)$/);
    if (m) { const p = (posts[m[1]] ||= postBlank()); p.clicks += r.m[0]; p.pos[m[2] === "close" ? "end" : m[2]] += r.m[0]; continue; }
    m = r.d[0].match(/^(hub|promo)-(.+)$/);
    if (m) { const p = (posts[m[2]] ||= postBlank()); p.inbound[m[1]] += r.m[0]; }
  }
  for (const r of pcu) { if (!/^\/shop-/.test(r.d[0])) continue; (posts[slugOf(r.d[0])] ||= postBlank()).clickers += r.m[1]; }
  const clickAgg = { channel: chu.map((r) => ({ k: r.d[0], clicks: r.m[0], users: r.m[1] })), source: sru.map((r) => ({ k: r.d[0], clicks: r.m[0], users: r.m[1] })),
    keyword: kwu.map((r) => ({ k: `${r.d[0]}\t${r.d[1]}`, clicks: r.m[0], users: r.m[1] })) };
  const sources = src.map((r) => ({ name: r.d[0], sessions: r.m[0], users: r.m[1] }));
  const kw = {};
  for (const r of ref) {
    let q = "", eng = /naver/.test(r.d[0]) ? "네이버" : /daum/.test(r.d[0]) ? "다음" : "줌";
    try { const u = new URL(r.d[0]); q = u.searchParams.get("query") || u.searchParams.get("q") || ""; } catch {}
    const k = `${eng}\t${q || "(검색어 미전달)"}\t${slugOf(r.d[1])}`; kw[k] = (kw[k] || 0) + r.m[0];
  }
  const keywords = Object.entries(kw).map(([k, n]) => { const [engine, query, post] = k.split("\t"); return { engine, query, post, sessions: n }; })
    .sort((a, b) => b.sessions - a.sessions);
  return { tot, series, posts, sources, keywords, clickSrc, clickAgg, google: await gsc(start, end) };
}
async function seq(fns) { const out = []; for (const f of fns) out.push(await f()); return out; }
const blank = () => ({ views: 0, viewers: 0, clicks: 0, clickers: 0 });
const postBlank = () => ({ views: 0, viewers: 0, clicks: 0, clickers: 0, pos: { top: 0, mid: 0, end: 0, pop: 0 }, inbound: { hub: 0, promo: 0 } });

async function gsc(start, end) {
  try {
    const last = add(kstToday(), -3); if (start > last) return { rows: [], note: "구글 검색 데이터는 2~3일 늦게 들어와 이 기간은 아직 없습니다." };
    const e = end > last ? last : end;
    const t = await token();
    const sites = await (await fetch("https://www.googleapis.com/webmasters/v3/sites", { headers: { Authorization: `Bearer ${t}` } })).json();
    const site = (sites.siteEntry || []).map((x) => x.siteUrl).find((u) => /aroundtool\.com/.test(u));
    if (!site) return { rows: [], note: "서치 콘솔 접근 권한이 없습니다." };
    const r = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
      method: "POST", headers: { Authorization: `Bearer ${t}`, "Content-Type": "application/json" },
      body: JSON.stringify({ startDate: iso(start), endDate: iso(e), dimensions: ["query", "page"], rowLimit: 100,
        dimensionFilterGroups: [{ filters: [{ dimension: "page", operator: "contains", expression: "/shop-" }] }] }) });
    const rows = ((await r.json()).rows || []).map((x) => ({ query: x.keys[0], post: slugOf(new URL(x.keys[1]).pathname), clicks: x.clicks, impressions: x.impressions, position: x.position }));
    return { rows: rows.sort((a, b) => b.clicks - a.clicks || b.impressions - a.impressions), note: `${iso(start)} ~ ${iso(e)} 서치 콘솔 기준` };
  } catch (err) { return { rows: [], note: `구글 검색어 조회 실패: ${err.message}` }; }
}

// ───────── 가짜 데이터 (화면 확인용) ─────────
function mock(start, end, bucket) {
  const r = (n) => Math.floor(Math.random() * n);
  const series = {};
  for (let d = start; d <= end; d = add(d, 1)) {
    const k = bucket === "day" ? ymd(d) : bucket === "month" ? ymd(d).slice(0, 6) : `${d.getUTCFullYear()}${String(Math.ceil((d - Date.UTC(d.getUTCFullYear(), 0, 1)) / 864e5 / 7) + 1).padStart(2, "0")}`;
    const s = (series[k] ||= blank()); const v = 20 + r(60); s.views += v; s.viewers += Math.ceil(v * 0.4); s.clicks += r(8); s.clickers += r(5);
  }
  const posts = {};
  for (const k of Object.keys(TITLES).slice(0, 17)) { const v = r(80); posts[k] = { views: v, viewers: Math.ceil(v * 0.5), clicks: r(10), clickers: r(6), pos: { top: r(5), mid: r(3), end: r(2), pop: r(4) }, inbound: { hub: r(5), promo: r(5) } }; }
  const tot = Object.values(series).reduce((a, s) => ({ views: a.views + s.views, viewers: a.viewers + s.viewers, clicks: a.clicks + s.clicks, clickers: a.clickers + s.clickers }), blank());
  return { tot, series, posts, sources: [{ name: "naver / organic", sessions: 30, users: 22 }, { name: "daum / organic", sessions: 12, users: 10 }, { name: "(direct) / (none)", sessions: 9, users: 4 }, { name: "google / organic", sessions: 5, users: 5 }],
    keywords: [{ engine: "다음", query: "로봇청소기 추천", post: "bespoke-ai-steam-ultra", sessions: 3 }, { engine: "네이버", query: "(검색어 미전달)", post: "galaxy-s26-ultra", sessions: 6 }],
    clickSrc: [{ channel: "Organic Search", source: "naver / organic", keyword: "갤럭시 s26 울트라 자급제", landing: "/shop-galaxy-s26-ultra.html", post: "galaxy-s26-ultra", pos: "top", clicks: 4, users: 3 },
      { channel: "Organic Search", source: "daum / organic", keyword: "로봇청소기 추천", landing: "/shop-bespoke-ai-steam-ultra.html", post: "bespoke-ai-steam-ultra", pos: "pop", clicks: 2, users: 2 },
      { channel: "Organic Search", source: "google / organic", keyword: "(검색어 미전달)", landing: "/shop-c-type-65w-charger.html", post: "c-type-65w-charger", pos: "mid", clicks: 1, users: 1 },
      { channel: "Direct", source: "(direct) / (none)", keyword: "(직접·내부)", landing: "/index.html", post: "jbl-authentics-200", pos: "top", clicks: 2, users: 1 }],
    clickAgg: { channel: [{ k: "Organic Search", clicks: 7, users: 5 }, { k: "Direct", clicks: 2, users: 1 }], source: [{ k: "naver / organic", clicks: 4, users: 3 }, { k: "daum / organic", clicks: 2, users: 2 }],
      keyword: [{ k: "갤럭시 s26 울트라 자급제\tnaver / organic", clicks: 4, users: 3 }, { k: "(not set)\t(direct) / (none)", clicks: 2, users: 1 }] },
    google: { rows: [{ query: "65w 충전기", post: "c-type-65w-charger", clicks: 2, impressions: 40, position: 8.2 }], note: "가짜 데이터" } };
}

// ───────── 그림 (SVG) ─────────
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const n = (x) => Math.round(x).toLocaleString("ko-KR");
const pct = (a, b) => (b ? `${(a / b * 100).toFixed(1)}%` : "–");
function niceMax(v) { if (v <= 5) return 5; const p = 10 ** Math.floor(Math.log10(v)); const m = v / p; return (m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * p; }

/** 세로 막대 (사람 수 + 중복 쌓기). items: [{label, people, dup, tip}] */
function columns(items, cls, unit) {
  const W = 640, H = 220, L = 34, B = 30, T = 18, R = 6;
  const max = niceMax(Math.max(1, ...items.map((i) => i.people + i.dup)));
  const slot = (W - L - R) / items.length, bw = Math.min(24, slot * 0.6);
  const y = (v) => T + (H - T - B) * (1 - v / max);
  let g = "";
  for (let k = 0; k <= 4; k++) { const v = max * k / 4, yy = y(v); g += `<line x1="${L}" x2="${W - R}" y1="${yy}" y2="${yy}" class="grid"/><text x="${L - 6}" y="${yy + 4}" class="tick" text-anchor="end">${v >= 1000 ? (v / 1000).toFixed(v % 1000 ? 1 : 0) + "K" : n(v)}</text>`; }
  items.forEach((it, i) => {
    const cx = L + slot * i + slot / 2, x = cx - bw / 2, tot = it.people + it.dup;
    const yp = y(it.people), yt = y(tot);
    const tip = esc(it.tip || `${it.label}: ${n(tot)}${unit} (사람 ${n(it.people)}, 중복 ${n(it.dup)})`);
    if (it.people > 0) g += `<path class="${cls}" d="${bar(x, yp, bw, y(0) - yp, it.dup > 0 ? 0 : 4)}"/>`;
    if (it.dup > 0) g += `<path class="${cls} dup" d="${bar(x, yt, bw, Math.max(0, yp - yt - (it.people > 0 ? 2 : 0)), 4)}"/>`;
    g += `<rect x="${cx - slot / 2}" y="${T}" width="${slot}" height="${H - T - B}" fill="transparent" data-tip="${tip}"/>`;
    if (items.length <= 14 && tot > 0) g += `<text x="${cx}" y="${yt - 5}" class="val" text-anchor="middle">${n(tot)}</text>`;
    const every = items.length > 14 ? Math.ceil(items.length / 8) : 1;
    if (i % every === 0 || i === items.length - 1) g += `<text x="${cx}" y="${H - 10}" class="tick" text-anchor="middle">${esc(it.label)}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" class="chart" role="img">${g}<line x1="${L}" x2="${W - R}" y1="${y(0)}" y2="${y(0)}" class="axis"/></svg>`;
}
function bar(x, y, w, h, r) {   // 위쪽만 둥근 막대
  if (h <= 0) return "";
  r = Math.min(r, w / 2, h);
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
}
/** 가로 막대 표. rows: [{label, value, note}] */
function hbars(rows, cls, unit = "") {
  const max = Math.max(1, ...rows.map((r) => r.value));
  return `<div class="hb">${rows.map((r) => `<div class="hb-row" data-tip="${esc(`${r.label}: ${n(r.value)}${unit}${r.note ? " · " + r.note : ""}`)}">
    <span class="hb-l">${esc(r.label)}</span><span class="hb-t"><i class="${cls}" style="width:${(r.value / max * 100).toFixed(1)}%"></i></span>
    <span class="hb-v">${n(r.value)}${unit}${r.note ? `<small>${esc(r.note)}</small>` : ""}</span></div>`).join("")}</div>`;
}
function delta(cur, prev) {
  if (prev === undefined || prev === null) return "";
  if (!prev && !cur) return `<span class="dl">변화 없음</span>`;
  if (!prev) return `<span class="dl up">▲ 새로 생김</span>`;
  if (prev < 20 || cur < 20) {   // 작은 숫자는 %가 과장돼 보여 횟수로
    const df = cur - prev;
    return `<span class="dl ${df > 0 ? "up" : df < 0 ? "down" : ""}">${n(prev)} → ${n(cur)} <small>(${df > 0 ? "+" : ""}${n(df)})</small></span>`;
  }
  const d = (cur - prev) / prev * 100;
  return `<span class="dl ${d > 0 ? "up" : d < 0 ? "down" : ""}">${d > 0 ? "▲" : d < 0 ? "▼" : "–"} ${Math.abs(d).toFixed(0)}% <small>(이전 ${n(prev)})</small></span>`;
}
function kpis(cur, prev) {
  const c = cur.tot, p = prev?.tot;
  const card = (lab, v, pv, sub) => `<div class="kpi"><p>${lab}</p><b>${v}</b>${sub ? `<em>${sub}</em>` : ""}${pv}</div>`;
  return `<div class="kpis">
    ${card("글 조회수", n(c.views), delta(c.views, p?.views), `본 사람 ${n(c.viewers)} · 중복 ${n(Math.max(0, c.views - c.viewers))}`)}
    ${card("브랜드커넥트 버튼 클릭", n(c.clicks), delta(c.clicks, p?.clicks), `누른 사람 ${n(c.clickers)} · 중복 ${n(Math.max(0, c.clicks - c.clickers))}`)}
    ${card("클릭률", pct(c.clicks, c.views), p ? `<span class="dl">이전 ${pct(p.clicks, p.views)}</span>` : "", "클릭 ÷ 조회수")}
    ${card("사람 기준 클릭률", pct(c.clickers, c.viewers), p ? `<span class="dl">이전 ${pct(p.clickers, p.viewers)}</span>` : "", "누른 사람 ÷ 본 사람")}
  </div>`;
}
function legend(cls) {
  return `<p class="lg"><span><i class="${cls}"></i>사람 수(중복 제외)</span><span><i class="${cls} dup"></i>중복(같은 사람의 반복)</span></p>`;
}
function trend(buckets, data, labelFn, titleTxt) {
  const v = buckets.map((k) => ({ label: labelFn(k), people: data.series[k]?.viewers || 0, dup: Math.max(0, (data.series[k]?.views || 0) - (data.series[k]?.viewers || 0)) }));
  const c = buckets.map((k) => ({ label: labelFn(k), people: data.series[k]?.clickers || 0, dup: Math.max(0, (data.series[k]?.clicks || 0) - (data.series[k]?.clickers || 0)) }));
  return `<section class="card"><h2>${titleTxt}</h2>
    <div class="two"><div><h3>글 조회수</h3>${legend("s1")}${columns(v, "s1", "회")}</div>
    <div><h3>브랜드커넥트 버튼 클릭</h3>${legend("s2")}${columns(c, "s2", "회")}</div></div>
    ${table(["기간", "조회수", "본 사람", "중복 조회", "BC 버튼 클릭", "누른 사람", "중복 클릭", "클릭률"], buckets.map((k) => {
      const s = data.series[k] || blank(); return [labelFn(k), n(s.views), n(s.viewers), n(Math.max(0, s.views - s.viewers)), n(s.clicks), n(s.clickers), n(Math.max(0, s.clicks - s.clickers)), pct(s.clicks, s.views)]; }), true)}
  </section>`;
}
function table(head, rows, numeric) {
  return `<div class="tw" tabindex="0"><table><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((r) =>
    `<tr>${r.map((c, i) => `<td${numeric && i ? ' class="r"' : ""}>${c}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
function postsSection(data, label) {
  const ps = Object.entries(data.posts).map(([k, p]) => ({ k, ...p })).sort((a, b) => b.clicks - a.clicks || b.views - a.views);
  const top = ps.filter((p) => p.views || p.clicks).slice(0, 12);
  const posTot = ps.reduce((a, p) => { for (const k in a) a[k] += p.pos[k]; return a; }, { top: 0, mid: 0, end: 0, pop: 0 });
  const POS = { top: "첫 버튼(사진 아래)", mid: "중간 버튼", end: "글 끝 버튼", pop: "3초 팝업" };
  return `<section class="card"><h2>글별 성과 · ${label}</h2>
    <div class="two"><div><h3>조회수 상위 (본 사람 기준 중복 표시)</h3>${hbars(top.slice().sort((a, b) => b.views - a.views).map((p) => ({ label: title(p.k), value: p.views, note: `본 사람 ${n(p.viewers)}${p.views > p.viewers ? ` · 중복 ${n(p.views - p.viewers)}` : ""}` })), "s1", "회")}</div>
    <div><h3>브랜드커넥트 버튼 클릭 상위</h3>${top.some((p) => p.clicks) ? hbars(top.filter((p) => p.clicks).map((p) => ({ label: title(p.k), value: p.clicks, note: `누른 사람 ${n(p.clickers)} · 클릭률 ${pct(p.clicks, p.views)}` })), "s2", "회") : `<p class="empty">아직 클릭이 없습니다.</p>`}
    <h3 style="margin-top:1.2rem">어느 버튼이 눌렸나</h3>${hbars(Object.entries(POS).map(([k, l]) => ({ label: l, value: posTot[k] })), "s2", "회")}</div></div>
    ${table(["글", "조회수", "본 사람", "중복", "BC 버튼 클릭", "누른 사람", "클릭률", "첫 버튼", "중간", "글 끝", "팝업", "목록·카드로 들어옴"],
      ps.filter((p) => p.views || p.clicks).map((p) => [esc(title(p.k)), n(p.views), n(p.viewers), n(Math.max(0, p.views - p.viewers)), n(p.clicks), n(p.clickers), pct(p.clicks, p.views), n(p.pos.top), n(p.pos.mid), n(p.pos.end), n(p.pos.pop), n(p.inbound.hub + p.inbound.promo)]), true)}
  </section>`;
}
const CH = { "Organic Search": "검색(오가닉)", "Direct": "직접 방문", "Referral": "다른 사이트 링크", "Organic Social": "SNS", "Paid Search": "검색 광고",
  "Paid Social": "SNS 광고", "Display": "배너 광고", "Unassigned": "분류 안 됨", "Email": "이메일", "Organic Shopping": "쇼핑 검색", "Organic Video": "동영상" };
const POSK = { top: "첫 버튼", mid: "중간", end: "글 끝", pop: "팝업" };
function clickersSection(data, label) {
  const rows = (data.clickSrc || []).filter((r) => r.clicks).sort((a, b) => b.clicks - a.clicks);
  if (!rows.length) return `<section class="card main"><h2>★ 브랜드커넥트 버튼을 누른 사람은 어디서 왔나 · ${label}</h2>
    <p class="empty">이 기간에는 브랜드커넥트 버튼 클릭이 없습니다. 클릭이 생기면 채널·검색어·들어온 글이 여기에 나옵니다.</p></section>`;
  const sum = (key) => { const o = {}; for (const r of rows) { const k = key(r); o[k] ||= { clicks: 0, users: 0 }; o[k].clicks += r.clicks; o[k].users += r.users; } return Object.entries(o).sort((a, b) => b[1].clicks - a[1].clicks); };
  const total = rows.reduce((a, r) => a + r.clicks, 0);
  // 사람 수는 묶음별로 따로 조회한 값(clickAgg)을 씁니다. 줄마다 더하면 같은 사람이 여러 번 세어집니다.
  const agg = (list, label) => list && list.length ? list.filter((x) => x.clicks).sort((a, b) => b.clicks - a.clicks).map((x) => [label(x.k), { clicks: x.clicks, users: x.users }]) : null;
  const A = data.clickAgg || {};
  const ch = agg(A.channel, (k) => CH[k] || k) || sum((r) => CH[r.channel] || r.channel), src = agg(A.source, (k) => k) || sum((r) => r.source);
  const kw = (agg(A.keyword, (k) => k) || sum((r) => `${r.keyword}\t${r.source}`)).filter(([k]) => !/^\(직접·내부\)|^\(not set\)/.test(k));
  const gq = (post) => (data.google.rows || []).filter((g) => g.post === post).slice(0, 3).map((g) => g.query).join(", ");
  return `<section class="card main"><h2>★ 브랜드커넥트 버튼을 누른 사람은 어디서 왔나 · ${label}</h2>
    <p class="note" style="margin:0 0 .8rem">‘제품 가격 알아보기·여행 비용 알아보기’ 버튼(브랜드 커넥트로 이동)을 누른 방문이 처음에 어떤 채널·검색어로 사이트에 들어왔는지입니다. 총 ${n(total)}회.</p>
    <div class="two"><div><h3>채널</h3>${hbars(ch.map(([k, v]) => ({ label: k, value: v.clicks, note: `${pct(v.clicks, total)} · 누른 사람 ${n(v.users)}` })), "s2", "회")}
      <h3 style="margin-top:1rem">소스 / 매체</h3>${hbars(src.slice(0, 8).map(([k, v]) => ({ label: k, value: v.clicks, note: `누른 사람 ${n(v.users)}` })), "s2", "회")}</div>
    <div><h3>검색 키워드</h3>${kw.length ? hbars(kw.slice(0, 10).map(([k, v]) => { const [q, s2] = k.split("\t"); return { label: q, value: v.clicks, note: `${s2} · 누른 사람 ${n(v.users)}` }; }), "s2", "회") : `<p class="empty">검색으로 들어와 누른 클릭이 없습니다.</p>`}
      <p class="note">네이버는 검색어를 넘기지 않는 경우가 많아 ‘(검색어 미전달)’로, 구글은 검색어를 넘기지 않아 아래 표에 서치 콘솔의 그 글 검색어를 ‘구글 추정’으로 붙였습니다.</p></div></div>
    ${table(["채널", "소스 / 매체", "검색어", "처음 들어온 페이지", "누른 글", "버튼", "클릭", "누른 사람"], rows.slice(0, 40).map((r) => [
      esc(CH[r.channel] || r.channel), esc(r.source), esc(/google/.test(r.source) && /미전달/.test(r.keyword) && gq(r.post) ? `구글 추정: ${gq(r.post)}` : r.keyword),
      esc(r.landing.startsWith("/shop-") ? title(slugOf(r.landing)) : r.landing), esc(title(r.post)), POSK[r.pos] || r.pos, n(r.clicks), n(r.users)]), false)}
  </section>`;
}
function sourcesSection(data, label) {
  const total = data.sources.reduce((a, s) => a + s.sessions, 0);
  const g = data.google;
  return `<section class="card"><h2>글을 본 사람의 유입 매체 · ${label}</h2>
    ${data.sources.length ? hbars(data.sources.slice(0, 10).map((s) => ({ label: s.name, value: s.sessions, note: `${pct(s.sessions, total)} · 사람 ${n(s.users)}` })), "s1", "회") : `<p class="empty">추천 글로 들어온 방문이 없습니다.</p>`}
    <p class="note">방문 = 추천 글로 처음 들어온 방문(세션). organic = 검색, referral = 다른 사이트 링크, (direct) = 주소 직접 입력·앱 등.</p>
  </section>
  <section class="card"><h2>오가닉 유입 키워드 · ${label}</h2>
    <div class="two"><div><h3>네이버·다음 검색어</h3>${data.keywords.length ? table(["검색엔진", "검색어", "들어온 글", "방문"], data.keywords.slice(0, 25).map((k) => [k.engine, esc(k.query), esc(title(k.post)), n(k.sessions)]), false)
      : `<p class="empty">이 기간 네이버·다음 검색 유입이 없습니다.</p>`}
      <p class="note">네이버는 검색어를 보내지 않는 경우가 많아 '(검색어 미전달)'로 표시됩니다. 전체 검색어는 네이버 서치어드바이저 → 리포트 → 검색 유입에서 볼 수 있습니다.</p></div>
    <div><h3>구글 검색어</h3>${g.rows.length ? table(["검색어", "들어온 글", "클릭", "노출", "평균 순위"], g.rows.slice(0, 25).map((x) => [esc(x.query), esc(title(x.post)), n(x.clicks), n(x.impressions), x.position.toFixed(1)]), false)
      : `<p class="empty">이 기간 구글 검색 노출이 없습니다.</p>`}<p class="note">${esc(g.note || "")}</p></div></div>
  </section>`;
}

// ───────── 보고서 종류 ─────────
const days = (s, e) => { const a = []; for (let d = s; d <= e; d = add(d, 1)) a.push(d); return a; };
const dayLabel = (k) => { const d = new Date(`${k.slice(0, 4)}-${k.slice(4, 6)}-${k.slice(6)}T00:00:00Z`); return `${md_(d)}(${DOW[d.getUTCDay()]})`; };
const weekLabel = (k) => `${+k.slice(4)}주`;
const monLabel = (k) => `${+k.slice(4)}월`;
function isoWeekKey(d) { const t = new Date(d); const day = (t.getUTCDay() + 6) % 7; t.setUTCDate(t.getUTCDate() - day + 3);
  const y = t.getUTCFullYear(), w = 1 + Math.round(((t - Date.UTC(y, 0, 4)) / 864e5 - 3 + ((new Date(Date.UTC(y, 0, 4)).getUTCDay() + 6) % 7)) / 7); return `${y}${String(w).padStart(2, "0")}`; }

// ───────── AI 유입 (ChatGPT·Perplexity·Gemini 등 AI 서비스에서 온 방문, 사이트 전체) ─────────
const AI_RE = "chatgpt\\.com|chat\\.openai\\.com|openai|perplexity|gemini\\.google|bard\\.google|claude\\.ai|copilot\\.microsoft|copilot\\.com|you\\.com|phind|deepseek|grok|meta\\.ai|kagi\\.com/assistant";
const AI_FILTER = { filter: { fieldName: "sessionSource", stringFilter: { matchType: "PARTIAL_REGEXP", value: AI_RE, caseSensitive: false } } };
async function aiVisits(start, end) {
  if (MOCK) return { sessions: 7, users: 6, sources: [{ name: "chatgpt.com", sessions: 4, users: 3 }, { name: "perplexity.ai", sessions: 2, users: 2 }, { name: "gemini.google.com", sessions: 1, users: 1 }] };
  try {
    const [rows, tot] = await Promise.all([ga(start, end, ["sessionSource"], ["sessions", "totalUsers"], AI_FILTER, 50), ga(start, end, [], ["sessions", "totalUsers"], AI_FILTER)]);
    return { sessions: tot[0]?.m[0] || 0, users: tot[0]?.m[1] || 0, sources: rows.map((r) => ({ name: r.d[0], sessions: r.m[0], users: r.m[1] })).sort((a, b) => b.sessions - a.sessions) };
  } catch (e) { ERRORS.push(`AI 유입: ${e.message}`); return null; }
}
function aiSection(a1, a0, a3) {
  if (!a1 || !a3) return `<section class="card"><h2>AI 유입</h2><p class="empty">AI 유입 숫자를 불러오지 못했습니다.</p></section>`;
  return `<section class="card"><h2>AI 유입 · 사이트 전체</h2>
    <p><b>어제 ${n(a1.sessions)}회</b> (사람 ${n(a1.users)}) · 그제 ${n(a0?.sessions || 0)}회 · 최근 3일 ${n(a3.sessions)}회 (사람 ${n(a3.users)})</p>
    ${a3.sources.length ? hbars(a3.sources.slice(0, 8).map((x) => ({ label: x.name, value: x.sessions, note: `사람 ${n(x.users)}` })), "s1", "회") : `<p class="empty">최근 3일 AI 서비스에서 들어온 방문이 없습니다.</p>`}
    <p class="note">ChatGPT·Perplexity·Gemini·Claude·Copilot 등에서 링크를 눌러 들어온 방문(세션)입니다. 추천 글만이 아니라 사이트 전체 기준이며, AI 서비스가 출처를 보내지 않으면 (direct)로 잡혀 실제보다 적을 수 있습니다.</p>
  </section>`;
}

// ───────── 사이트 전체 조회수 (추천 모음과 별개) ─────────
async function siteSeries(start, end, bucket) {
  if (MOCK) { const o = {}; for (const d of days(start, end)) { const k = bucket === "day" ? ymd(d) : isoWeekKey(d); const v = 40 + Math.floor(Math.random() * 60); (o[k] ||= { views: 0, users: 0, sessions: 0 }); o[k].views += v; o[k].users += Math.ceil(v / 4); o[k].sessions += Math.ceil(v / 3); } return o; }
  try {
    const rows = await ga(start, end, [bucket === "day" ? "date" : "isoYearIsoWeek"], ["screenPageViews", "totalUsers", "sessions"]);
    const o = {}; for (const r of rows) o[r.d[0]] = { views: r.m[0], users: r.m[1], sessions: r.m[2] }; return o;
  } catch (e) { ERRORS.push(`사이트 전체 조회수: ${e.message}`); return null; }
}
function siteSection(keys, ser, labelFn, titleTxt) {
  if (!ser) return `<section class="card"><h2>${titleTxt}</h2><p class="empty">사이트 전체 숫자를 불러오지 못했습니다.</p></section>`;
  const items = keys.map((k) => { const x = ser[k] || { views: 0, users: 0, sessions: 0 }; return { label: labelFn(k), people: x.views, dup: 0, tip: `${labelFn(k)}: 조회 ${n(x.views)} · 사용자 ${n(x.users)} · 방문 ${n(x.sessions)}` }; });
  const sum = keys.reduce((a, k) => a + (ser[k]?.views || 0), 0);
  return `<section class="card"><h2>${titleTxt}</h2>
    <p>합계 <b>${n(sum)}회</b> · 사이트의 모든 페이지(계산기·가이드·여행·추천 모음 등) 조회수입니다.</p>
    ${columns(items, "s3", "회")}
    ${table(["기간", "전체 조회수", "사용자", "방문"], keys.map((k) => { const x = ser[k] || { views: 0, users: 0, sessions: 0 }; return [labelFn(k), n(x.views), n(x.users), n(x.sessions)]; }), true)}
  </section>`;
}
const monday = (d) => add(d, -((d.getUTCDay() + 6) % 7));
const wkLabel = (k, all, last) => { const m = all.find((d) => isoWeekKey(d) === k); const sun = add(m, 6); return `${md_(m)}~${sun > last ? "(진행 중)" : md_(sun)}`; };
function ai7Section(a, ap) {
  if (!a) return `<section class="card"><h2>AI 유입</h2><p class="empty">AI 유입 숫자를 불러오지 못했습니다.</p></section>`;
  return `<section class="card"><h2>AI 유입 · 사이트 전체 · 최근 7일</h2>
    <p><b>${n(a.sessions)}회</b> (사람 ${n(a.users)}) ${delta(a.sessions, ap?.sessions)}</p>
    ${a.sources.length ? hbars(a.sources.slice(0, 8).map((x) => ({ label: x.name, value: x.sessions, note: `사람 ${n(x.users)}` })), "s1", "회") : `<p class="empty">최근 7일 AI 서비스에서 들어온 방문이 없습니다.</p>`}
    <p class="note">ChatGPT·Perplexity·Gemini·Claude·Copilot 등에서 링크를 눌러 들어온 방문(세션)입니다. AI 서비스가 출처를 보내지 않으면 (direct)로 잡혀 실제보다 적을 수 있습니다.</p>
  </section>`;
}

/** 일간 보고서: [일별 · 최근 7일] [주별 · 최근 8주] 탭 */
async function daily() {
  const y = add(TODAY, -1), s7 = add(y, -6), p7e = add(s7, -1), p7s = add(p7e, -6);
  const w8s = add(monday(y), -49);
  const [w7, p7, w8] = await seq([() => collect(s7, y, "day"), () => collect(p7s, p7e, "day"), () => collect(w8s, y, "week")]);
  const [ai7, aiP7] = await seq([() => aiVisits(s7, y), () => aiVisits(p7s, p7e)]);
  const [site7, site8] = await seq([() => siteSeries(s7, y, "day"), () => siteSeries(w8s, y, "week")]);
  const b7 = days(s7, y).map(ymd), all8 = days(w8s, y), wk = [...new Set(all8.map(isoWeekKey))];
  const wl = (k) => wkLabel(k, all8, y);
  // 주별 비교: 마지막으로 끝난 주 vs 그 전 주
  const done = wk.filter((k) => add(all8.find((d) => isoWeekKey(d) === k), 6) <= y);
  const lk = done[done.length - 1], pk = done[done.length - 2];
  const wkTot = (k) => ({ tot: { ...blank(), ...(w8.series[k] || {}) } });
  const yd = { tot: { ...blank(), ...(w7.series[ymd(y)] || {}) } }, yd0 = { tot: { ...blank(), ...(w7.series[ymd(add(y, -1))] || {}) } };
  const dayPane = `<section class="card"><h2>최근 7일 한눈에 (그 전 7일 대비)</h2>${kpis(w7, p7)}<p class="note">${md_(s7)}~${md_(y)} · 어제 숫자는 잠정치라 다음 날 조금 늘어날 수 있습니다.</p></section>
      ${siteSection(b7, site7, dayLabel, "사이트 전체 조회수 · 일별")}
      ${trend(b7, w7, dayLabel, "추천 모음 · 일별 (최근 7일)")}
      ${clickersSection(w7, "최근 7일")}
      ${ai7Section(ai7, aiP7)}
      ${postsSection(w7, "최근 7일")}${sourcesSection(w7, "최근 7일")}`;
  const weekPane = `<section class="card"><h2>지난주 한눈에 (${lk ? wl(lk) : ""} · 전주 대비)</h2>${lk ? kpis(wkTot(lk), pk ? wkTot(pk) : null) : `<p class="empty">끝난 주가 아직 없습니다.</p>`}<p class="note">주는 월~일 기준입니다. 이번 주는 진행 중이라 비교에서 뺐습니다.</p></section>
      ${siteSection(wk, site8, wl, "사이트 전체 조회수 · 주별")}
      ${trend(wk, w8, wl, "추천 모음 · 주별 (최근 8주)")}
      ${clickersSection(w8, "최근 8주")}
      ${postsSection(w8, "최근 8주")}${sourcesSection(w8, "최근 8주")}`;
  return { name: `daily-${iso(y)}`, title: `일간 보고서 · ${iso(y)}(${DOW[y.getUTCDay()]})`,
    sub: `최근 7일을 날짜별로, 최근 8주를 주별로 봅니다. 위 탭으로 바꿔 보세요. (${iso(TODAY)} 08시 기준)`,
    body: `<nav class="tabs" role="tablist"><button role="tab" aria-selected="true" data-pane="pd">일별 · 최근 7일</button><button role="tab" aria-selected="false" data-pane="pw">주별 · 최근 8주</button></nav>
      <div class="pane" id="pd">${dayPane}</div><div class="pane" id="pw" hidden>${weekPane}</div>`,
    kpi: yd.tot, prevKpi: yd0.tot, data: w7, ai: ai7, site: site7,
    // 데이터 보고판용: 일별·주별 표 (추천 모음 + 사이트 전체 조회수)
    days7: b7.map((k) => ({ key: k, label: dayLabel(k), ...blank(), ...(w7.series[k] || {}), site: site7?.[k]?.views ?? null })),
    weeks8: wk.map((k) => ({ key: k, label: wl(k), done: done.includes(k), ...blank(), ...(w8.series[k] || {}), site: site8?.[k]?.views ?? null })),
    clickSrc7: Object.values((w7.clickSrc || []).reduce((o, r) => { const k = `${r.channel}\t${r.keyword}`; (o[k] ||= { channel: r.channel, keyword: r.keyword, clicks: 0 }).clicks += r.clicks; return o; }, {})).sort((a, b) => b.clicks - a.clicks).slice(0, 10) };
}
async function weekly() {
  const end = add(TODAY, -((TODAY.getUTCDay() + 6) % 7) - 1);   // 지난 일요일
  const start = add(end, -6), ps = add(start, -7), pe = add(start, -1), w4s = add(start, -21);
  const [cur, prev, w4] = await seq([() => collect(start, end, "day"), () => collect(ps, pe, "day"), () => collect(w4s, end, "week")]);
  const wk = [...new Set(days(w4s, end).map(isoWeekKey))];
  return { name: `weekly-${iso(start)}`, title: `주간 보고서 · ${md_(start)}(월) ~ ${md_(end)}(일)`,
    sub: `지난주 월~일 결과를 그 전 주와 비교하고, 최근 4주 흐름을 함께 봅니다.`,
    body: `<section class="card"><h2>지난주 한눈에 (전주 대비)</h2>${kpis(cur, prev)}</section>
      ${clickersSection(cur, "이 기간")}
      ${trend(days(start, end).map(ymd), cur, dayLabel, "요일별")}
      ${trend(wk, w4, (k) => { const m = days(w4s, end).find((d) => isoWeekKey(d) === k); return `${md_(m)}~`; }, "최근 4주 (주별 누적)")}
      ${postsSection(cur, "지난주")}${sourcesSection(cur, "지난주")}`, kpi: cur.tot, prevKpi: prev.tot, data: cur };
}
async function monthly() {
  const y = TODAY.getUTCFullYear(), m = TODAY.getUTCMonth() - 1;
  const start = monthStart(y, m), end = monthEnd(y, m), ps = monthStart(y, m - 1), pe = monthEnd(y, m - 1);
  const m3s = monthStart(y, m - 2), w4s = add(end, -27);
  const [cur, prev, m3, w4] = await seq([() => collect(start, end, "day"), () => collect(ps, pe, "day"), () => collect(m3s, end, "month"), () => collect(w4s, end, "week")]);
  const wk = [...new Set(days(w4s, end).map(isoWeekKey))];
  return { name: `monthly-${iso(start).slice(0, 7)}`, title: `월간 보고서 · ${start.getUTCFullYear()}년 ${start.getUTCMonth() + 1}월`,
    sub: `${iso(start)} ~ ${iso(end)} 결과를 전월과 비교하고, 최근 4주·최근 3개월 누적을 함께 봅니다.`,
    body: `<section class="card"><h2>지난달 한눈에 (전월 대비)</h2>${kpis(cur, prev)}</section>
      ${clickersSection(cur, "이 기간")}
      ${trend(days(start, end).map(ymd), cur, (k) => `${+k.slice(6)}일`, "일별")}
      ${trend(wk, w4, (k) => { const d = days(w4s, end).find((x) => isoWeekKey(x) === k); return `${md_(d)}~`; }, "최근 4주 (주별 누적)")}
      ${trend([0, 1, 2].map((i) => ymd(monthStart(y, m - 2 + i)).slice(0, 6)), m3, monLabel, "최근 3개월 (월별 누적)")}
      ${postsSection(cur, "지난달")}${sourcesSection(cur, "지난달")}`, kpi: cur.tot, prevKpi: prev.tot, data: cur };
}
async function quarterly() {
  const y0 = TODAY.getUTCFullYear(), qm = Math.floor(TODAY.getUTCMonth() / 3) * 3 - 3;
  const start = monthStart(y0, qm), end = monthEnd(y0, qm + 2), ps = monthStart(y0, qm - 3), pe = monthEnd(y0, qm - 1);
  const [cur, prev, six] = await seq([() => collect(start, end, "month"), () => collect(ps, pe, "month"), () => collect(ps, end, "month")]);
  const q = Math.floor(start.getUTCMonth() / 3) + 1;
  return { name: `quarterly-${start.getUTCFullYear()}-Q${q}`, title: `분기 보고서 · ${start.getUTCFullYear()}년 ${q}분기`,
    sub: `${iso(start)} ~ ${iso(end)} 결과를 직전 분기와 비교합니다.`,
    body: `<section class="card"><h2>분기 한눈에 (직전 분기 대비)</h2>${kpis(cur, prev)}</section>
      ${clickersSection(cur, "이 기간")}
      ${trend([0, 1, 2, 3, 4, 5].map((i) => ymd(monthStart(y0, qm - 3 + i)).slice(0, 6)), six, monLabel, "최근 6개월 (월별)")}
      ${postsSection(cur, `${q}분기`)}${sourcesSection(cur, `${q}분기`)}`, kpi: cur.tot, prevKpi: prev.tot, data: cur };
}
async function yearly() {
  const yy = TODAY.getUTCFullYear() - 1, start = monthStart(yy, 0), end = monthEnd(yy, 11);
  const [cur, prev] = await seq([() => collect(start, end, "month"), () => collect(monthStart(yy - 1, 0), monthEnd(yy - 1, 11), "month")]);
  return { name: `yearly-${yy}`, title: `연간 보고서 · ${yy}년`, sub: `${yy}년 1~12월 결과를 전년과 비교합니다.`,
    body: `<section class="card"><h2>한 해 한눈에 (전년 대비)</h2>${kpis(cur, prev)}</section>
      ${clickersSection(cur, "이 기간")}
      ${trend([...Array(12).keys()].map((i) => ymd(monthStart(yy, i)).slice(0, 6)), cur, monLabel, "월별")}
      ${postsSection(cur, `${yy}년`)}${sourcesSection(cur, `${yy}년`)}`, kpi: cur.tot, prevKpi: prev.tot, data: cur };
}

// ───────── HTML ─────────
function page(rep) {
  return `<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(rep.title)} — 어라운드툴 추천 모음</title><style>
:root{--bg:#f4f3ef;--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--ink3:#76756f;--line:#e4e2dc;--s1:#2a78d6;--s2:#eb6834;--s3:#1f9d6a;--up:#0c7a43;--down:#b42318}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121211;--surface:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--ink3:#9a998f;--line:#33332f;--s1:#3987e5;--s2:#d95926;--up:#4cc38a;--down:#f97066}}
:root[data-theme="dark"]{--bg:#121211;--surface:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--ink3:#9a998f;--line:#33332f;--s1:#3987e5;--s2:#d95926;--up:#4cc38a;--down:#f97066}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 "Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
.wrap{max-width:1040px;margin:0 auto;padding:20px 16px 48px}header h1{font-size:1.45rem;margin:0 0 .25rem}header p{margin:0;color:var(--ink2)}
.card.main{border:2px solid var(--s2)}.card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:18px 18px 14px;margin-top:16px}
h2{font-size:1.08rem;margin:0 0 .8rem}h3{font-size:.9rem;margin:.2rem 0 .4rem;color:var(--ink2);font-weight:600}
.kpis{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}@media(min-width:760px){.kpis{grid-template-columns:repeat(4,1fr)}}
.kpi{border:1px solid var(--line);border-radius:12px;padding:12px}.kpi p{margin:0;color:var(--ink2);font-size:.82rem}.kpi b{display:block;font-size:1.7rem;line-height:1.2;margin:.2rem 0}
.kpi em{display:block;font-style:normal;font-size:.78rem;color:var(--ink3)}.dl{display:block;font-size:.8rem;margin-top:.3rem;color:var(--ink2)}.dl.up{color:var(--up)}.dl.down{color:var(--down)}.dl small{color:var(--ink3)}
.two{display:grid;gap:18px}.two>div{min-width:0}@media(min-width:760px){.two{grid-template-columns:1fr 1fr}}
.chart{width:100%;height:auto;display:block}.grid{stroke:var(--line);stroke-width:1}.axis{stroke:var(--ink3);stroke-width:1}.tick{fill:var(--ink3);font-size:11px}.val{fill:var(--ink2);font-size:11px;font-weight:600}
.s3{fill:var(--s3);background:var(--s3)}.s1{fill:var(--s1);background:var(--s1)}.s2{fill:var(--s2);background:var(--s2)}.dup{opacity:.38}
.lg{display:flex;gap:14px;flex-wrap:wrap;margin:0 0 .2rem;font-size:.76rem;color:var(--ink2)}.lg i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.hb-row{display:grid;grid-template-columns:minmax(90px,38%) 1fr auto;gap:8px;align-items:center;padding:4px 0;font-size:.84rem}
.hb-l{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.hb-t{height:12px;background:transparent;border-radius:0 4px 4px 0}.hb-t i{display:block;height:12px;border-radius:0 4px 4px 0;min-width:2px}
.hb-v{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.hb-v small{display:block;color:var(--ink3);font-size:.72rem}
.tw{overflow-x:auto;margin-top:12px}table{border-collapse:collapse;width:100%;font-size:.82rem}th,td{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;white-space:nowrap}
th{color:var(--ink2);font-weight:600;background:var(--bg)}td.r{text-align:right;font-variant-numeric:tabular-nums}
.note{font-size:.76rem;color:var(--ink3);margin:.5rem 0 0}.empty{color:var(--ink3);font-size:.86rem;margin:.4rem 0}
.foot{font-size:.76rem;color:var(--ink3);margin-top:18px;line-height:1.7}
.tabs{position:sticky;top:0;z-index:5;display:flex;gap:8px;padding:12px 0;margin-top:8px;background:var(--bg)}.tabs button{flex:1;font:600 .92rem inherit;font-family:inherit;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink2);cursor:pointer}.tabs button[aria-selected="true"]{background:var(--ink);color:var(--surface);border-color:var(--ink)}[hidden]{display:none!important}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--surface);font-size:.78rem;padding:6px 9px;border-radius:8px;max-width:280px;display:none;z-index:9}
</style></head><body><div class="wrap">
<header><h1>${esc(rep.title)}</h1><p>${esc(rep.sub)}</p></header>
${rep.body}
${ERRORS.length ? `<p class="foot" style="color:var(--down)">일부 숫자를 불러오지 못했습니다: ${esc([...new Set(ERRORS)].join(" / "))}</p>` : ""}
<p class="foot">· 사람 수 = 같은 기기·브라우저를 한 사람으로 센 값(GA4). 중복 = 횟수 − 사람 수. GA4는 개인정보 보호로 IP 주소를 제공하지 않아 같은 와이파이의 다른 기기는 다른 사람으로 셉니다.<br>
· 브랜드커넥트(BC) 버튼 = 네이버 브랜드 커넥트(구매·예약 페이지)로 가는 '제품 가격 알아보기·여행 비용 알아보기' 버튼(첫 버튼·중간·글 끝·팝업). 실제 구매 수는 네이버 커넥트 관리 화면에서 확인하세요.<br>
· 만든 시각 ${new Date().toISOString().slice(0, 16).replace("T", " ")} UTC · GA4 속성 ${PROPERTY}</p></div>
<div id="tip" role="tooltip"></div>
<script>(function(){document.querySelectorAll('.tabs button').forEach(function(b){b.onclick=function(){document.querySelectorAll('.tabs button').forEach(function(x){x.setAttribute('aria-selected',x===b);document.getElementById(x.dataset.pane).hidden=x!==b})}})})();(function(){var t=document.getElementById('tip');document.addEventListener('mousemove',function(e){var el=e.target.closest&&e.target.closest('[data-tip]');if(!el){t.style.display='none';return}t.textContent=el.getAttribute('data-tip');t.style.display='block';t.style.left=Math.min(e.clientX+12,innerWidth-290)+'px';t.style.top=(e.clientY+14)+'px'});
document.addEventListener('click',function(e){var el=e.target.closest&&e.target.closest('[data-tip]');if(!el){t.style.display='none';return}var r=el.getBoundingClientRect();t.textContent=el.getAttribute('data-tip');t.style.display='block';t.style.left=Math.min(r.left,innerWidth-290)+'px';t.style.top=(r.top-36)+'px'})})();</script>
</body></html>`;
}


// ───────── 사이트 전체 유입 KPI (팀 회의·/jack/ 용) ─────────
async function siteKpi() {
  const y = add(TODAY, -1), s7 = add(y, -6), p7e = add(s7, -1), p7s = add(p7e, -6), s28 = add(y, -27);
  const tot = async (a, b) => { const r = await ga(a, b, [], ["totalUsers", "sessions", "screenPageViews"]); const m = r[0] ? r[0].m : [0, 0, 0]; return { users: m[0], sessions: m[1], views: m[2] }; };
  const org = async (a, b) => { const r = await ga(a, b, ["sessionDefaultChannelGroup"], ["sessions"]); const o = {}; for (const x of r) o[x.d[0]] = x.m[0]; return o; };
  const [aiCur, aiPrev] = await seq([() => aiVisits(s7, y), () => aiVisits(p7s, p7e)]);
  const [cur, prev, chCur, chPrev, series, land] = await seq([() => tot(s7, y), () => tot(p7s, p7e), () => org(s7, y), () => org(p7s, p7e),
    () => ga(s28, y, ["date"], ["totalUsers", "sessions"]), () => ga(s7, y, ["landingPage"], ["sessions"], null, 10)]);
  // K링크 지표 (2026-11-12 컨펌 i261112-02): /klink/ 조회·사용자, 사이트 글에서 K링크로 넘어온 조회(pageReferrer 기준 — 클릭 이벤트가 따로 없음)
  let klink = null;
  try {
    const kf = { filter: { fieldName: "pagePath", stringFilter: { matchType: "BEGINS_WITH", value: "/klink/" } } };
    const kOne = async (a, b) => {
      const [t0, rf] = await seq([() => ga(a, b, [], ["screenPageViews", "totalUsers"], kf), () => ga(a, b, ["pageReferrer"], ["screenPageViews"], kf, 1000)]);
      const m = t0[0] ? t0[0].m : [0, 0]; let fromSite = 0, fromTravel = 0;
      for (const x of rf) { const u = x.d[0] || ""; if (/aroundtool\.com/.test(u) && !/\/klink\//.test(u)) { fromSite += x.m[0]; if (/\/travel[-.]/.test(u)) fromTravel += x.m[0]; } }
      // 여행 글 → K링크: fromTravel 은 이전 페이지(pageReferrer)가 /travel-*.html 인 /klink/ 조회(같은 사이트 안에서는 브라우저가 전체 주소를 보냄 — 2026-11-13 확인),
      //   klink_from_travel 은 여행 가이드 'K링크에서 이 코스 담기' 버튼 클릭 수(i261113-01, 여행 글 쪽에서 직접 잼)
      // 이용 이벤트 (i261112-14): klink_save 저장 · klink_course 코스 담기 · klink_plan 일정 만들기 · klink_prep 준비 탭 · klink_out 어라운드툴 글·계산기로 이동
      const ev = { klink_save: 0, klink_course: 0, klink_plan: 0, klink_prep: 0, klink_out: 0, klink_from_travel: 0, klink_share_create: 0, klink_share_copy: 0, klink_share_native: 0, klink_plan_image: 0, klink_send: 0, klink_nav: 0, klink_req_send: 0 };   // 2026-12-14 아이디어 40: 공유·이미지 저장·지도 앱 보내기·제보 추가
      try {
        const er = await ga(a, b, ["eventName"], ["eventCount"], { filter: { fieldName: "eventName", stringFilter: { matchType: "FULL_REGEXP", value: "klink_(save|course|plan|prep|out|from_travel|share_create|share_copy|share_native|plan_image|send|nav|req_send)" } } }, 20);
        for (const x of er) if (x.d[0] in ev) ev[x.d[0]] = x.m[0];
      } catch (e) { ev.error = e.message; }
      // 2026-12-24 R8 (대표 컨펌): 어디서 멈추는지 — 단계마다 사람 수(한 사람은 한 번). 코스·테마·떠몽이·행사로 담은 것도 '담기'에 넣는다
      const who = async (re) => { const x = await ga(a, b, [], ["totalUsers", "eventCount"], { filter: { fieldName: "eventName", stringFilter: { matchType: "FULL_REGEXP", value: re } } }); return x[0] ? { users: x[0].m[0], count: x[0].m[1] } : { users: 0, count: 0 }; };
      const flow = {}, use = {};
      try {
        const S = { pick: "klink_(save|course|theme_take|ai_take|event_save|event_plan|mbti)", plan: "klink_(plan|course|theme_take|ai_take|event_plan|mbti)", fix: "klink_plan_fix", keep: "klink_(share_create|share_copy|share_native|plan_image|calendar|send)" };
        for (const k in S) flow[k] = await who(S[k]);
        const U = { ai: "klink_ai_(ask|course)", theme: "klink_theme_view", event: "klink_event_(save|plan|list|open)", map: "klink_(view|map_swipe)", mbti: "klink_mbti(_pick)?" };
        for (const k in U) use[k] = await who(U[k]);
      } catch (e) { flow.error = e.message; }
      return { views: m[0], users: m[1], fromSite, fromTravel, events: ev, flow, use };
    };
    const [kc, kp] = await seq([() => kOne(s7, y), () => kOne(p7s, p7e)]);
    klink = { cur: kc, prev: kp, note: "fromSite/fromTravel = 사이트 글(여행 글)에서 넘어온 /klink/ 조회(이전 페이지 기준)" };
  } catch (e) { klink = { error: e.message }; }
  // 매체별 유입 (2026-11-26 대표 지시): 최근 7일 일별 + 월별(2026-08~). 검색엔진은 출처(source) 기준으로 나눈다.
  let media = null;
  try {
    const KEYS = ["google", "naver", "daum", "bing", "ai", "direct", "other"];
    const kind = (src, med) => { const s = (src || "").toLowerCase(), m = (med || "").toLowerCase();
      if (/cpc|ppc|paid|display/.test(m)) return "other";
      if (/chatgpt|openai|perplexity|gemini|claude|copilot|bard|you\.com/.test(s)) return "ai";
      if (s === "(direct)" || m === "(none)") return "direct";
      if (/naver/.test(s)) return "naver"; if (/daum/.test(s)) return "daum";
      if (/bing|msn/.test(s)) return "bing"; if (/^google$|google\.|search\.google/.test(s) && m !== "referral") return "google";
      return "other"; };
    const blank = () => Object.fromEntries(KEYS.map((k) => [k, 0]));
    const mStart = new Date(Date.UTC(2026, 7, 1));
    const [dRows, mRows] = await seq([() => ga(s7, y, ["date", "sessionSource", "sessionMedium"], ["sessions"], null, 5000),
      () => ga(mStart, y, ["yearMonth", "sessionSource", "sessionMedium"], ["sessions"], null, 10000)]);
    const roll = (rows) => { const o = {}; for (const x of rows) { const k = x.d[0]; o[k] = o[k] || blank(); o[k][kind(x.d[1], x.d[2])] += x.m[0]; } return o; };
    const dd = roll(dRows), mm = roll(mRows);
    const fin = (o, key, lab) => Object.keys(o).sort().map((k) => ({ [key]: lab(k), ...o[k], total: KEYS.reduce((a, q) => a + o[k][q], 0) }));
    media = { keys: KEYS, daily: fin(dd, "date", (k) => `${k.slice(0, 4)}-${k.slice(4, 6)}-${k.slice(6)}`), monthly: fin(mm, "month", (k) => `${k.slice(0, 4)}-${k.slice(4)}`),
      note: "세션 기준. google·naver·daum·bing = 각 검색엔진(자연 검색), ai = ChatGPT·Perplexity 등, direct = 직접 방문, other = SNS·다른 사이트·광고" };
  } catch (e) { media = { error: e.message }; }
  // 2026-12-14 대표 지시: 매일 보고에 구글 노출(서치콘솔, 일별 최근 14일)
  let gscDaily = null;
  try {
    const t = await token();
    const sites = await (await fetch("https://www.googleapis.com/webmasters/v3/sites", { headers: { Authorization: `Bearer ${t}` } })).json();
    const site = (sites.siteEntry || []).map((x) => x.siteUrl).find((u) => /aroundtool\.com/.test(u));
    if (site) {
      const end = add(kstToday(), -1), start = add(end, -13);
      const r = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
        method: "POST", headers: { Authorization: `Bearer ${t}`, "Content-Type": "application/json" },
        body: JSON.stringify({ startDate: iso(start), endDate: iso(end), dimensions: ["date"], rowLimit: 100 }) });
      const rows = (await r.json()).rows || [];
      gscDaily = { note: "서치콘솔은 2~3일 늦게 집계", daily: rows.map((x) => ({ date: x.keys[0], impressions: x.impressions, clicks: x.clicks, position: Math.round(x.position * 10) / 10 })) };
      // 집계된 마지막 날의 구글 노출 상위 10개 글(노출·클릭·평균 순위)
      const lastDay = rows.length ? rows[rows.length - 1].keys[0] : null;
      if (lastDay) {
        const pr = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
          method: "POST", headers: { Authorization: `Bearer ${t}`, "Content-Type": "application/json" },
          body: JSON.stringify({ startDate: lastDay, endDate: lastDay, dimensions: ["page"], rowLimit: 200 }) });
        const prow = (await pr.json()).rows || [];
        gscDaily.topDate = lastDay;
        gscDaily.top = prow.sort((a, b) => b.impressions - a.impressions || b.clicks - a.clicks).slice(0, 10)
          .map((x) => ({ page: x.keys[0].replace(/^https?:\/\/(www\.)?aroundtool\.com/, ""), impressions: x.impressions, clicks: x.clicks, position: Math.round(x.position * 10) / 10 }));
      }
    }
  } catch (e) { gscDaily = { error: e.message }; }
  // 네이버 어제 상위 10개 글: 네이버는 노출수 API가 없어 GA4 네이버 유입 세션(=클릭) 기준
  let naverTop = null;
  try {
    const NF = { filter: { fieldName: "sessionSource", stringFilter: { matchType: "CONTAINS", value: "naver", caseSensitive: false } } };
    const rows = await ga(y, y, ["landingPage"], ["sessions", "totalUsers"], NF, 200);
    naverTop = { date: iso(y), note: "네이버는 노출수를 제공하는 API가 없어 GA4 네이버 유입 세션(클릭) 기준",
      top: rows.sort((a, b) => b.m[0] - a.m[0]).slice(0, 10).map((x) => ({ page: x.d[0], sessions: x.m[0], users: x.m[1] })) };
  } catch (e) { naverTop = { error: e.message }; }
  // 2026-12-17 대표 지시: 어제 주요 클릭(cta_click) 상세 — 글·버튼·유입·기기·지역·시간, 같은 사람 추정용
  let keyClicks = null;
  try {
    const CF = F.cta;
    const det = await ga(y, y, ["pagePath", "linkId", "sessionSourceMedium", "searchTerm", "deviceCategory", "city", "browser", "dateHour"], ["eventCount", "totalUsers"], CF, 500);
    const tot = await ga(y, y, ["eventName"], ["eventCount", "totalUsers"], CF, 5);
    keyClicks = { date: iso(y), total: tot[0] ? { clicks: tot[0].m[0], users: tot[0].m[1] } : { clicks: 0, users: 0 },
      rows: det.map((x) => ({ page: x.d[0], link: x.d[1], source: x.d[2], keyword: (!x.d[3] || x.d[3] === "(not set)") ? "" : x.d[3], device: x.d[4], city: x.d[5], browser: x.d[6], hour: x.d[7].slice(8), clicks: x.m[0] }))
        .sort((a, b) => a.hour.localeCompare(b.hour)) };
  } catch (e) { keyClicks = { error: e.message }; }
  // 2026-12-24 대표 지시: 로그인 시작(story_login_start, 카카오/구글) 수 — 가입 완료가 아니라 시도 수. method 는 GA4 맞춤 측정기준(customEvent:method)이 없으면 합계만.
  let logins = null;
  try {
    const LF = { filter: { fieldName: "eventName", stringFilter: { value: "story_login_start" } } };
    const s7 = add(y, -6);
    const daily = await ga(s7, y, ["date"], ["eventCount", "totalUsers"], LF, 20);
    logins = { date: iso(y), note: "story_login_start(로그인 버튼 누름) 기준. 실제 가입 완료 수 아님",
      daily: daily.map((x) => ({ date: x.d[0], events: x.m[0], users: x.m[1] })).sort((a, b) => a.date.localeCompare(b.date)) };
    try {
      const byM = await ga(s7, y, ["date", "customEvent:method"], ["eventCount"], LF, 100);
      logins.byMethod = byM.map((x) => ({ date: x.d[0], method: x.d[1], events: x.m[0] })).sort((a, b) => a.date.localeCompare(b.date));
    } catch (e) { logins.byMethodError = e.message.slice(0, 120); }
  } catch (e) { logins = { error: e.message }; }
  // 2026-12-24 대표 지시: 직접((direct) / (none)) 유입 세션 상세 — 출처는 알 수 없고, 시작 글·기기·브라우저·지역·신규/재방문으로 좁혀 본다
  let directDetail = null;
  try {
    const DF = { filter: { fieldName: "sessionSourceMedium", stringFilter: { value: "(direct) / (none)" } } };
    const det = await ga(y, y, ["landingPage", "deviceCategory", "browser", "city", "newVsReturning"], ["sessions", "totalUsers"], DF, 500);
    const top = (i, n = 8) => { const m = {}; det.forEach((x) => { m[x.d[i]] = (m[x.d[i]] || 0) + x.m[0]; }); return Object.entries(m).sort((a, b) => b[1] - a[1]).slice(0, n).map(([k, v]) => ({ name: k, sessions: v })); };
    directDetail = { date: iso(y), total: det.reduce((a, x) => a + x.m[0], 0), landing: top(0), device: top(1), browser: top(2), city: top(3), visitor: top(4),
      rows: det.sort((a, b) => b.m[0] - a.m[0]).slice(0, 30).map((x) => ({ page: x.d[0], device: x.d[1], browser: x.d[2], city: x.d[3], visitor: x.d[4], sessions: x.m[0], users: x.m[1] })) };
  } catch (e) { directDetail = { error: e.message }; }
  // 2026-12-24 R7 (대표 컨펌): 기계로 보이는 방문을 따로 뺀 하루 방문. 추정 기준: 직접 유입 + PC + 한국이 아닌 곳 + 바로 나감(참여하지 않은 방문)
  let people = null;
  try {
    const all = await ga(s7, y, ["date"], ["sessions", "totalUsers"]);
    const bot = await ga(s7, y, ["date", "country"], ["sessions", "engagedSessions"], { andGroup: { expressions: [
      { filter: { fieldName: "sessionSourceMedium", stringFilter: { value: "(direct) / (none)" } } }, { filter: { fieldName: "deviceCategory", stringFilter: { value: "desktop" } } },
      { notExpression: { filter: { fieldName: "country", stringFilter: { value: "South Korea" } } } }] } }, 1000);
    // 2026-12-28 대표 컨펌: 화면 1280x900인 리눅스 PC와, 해외에서 온 페이스북 확인 방문도 기계로 본다(머문 것으로 잡혀도 뺀다). 앞 기준과 겹치는 방문은 한 번만 센다
    const bot2 = await ga(s7, y, ["date", "country", "sessionSourceMedium", "deviceCategory", "operatingSystem", "screenResolution"], ["sessions", "engagedSessions"], { orGroup: { expressions: [
      { andGroup: { expressions: [{ filter: { fieldName: "operatingSystem", stringFilter: { value: "Linux" } } }, { filter: { fieldName: "screenResolution", stringFilter: { value: "1280x900" } } }] } },
      { andGroup: { expressions: [{ filter: { fieldName: "sessionSource", stringFilter: { matchType: "CONTAINS", value: "facebook" } } }, { notExpression: { filter: { fieldName: "country", stringFilter: { value: "South Korea" } } } }] } }] } }, 1000);
    const B = {}, K = {}; const put = (d, k, n) => { B[d] = (B[d] || 0) + n; (K[d] = K[d] || { far: 0, linux: 0, facebook: 0 })[k] += n; };
    bot.forEach((x) => put(x.d[0], "far", Math.max(0, x.m[0] - x.m[1])));
    bot2.forEach((x) => { const [d, c, sm, dev, os, scr] = x.d, seen = sm === "(direct) / (none)" && dev === "desktop" && c !== "South Korea"; put(d, os === "Linux" && scr === "1280x900" ? "linux" : "facebook", seen ? x.m[1] : x.m[0]); });
    people = { rule: "기계 추정 기준: ① 직접 유입 · PC · 해외 · 바로 나감 ② 리눅스 PC 1280x900 ③ 해외에서 온 페이스북 확인 방문", since: "2026-12-29",
      note: "bot = 기계 추정(①+②+③, 겹치면 한 번). people = 전체 방문 - bot. kinds = far ①, linux ②, facebook ③. 2026-12-29 보고부터 ②③을 더해서, 그 전 보고의 '사람 방문(추정)'과는 바로 견주지 않는다(아래 7일 값은 모두 새 기준)", kinds: K, daily: all.map((x) => ({ date: x.d[0], sessions: x.m[0], users: x.m[1], bot: B[x.d[0]] || 0, people: x.m[0] - (B[x.d[0]] || 0) })).sort((a, b) => a.date.localeCompare(b.date)) };
  } catch (e) { people = { error: e.message }; }
  // 2026-12-24 대표 지시: 실제 가입 수(카카오/구글) — Supabase 회원 DB. 이메일 등 개인정보는 읽어도 저장하지 않고 날짜·가입 방식만 센다.
  let signups = null;
  try {
    const SU = (process.env.SUPABASE_URL || "").replace(/\/+$/, "").replace(/\/rest\/v1$/, ""), SK = process.env.SUPABASE_SECRET_KEY || "";
    if (!SU || !SK) throw new Error("SUPABASE_URL/SUPABASE_SERVICE_KEY 비밀값 없음");
    const users = [];
    for (let pg = 1; pg <= 20; pg++) {
      const r = await fetch(`${SU}/auth/v1/admin/users?page=${pg}&per_page=1000`, { headers: { apikey: SK, Authorization: "Bearer " + SK } });
      if (!r.ok) throw new Error(`Supabase ${r.status}`);
      const part = (await r.json()).users || [];
      users.push(...part);
      if (part.length < 1000) break;
    }
    const kst = (t) => iso(new Date(new Date(t).getTime() + 9 * 36e5));
    const days = []; for (let i = 6; i >= 0; i--) days.push(iso(add(y, -i)));
    const daily = days.map((d) => ({ date: d, kakao: 0, google: 0, other: 0, total: 0 }));
    for (const u of users) {
      if (!u.created_at) continue;
      const row = daily.find((x) => x.date === kst(u.created_at)); if (!row) continue;
      const pv = (u.app_metadata && u.app_metadata.provider) || "kakao";
      row[pv === "kakao" ? "kakao" : pv === "google" ? "google" : "other"]++; row.total++;
    }
    signups = { date: iso(y), note: "Supabase 회원 DB 기준 가입 완료(한국 날짜)", totalMembers: users.length, daily };
    // 2026-12-29 대표 지시: 회원 활동. 이 파일은 공개 브랜치에 올라가므로 합친 사람 수만 센다. 회원 한 사람씩의 줄·이름·id·시각은 넣지 않는다.
    // K링크에 저장한 여행은 처리방침이 '본인만 볼 수 있다'고 약속하므로 내용은 열지 않고, 저장 파일이 있는지와 마지막 저장 때만 본다.
    try {
      const H = { apikey: SK, Authorization: "Bearer " + SK, "Content-Type": "application/json" };
      const adm = new Set(users.filter((u) => u.app_metadata && u.app_metadata.story_admin === true).map((u) => u.id)), real = users.filter((u) => !adm.has(u.id)), ids = new Set(real.map((u) => u.id));
      const from = (n) => iso(add(y, 1 - n)), since = (t, n) => !!t && kst(t) >= from(n), cnt = (f) => real.filter(f).length, pv = (u) => (u.app_metadata && u.app_metadata.provider) || "kakao";
      const files = [];
      for (let o = 0; o < 20000; o += 1000) {
        const r = await fetch(`${SU}/storage/v1/object/list/klink`, { method: "POST", headers: H, body: JSON.stringify({ prefix: "", limit: 1000, offset: o }) });
        if (!r.ok) throw new Error(`저장 목록 ${r.status}`);
        const part = await r.json(); files.push(...part); if (part.length < 1000) break;
      }
      const saved = files.filter((f) => ids.has(String(f.name).replace(/\.json$/, "")));
      const stories = [];
      for (let o = 0; o < 20000; o += 1000) {
        const r = await fetch(`${SU}/rest/v1/stories?select=user_id,status,views&status=neq.deleted&order=id&limit=1000&offset=${o}`, { headers: H });
        if (!r.ok) throw new Error(`글 목록 ${r.status}`);
        const part = await r.json(); stories.push(...part); if (part.length < 1000) break;
      }
      const mine = stories.filter((x) => ids.has(x.user_id));
      signups.activity = {
        note: "대표(관리자) 계정을 뺀 회원 수. 마지막 로그인·마지막 저장 날짜 기준(한국 날짜)", admins: adm.size, members: real.length,
        provider: { kakao: cnt((u) => pv(u) === "kakao"), google: cnt((u) => pv(u) === "google"), other: cnt((u) => !["kakao", "google"].includes(pv(u))) },
        login: { d1: cnt((u) => since(u.last_sign_in_at, 1)), d7: cnt((u) => since(u.last_sign_in_at, 7)), d30: cnt((u) => since(u.last_sign_in_at, 30)) },
        again: cnt((u) => u.created_at && u.last_sign_in_at && kst(u.last_sign_in_at) > kst(u.created_at)),
        type: cnt((u) => !!(u.app_metadata && u.app_metadata.travel_type)),
        trip: { users: saved.length, d1: saved.filter((f) => since(f.updated_at, 1)).length, d7: saved.filter((f) => since(f.updated_at, 7)).length },
        story: { users: new Set(mine.map((x) => x.user_id)).size, posts: mine.length, open: mine.filter((x) => x.status === "public").length, wait: mine.filter((x) => x.status === "pending").length, views: mine.reduce((n, x) => n + (+x.views || 0), 0) },
      };
    } catch (e) { signups.activity = { error: String(e.message).slice(0, 120) }; }
  } catch (e) { signups = { error: String(e.message).slice(0, 120) }; }
  // 2026-12-24 대표 지시: 체류시간 분석 — 최근 7일 평균 참여시간(사용자 1명당 초). GA4 는 개인 단위를 주지 않아 글·기기·채널·신규/재방문으로 나눈다.
  let dwell = null;
  try {
    const d0 = add(y, -6), M = ["userEngagementDuration", "activeUsers", "sessions", "engagedSessions", "bounceRate"];
    const pack = (x) => ({ users: x.m[1], sessions: x.m[2], avgSec: x.m[1] ? Math.round(x.m[0] / x.m[1]) : 0, engRate: x.m[2] ? Math.round(x.m[3] / x.m[2] * 1000) / 10 : 0, bounce: Math.round(x.m[4] * 1000) / 10 });
    const all = await ga(d0, y, [], M, null, 1);
    const pages = (await ga(d0, y, ["pagePath"], M, null, 1000)).map((x) => ({ page: x.d[0], ...pack(x) }));
    const by = async (dim) => (await ga(d0, y, [dim], M, null, 50)).map((x) => ({ name: x.d[0], ...pack(x) })).sort((a, b) => b.sessions - a.sessions);
    dwell = { range: `${iso(d0)} ~ ${iso(y)}`, note: "평균 참여시간(초)=사용자 1명당 화면을 보고 있던 시간. 글 단위는 세션 5 이상만",
      site: all[0] ? pack(all[0]) : null,
      pages: pages.filter((x) => x.sessions >= 5).sort((a, b) => a.avgSec - b.avgSec || b.sessions - a.sessions).slice(0, 40),
      // 즉시 이탈: GA4 이탈 = 참여 10초 미만·화면 1개·전환 없음. 시작 글(landingPage) 기준
      landing: (await ga(d0, y, ["landingPage"], M, null, 1000)).map((x) => ({ page: x.d[0], ...pack(x) })).filter((x) => x.sessions >= 5).sort((a, b) => b.bounce - a.bounce || b.sessions - a.sessions).slice(0, 40),
      landingChannel: (await ga(d0, y, ["landingPage", "sessionDefaultChannelGroup"], M, null, 2000)).map((x) => ({ page: x.d[0], channel: x.d[1], ...pack(x) })).filter((x) => x.sessions >= 5).sort((a, b) => b.bounce - a.bounce || b.sessions - a.sessions).slice(0, 40),
      topPages: pages.sort((a, b) => b.sessions - a.sessions).slice(0, 15),
      device: await by("deviceCategory"), channel: await by("sessionDefaultChannelGroup"), visitor: await by("newVsReturning") };
  } catch (e) { dwell = { error: e.message }; }
  // 2026-12-24 대표 질문: 해외 유입 진단 — 최근 3일(오늘 포함) 국가별, 한국 밖 방문의 출처·기기·화면크기. 오늘 값은 집계 중이라 조금 바뀔 수 있다.
  let geo = null;
  try {
    const g0 = add(y, -1), g1 = kstToday();
    const byC = await ga(g0, g1, ["date", "country"], ["sessions", "activeUsers", "userEngagementDuration", "engagedSessions"], null, 400);
    const NK = { notExpression: { filter: { fieldName: "country", stringFilter: { value: "South Korea" } } } };
    const det = await ga(g0, g1, ["country", "city", "sessionSourceMedium", "deviceCategory", "browser", "screenResolution"], ["sessions", "engagedSessions", "userEngagementDuration"], NK, 300);
    const mapC = {}; byC.forEach((x) => { const k = x.d[0]; (mapC[k] = mapC[k] || []).push({ country: x.d[1], sessions: x.m[0], users: x.m[1], avgSec: x.m[1] ? Math.round(x.m[2] / x.m[1]) : 0, engRate: x.m[0] ? Math.round(x.m[3] / x.m[0] * 1000) / 10 : 0 }); });
    Object.keys(mapC).forEach((k) => { mapC[k].sort((a, b) => b.sessions - a.sessions); mapC[k] = mapC[k].slice(0, 8); });
    geo = { range: `${iso(g0)} ~ ${iso(g1)}`, byDate: mapC,
      foreign: det.sort((a, b) => b.m[0] - a.m[0]).slice(0, 40).map((x) => ({ country: x.d[0], city: x.d[1], source: x.d[2], device: x.d[3], browser: x.d[4], screen: x.d[5], sessions: x.m[0], engaged: x.m[1], sec: x.m[2] })) };
  } catch (e) { geo = { error: e.message }; }
  const g = {};
  try {
    const last = add(kstToday(), -3), t = await token();
    const sites = await (await fetch("https://www.googleapis.com/webmasters/v3/sites", { headers: { Authorization: `Bearer ${t}` } })).json();
    const site = (sites.siteEntry || []).map((x) => x.siteUrl).find((u) => /aroundtool\.com/.test(u));
    const q = async (a, b) => { const r = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
      method: "POST", headers: { Authorization: `Bearer ${t}`, "Content-Type": "application/json" }, body: JSON.stringify({ startDate: iso(a), endDate: iso(b) }) });
      const row = ((await r.json()).rows || [])[0] || {}; return { clicks: row.clicks || 0, impressions: row.impressions || 0, position: row.position || null }; };
    if (site) { g.range = `${iso(add(last, -6))} ~ ${iso(last)}`; g.cur = await q(add(last, -6), last); g.prev = await q(add(last, -13), add(last, -7)); }
  } catch (e) { g.error = e.message; }
  // 데이터 보고판: 어제 하루(그제 대비) + 주별(월~일, 최근 8주) + 지난주 랜딩·경로 + 구글 주별
  const y0 = add(y, -1), ws = add(add(y, -((y.getUTCDay() + 6) % 7)), -49), wDays = days(ws, y), wKeys = [...new Set(wDays.map(isoWeekKey))];
  const wMon = (k) => wDays.find((d) => isoWeekKey(d) === k);
  const lwEnd = y.getUTCDay() === 0 ? y : add(y, -y.getUTCDay()), lwStart = add(lwEnd, -6), pwStart = add(lwStart, -7), pwEnd = add(lwStart, -1);
  const [yd, yd0, ydCh, yd0Ch, wTot, wCh, lwLand, lwCh, pwCh] = await seq([() => tot(y, y), () => tot(y0, y0), () => org(y, y), () => org(y0, y0),
    () => ga(ws, y, ["isoYearIsoWeek"], ["totalUsers", "sessions", "screenPageViews"]), () => ga(ws, y, ["isoYearIsoWeek", "sessionDefaultChannelGroup"], ["sessions"]),
    () => ga(lwStart, lwEnd, ["landingPage"], ["sessions"], null, 10), () => org(lwStart, lwEnd), () => org(pwStart, pwEnd)]);
  const wk = wKeys.map((k) => { const r = wTot.find((x) => x.d[0] === k); const m = wMon(k);
    return { key: k, start: iso(m), end: iso(add(m, 6)), done: add(m, 6) <= y, users: r ? r.m[0] : 0, sessions: r ? r.m[1] : 0, views: r ? r.m[2] : 0,
      organic: wCh.filter((x) => x.d[0] === k && x.d[1] === "Organic Search").reduce((a, x) => a + x.m[0], 0) }; });
  const gw = [];
  try {
    const last = add(kstToday(), -3), t = await token();
    const sites = await (await fetch("https://www.googleapis.com/webmasters/v3/sites", { headers: { Authorization: `Bearer ${t}` } })).json();
    const site = (sites.siteEntry || []).map((x) => x.siteUrl).find((u) => /aroundtool\.com/.test(u));
    if (site) {
      const r = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/searchAnalytics/query`, {
        method: "POST", headers: { Authorization: `Bearer ${t}`, "Content-Type": "application/json" }, body: JSON.stringify({ startDate: iso(ws), endDate: iso(last), dimensions: ["date"], rowLimit: 100 }) });
      const rows = (await r.json()).rows || [];
      for (const k of wKeys) { const m = wMon(k), e = add(m, 6); const rr = rows.filter((x) => { const d = new Date(x.keys[0] + "T00:00:00Z"); return d >= m && d <= e; });
        const imp = rr.reduce((a, x) => a + x.impressions, 0);
        gw.push({ key: k, start: iso(m), end: iso(e), complete: e <= last, clicks: rr.reduce((a, x) => a + x.clicks, 0), impressions: imp,
          position: imp ? Math.round(rr.reduce((a, x) => a + x.position * x.impressions, 0) / imp * 10) / 10 : null }); }
    }
  } catch (e) { g.weekError = e.message; }
  const ext = { yday: { date: iso(y), ...yd, organic: ydCh["Organic Search"] || 0 }, yday0: { date: iso(y0), ...yd0, organic: yd0Ch["Organic Search"] || 0 },
    weeks: wk, lastWeek: { range: `${iso(lwStart)} ~ ${iso(lwEnd)}`, prevRange: `${iso(pwStart)} ~ ${iso(pwEnd)}`,
      landing: lwLand.map((x) => ({ page: x.d[0], sessions: x.m[0] })), channels: { cur: lwCh, prev: pwCh } }, googleWeeks: gw };
  return { ...ext, made: new Date().toISOString(), range: `${iso(s7)} ~ ${iso(y)}`, prevRange: `${iso(p7s)} ~ ${iso(p7e)}`, cur, prev,
    organic: { cur: chCur["Organic Search"] || 0, prev: chPrev["Organic Search"] || 0 }, channels: { cur: chCur, prev: chPrev },
    daily: series.map((x) => ({ date: x.d[0], users: x.m[0], sessions: x.m[1] })).sort((a, b) => a.date.localeCompare(b.date)),
    landing: land.map((x) => ({ page: x.d[0], sessions: x.m[0] })), google: g,
    ai: { cur: aiCur, prev: aiPrev }, klink, media, gscDaily, naverTop, keyClicks, logins, directDetail, people, signups, dwell, geo };
}

// ───────── 실행 ─────────
const want = opt("--type");
const dow = TODAY.getUTCDay(), dom = TODAY.getUTCDate(), mon = TODAY.getUTCMonth();
const plan = want ? [want] : ["daily", ...(dow === 3 ? ["weekly"] : []), ...(dom === 3 ? ["monthly"] : []),
  ...(dom === 3 && [0, 3, 6, 9].includes(mon) ? ["quarterly"] : []), ...(dom === 3 && mon === 0 ? ["yearly"] : [])];
const FN = { daily, weekly, monthly, quarterly, yearly };
mkdirSync("_cta/reports", { recursive: true });
const made = [];
for (const t of plan) {
  try {
    const rep = await FN[t]();
    writeFileSync(`_cta/reports/${rep.name}.html`, page(rep));
    made.push({ type: t, file: `reports/${rep.name}.html`, title: rep.title, kpi: rep.kpi, prev: rep.prevKpi,
      ai: rep.ai, site: rep.site || null, days7: rep.days7, weeks8: rep.weeks8, clickSrc7: rep.clickSrc7, topPosts: Object.entries(rep.data.posts).sort((a, b) => b[1].clicks - a[1].clicks || b[1].views - a[1].views).slice(0, 3).map(([k, p]) => ({ post: title(k), views: p.views, clicks: p.clicks })),
      sources: rep.data.sources.slice(0, 5), keywords: rep.data.keywords.slice(0, 8), google: rep.data.google.rows.slice(0, 8) });
    console.log(`✓ ${rep.title}`);
  } catch (e) { console.log(`✗ ${t}: ${e.message}`); ERRORS.push(`${t}: ${e.stack || e.message}`); }
}
if (!MOCK) { try { writeFileSync("_cta/kpi.json", JSON.stringify(await siteKpi(), null, 1)); console.log("✓ 사이트 KPI"); } catch (e) { console.log(`✗ 사이트 KPI: ${e.message}`); ERRORS.push(`kpi: ${e.message}`); } }
writeFileSync("_cta/today.json", JSON.stringify({ date: iso(TODAY), reports: made, errors: [...new Set(ERRORS)] }, null, 1));
let md = `# 추천 모음 보고서 ${iso(TODAY)}\n\n> 전달 방법: 이 브랜치의 today.json 에 적힌 reports/*.html 파일을 그대로 사용자에게 보내고(그래프·표가 든 시각 보고서, 일별·주별 탭), 사이트 전체 조회수(일별)와 추천 모음 핵심 숫자·상위 글·유입 매체·검색어를 짧게 요약한다.\n\n`;
for (const r of made) md += `- ${r.title}${r.type === "daily" ? " (어제 숫자 잠정)" : ""}: 조회 ${r.kpi.views}(사람 ${r.kpi.viewers}) · 브랜드커넥트 버튼 클릭 ${r.kpi.clicks}(사람 ${r.kpi.clickers})${r.ai ? ` · AI 유입 ${r.ai.sessions}회(사람 ${r.ai.users})` : ""}${r.site ? ` · 사이트 전체 조회(최근 7일 일별) ${Object.keys(r.site).sort().map((k) => `${+k.slice(4, 6)}.${+k.slice(6)} ${r.site[k].views}`).join(", ")}` : ""} → ${r.file}\n`;
writeFileSync("_cta/cta-latest.md", md);
