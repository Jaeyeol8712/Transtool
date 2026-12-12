// K링크 새 장소 좌표 점검 (2026-12-12): scripts/klink/geo/queue.json [{id,q,lat,lng}] 를 OSM Nominatim 으로 찾아
// 우리가 적은 좌표와의 거리(km)를 남긴다. 1초에 1건(Nominatim 이용 정책), 읽기만 한다.
import fs from "fs";
const Q = JSON.parse(fs.readFileSync("scripts/klink/geo/queue.json", "utf8"));
const R = (a) => (a * Math.PI) / 180;
const km = (a, b, c, d) => { const x = Math.sin(R(c - a) / 2) ** 2 + Math.cos(R(a)) * Math.cos(R(c)) * Math.sin(R(d - b) / 2) ** 2; return 12742 * Math.asin(Math.sqrt(x)); };
const out = [];
for (const it of Q) {
  let hit = null;
  for (const q of [it.q, ...(it.alt || [])]) {
    const u = "https://nominatim.openstreetmap.org/search?format=jsonv2&limit=3&accept-language=ko,en&q=" + encodeURIComponent(q);
    const r = await fetch(u, { headers: { "User-Agent": "aroundtool-klink/1.0 (https://www.aroundtool.com/)" } });
    const j = r.ok ? await r.json() : [];
    await new Promise((ok) => setTimeout(ok, 1100));
    if (j.length) { const best = j.map((x) => ({ x, d: km(it.lat, it.lng, +x.lat, +x.lon) })).sort((a, b) => a.d - b.d)[0]; hit = { q, lat: +best.x.lat, lng: +best.x.lon, name: best.x.display_name.slice(0, 120), d: +best.d.toFixed(2) }; break; }
  }
  out.push({ id: it.id, ours: [it.lat, it.lng], osm: hit });
  console.log(it.id, hit ? `${hit.d}km ${hit.name}` : "없음");
}
fs.mkdirSync("_geo", { recursive: true });
fs.writeFileSync("_geo/result.json", JSON.stringify(out, null, 1));
