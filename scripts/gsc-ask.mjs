// 서치콘솔 URL 검사에 묻기 (읽기 전용, 수동) — 2026-12-26 대표 "매일 골라서 줘"
// 저장소가 공개라 답은 묻는 쪽의 공개키로 잠가서 저장한다. 로그에는 개수만 찍는다.
//   U   = 우리 사이트 주소의 경로 목록(쉼표로 구분, 최대 160개)
//   PUB = 공개키(SPKI DER, base64)
import crypto from "node:crypto";
import fs from "node:fs";
const TOKEN = process.env.GOOGLE_ACCESS_TOKEN, H = { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" };
const pub = crypto.createPublicKey({ key: Buffer.from(process.env.PUB || "", "base64"), format: "der", type: "spki" });
const paths = (process.env.U || "").split(",").map((x) => x.trim()).filter((x) => /^[\w./-]+$/.test(x)).slice(0, 160);
const out = { made: new Date().toISOString(), rows: {} };
const sites = ((await (await fetch("https://www.googleapis.com/webmasters/v3/sites", { headers: H })).json()).siteEntry || []).filter((s) => /aroundtool\.com/.test(s.siteUrl));
const site = (sites.find((s) => s.siteUrl.startsWith("sc-domain:")) || sites[0] || {}).siteUrl;
// 구글이 사이트맵을 마지막으로 읽은 때와 오류
try {
  const r = await fetch(`https://www.googleapis.com/webmasters/v3/sites/${encodeURIComponent(site)}/sitemaps`, { headers: H });
  const j = await r.json();
  out.rows._sitemaps = { v: "", list: r.ok ? j.sitemap || [] : [], error: r.ok ? undefined : String(r.status) };
} catch (e) { out.rows._sitemaps = { error: String(e.message || e).slice(0, 200) }; }
// 빙(마이크로소프트) 웹마스터: 색인 수·노출·클릭 (읽기만). 키는 로그·답에 남기지 않는다.
const BK = (process.env.BING_WEBMASTER_KEY || "").trim();
if (BK) for (const m of ["GetCrawlStats", "GetRankAndTrafficStats"]) {
  try {
    const r = await fetch(`https://ssl.bing.com/webmaster/api.svc/json/${m}?siteUrl=${encodeURIComponent("https://www.aroundtool.com/")}&apikey=${encodeURIComponent(BK)}`, { signal: AbortSignal.timeout(60000) });
    const d = r.ok ? (await r.json()).d || [] : [];
    out.rows["_bing_" + m] = { list: d.map((x) => { const { __type, Date: t, ...o } = x; return { day: new Date(+((/\d{10,}/.exec(t) || [0])[0])).toISOString().slice(0, 10), ...o }; }), error: r.ok ? undefined : String(r.status) };
  } catch (e) { out.rows["_bing_" + m] = { error: String(e.name || "error") }; }
}
// 네이버 검색광고: 월간 검색수(읽기만). 키는 로그·답에 남기지 않는다.
const kws = (process.env.KW || "").split(",").map((x) => x.replace(/\s/g, "")).filter(Boolean).slice(0, 60);
if (kws.length) {
  const [id, key, sec] = ["NAVER_AD_CUSTOMER_ID", "NAVER_AD_API_KEY", "NAVER_AD_SECRET"].map((k) => (process.env[k] || "").replace(/\s/g, ""));
  const n = (v) => (typeof v === "string" ? 5 : +v || 0), got = {}; // "< 10" 은 5로
  for (let i = 0; i < kws.length; i += 5) {
    const h = kws.slice(i, i + 5), ts = String(Date.now());
    try {
      const sig = crypto.createHmac("sha256", sec).update(`${ts}.GET./keywordstool`).digest("base64");
      const r = await fetch("https://api.searchad.naver.com/keywordstool?" + new URLSearchParams({ hintKeywords: h.join(","), showDetail: "1" }), { headers: { "X-Timestamp": ts, "X-API-KEY": key, "X-Customer": id, "X-Signature": sig } });
      if (!r.ok) { got["_error" + i] = String(r.status); continue; }
      const l = ((await r.json()).keywordList || []).map((x) => [x.relKeyword, n(x.monthlyPcQcCnt), n(x.monthlyMobileQcCnt), x.compIdx]).sort((a, b) => b[1] + b[2] - a[1] - a[2]);
      for (const x of l.filter((x) => h.includes(x[0])).concat(l.slice(0, 40))) got[x[0]] = x.slice(1);
    } catch (e) { got["_error" + i] = String(e.name || "error"); }
    await new Promise((r) => setTimeout(r, 400));
  }
  out.rows._kw = { list: got };
}
let bad = 0;
const one = async (p) => {
  try {
    const r = await fetch("https://searchconsole.googleapis.com/v1/urlInspection/index:inspect", { method: "POST", headers: H, signal: AbortSignal.timeout(60000),
      body: JSON.stringify({ inspectionUrl: `https://www.aroundtool.com/${p.replace(/^\//, "")}`, siteUrl: site, languageCode: "ko" }) });
    const j = await r.json(), s = ((j.inspectionResult || {}).indexStatusResult) || {};
    if (!r.ok) throw new Error(r.status + " " + ((j.error || {}).message || "").slice(0, 200));
    out.rows[p] = { v: s.verdict || "", s: s.coverageState || "", c: (s.lastCrawlTime || "").slice(0, 10), f: s.pageFetchState || "", r: s.robotsTxtState || "", i: s.indexingState || "", g: s.googleCanonical || "", u: s.userCanonical || "", b: s.crawledAs || "", m: s.sitemap || [], p: s.referringUrls || [] };
  } catch (e) { bad++; out.rows[p] = { error: String(e.message || e).slice(0, 200) }; }
};
const todo = [...paths];
await Promise.all(Array.from({ length: 8 }, async () => { while (todo.length) await one(todo.shift()); }));
const key = crypto.randomBytes(32), iv = crypto.randomBytes(12), c = crypto.createCipheriv("aes-256-gcm", key, iv);
const d = Buffer.concat([c.update(JSON.stringify(out), "utf8"), c.final()]);
fs.mkdirSync("_ask", { recursive: true });
fs.writeFileSync("_ask/answer.json", JSON.stringify({ k: crypto.publicEncrypt({ key: pub, padding: crypto.constants.RSA_PKCS1_OAEP_PADDING, oaepHash: "sha256" }, key).toString("base64"),
  iv: iv.toString("base64"), t: c.getAuthTag().toString("base64"), d: d.toString("base64") }));
console.log("물은 것", paths.length, "· 못 받은 것", bad);
