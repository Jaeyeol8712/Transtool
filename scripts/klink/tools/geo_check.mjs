// K링크 새 장소 좌표 점검 (2026-12-12): scripts/klink/geo/queue.json [{id,q,lat,lng}] 를 OSM Nominatim 으로 찾아
// 우리가 적은 좌표와의 거리(km)를 남긴다. 1초에 1건(Nominatim 이용 정책), 읽기만 한다.
import fs from "fs";
const Q = JSON.parse(fs.readFileSync("scripts/klink/geo/queue.json", "utf8"));
const R = (a) => (a * Math.PI) / 180;
const km = (a, b, c, d) => { const x = Math.sin(R(c - a) / 2) ** 2 + Math.cos(R(a)) * Math.cos(R(c)) * Math.sin(R(d - b) / 2) ** 2; return 12742 * Math.asin(Math.sqrt(x)); };
const out = [];
const UA = { "User-Agent": "aroundtool-klink/1.0 (https://www.aroundtool.com/)" };
for (const it of Q) {
  let hit = null;
  for (const q of (it.q ? [it.q, ...(it.alt || [])] : [])) {
    const u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=3&accept-language=ko,en&q=" + encodeURIComponent(q);
    const r = await fetch(u, { headers: { "User-Agent": "aroundtool-klink/1.0 (https://www.aroundtool.com/)" } });
    const j = r.ok ? await r.json() : [];
    await new Promise((ok) => setTimeout(ok, 1100));
    if (j.length) { const best = j.map((x) => ({ x, d: km(it.lat, it.lng, +x.lat, +x.lon) })).sort((a, b) => a.d - b.d)[0]; hit = { q, lat: +best.x.lat, lng: +best.x.lon, name: best.x.display_name.slice(0, 120), d: +best.d.toFixed(2) }; break; }
  }
  // 2026-12-13: Overpass(OSM) — 지역 범위 안에서 이름 일부(정규식)로 찾기
  let ov = null;
  if (it.ov) {
    try {
      const [s0, w0, n0, e0] = it.ov.bbox, re = it.ov.re.replace(/"/g, '');
      const ql = `[out:json][timeout:25];(nwr["name"~"${re}"](${s0},${w0},${n0},${e0}););out center 20;`;
      let j = { elements: [] };
      for (const host of ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass-api.de/api/interpreter"]) {   // 느릴 때 다른 서버로 한 번 더
        try { const r = await fetch(host, { method: "POST", signal: AbortSignal.timeout(60000), headers: { ...UA, "Content-Type": "application/x-www-form-urlencoded" }, body: "data=" + encodeURIComponent(ql) }); if (r.ok) { j = await r.json(); break; } } catch (x) {}
        await new Promise((ok) => setTimeout(ok, 5000));
      }
      const c = (j.elements || []).map((x) => { const la = x.lat ?? (x.center || {}).lat, lo = x.lon ?? (x.center || {}).lon; return la ? { name: (x.tags || {}).name, kind: Object.entries(x.tags || {}).filter(([k]) => ["tourism", "amenity", "shop", "natural", "historic", "leisure", "place", "waterway", "railway", "man_made"].includes(k)).map(([k, v]) => k + "=" + v).join(","), lat: la, lng: lo, d: +km(it.lat, it.lng, la, lo).toFixed(2), n: 0 } : null; }).filter(Boolean).sort((a, b) => a.d - b.d);
      if (c.length) ov = { re, count: c.length, top: c.slice(0, 4) };
      await new Promise((ok) => setTimeout(ok, 1500));
    } catch (x) {}
  }
  // 2026-12-13: 위키데이터(공개 데이터)에서도 같은 이름 항목의 좌표(P625)를 찾아 함께 남긴다
  let wd = null;
  if (it.wd) for (const name of it.wd) {
    try {
      const s = await (await fetch("https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&language=ko&uselang=ko&type=item&limit=7&search=" + encodeURIComponent(name), { headers: UA })).json();
      const ids = (s.search || []).map((x) => x.id); await new Promise((ok) => setTimeout(ok, 300));
      if (!ids.length) continue;
      const e = await (await fetch("https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims|labels|descriptions&languages=ko|en&ids=" + ids.join("|"), { headers: UA })).json();
      await new Promise((ok) => setTimeout(ok, 300));
      const c = Object.values(e.entities || {}).map((x) => { const v = (((x.claims || {}).P625 || [])[0] || {}).mainsnak; const g = v && v.datavalue && v.datavalue.value; return g ? { qid: x.id, label: ((x.labels || {}).ko || (x.labels || {}).en || {}).value, desc: ((x.descriptions || {}).ko || (x.descriptions || {}).en || {}).value, lat: g.latitude, lng: g.longitude, d: +km(it.lat, it.lng, g.latitude, g.longitude).toFixed(2) } : null; }).filter(Boolean).sort((a, b) => a.d - b.d);
      if (c.length) { wd = { q: name, ...c[0] }; break; }
    } catch (x) {}
  }
  out.push({ id: it.id, ours: [it.lat, it.lng], osm: hit, wd, ov });
  console.log(it.id, hit ? `${hit.d}km ${hit.name}` : "없음");
}
fs.mkdirSync("_geo", { recursive: true });
fs.writeFileSync("_geo/result.json", JSON.stringify(out, null, 1));
