#!/usr/bin/env node
// GA4 에 바로 묻기: node 도구/ga_ask.mjs <질문.json> <결과.json>
// 질문.json = {"이름": GA4 runReport 본문(dateRanges·dimensions·metrics·dimensionFilter…), ...}
// 사이트 저장소의 '.github/workflows/ga4-ask.yml' 이 묻고, 답은 여기서 만든 열쇠로만 풀린다(저장소가 공개라 숫자를 그대로 남기지 않는다).
import crypto from "node:crypto";
import fs from "node:fs";
import { execFileSync } from "node:child_process";
const [, , qf, of] = process.argv, REPO = "Jaeyeol8712/Transtool", gh = (...a) => execFileSync("gh", a, { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }), nap = (ms) => new Promise((r) => setTimeout(r, ms));
const { publicKey, privateKey } = crypto.generateKeyPairSync("rsa", { modulusLength: 3072 });
const last = () => (JSON.parse(gh("run", "list", "-R", REPO, "--workflow", "ga4-ask.yml", "-L", "1", "--json", "databaseId,status,conclusion"))[0] || {});
const before = last().databaseId;
gh("workflow", "run", "ga4-ask.yml", "-R", REPO, "--ref", "main", "-f", "q=" + JSON.stringify(JSON.parse(fs.readFileSync(qf, "utf8"))), "-f", "pub=" + publicKey.export({ type: "spki", format: "der" }).toString("base64"));
let run = {};
for (let i = 0; i < 40; i++) { await nap(5000); run = last(); if (run.databaseId !== before && run.status === "completed") break; }
if (run.databaseId === before || run.conclusion !== "success") { console.error("실패:", JSON.stringify(run)); process.exit(1); }
const a = JSON.parse(Buffer.from(JSON.parse(gh("api", `repos/${REPO}/contents/answer.json?ref=ga4-ask`)).content, "base64").toString("utf8")), b = (k) => Buffer.from(a[k], "base64");
const key = crypto.privateDecrypt({ key: privateKey, padding: crypto.constants.RSA_PKCS1_OAEP_PADDING, oaepHash: "sha256" }, b("k")), d = crypto.createDecipheriv("aes-256-gcm", key, b("iv"));
d.setAuthTag(b("t")); fs.writeFileSync(of, Buffer.concat([d.update(b("d")), d.final()])); console.log("받음", of);
