// GA4 에 한 번만 묻기 (읽기 전용, 수동) — 2026-12-24
// 저장소가 공개라 답은 묻는 쪽의 공개키로 잠가서 저장한다. 로그에는 숫자를 찍지 않는다.
//   Q   = {"이름": GA4 runReport 본문, ...} (JSON)
//   PUB = 공개키(SPKI DER, base64)
import crypto from "node:crypto";
import fs from "node:fs";
const PROPERTY = process.env.GA4_PROPERTY_ID || "546783366", TOKEN = process.env.GOOGLE_ACCESS_TOKEN;
const Q = JSON.parse(process.env.Q || "{}"), pub = crypto.createPublicKey({ key: Buffer.from(process.env.PUB || "", "base64"), format: "der", type: "spki" });
const out = { made: new Date().toISOString() };
for (const [name, body] of Object.entries(Q).slice(0, 12)) {
  const r = await fetch(`https://analyticsdata.googleapis.com/v1beta/properties/${PROPERTY}:runReport`, { method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const j = await r.json();
  out[name] = r.ok ? { zone: (j.metadata || {}).timeZone, head: [...(j.dimensionHeaders || []), ...(j.metricHeaders || [])].map((h) => h.name),
    rows: (j.rows || []).map((x) => [...(x.dimensionValues || []).map((v) => v.value), ...(x.metricValues || []).map((v) => +v.value)]) } : { error: r.status + " " + ((j.error || {}).message || "").slice(0, 300) };
}
const key = crypto.randomBytes(32), iv = crypto.randomBytes(12), c = crypto.createCipheriv("aes-256-gcm", key, iv);
const d = Buffer.concat([c.update(JSON.stringify(out), "utf8"), c.final()]);
fs.mkdirSync("_ask", { recursive: true });
fs.writeFileSync("_ask/answer.json", JSON.stringify({ k: crypto.publicEncrypt({ key: pub, padding: crypto.constants.RSA_PKCS1_OAEP_PADDING, oaepHash: "sha256" }, key).toString("base64"),
  iv: iv.toString("base64"), t: c.getAuthTag().toString("base64"), d: d.toString("base64") }));
console.log("물은 것", Object.keys(Q).length, "· 못 받은 것", Object.values(out).filter((x) => x && x.error).length);
