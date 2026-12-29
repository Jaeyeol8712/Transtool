/* 2026-12-29 대표 컨펌 K130 실제 길로 잰 이동 시간 · K131 길 모양 · K132 오르막 · K133 가까운 역·화장실·주차장
   자료는 klink/way/<지역>.json (scripts/klink/tools/ways.py). 못 받았거나 모르는 짝은 예전처럼 직선거리로 어림한다. */
const WY_T = {
  ko: { up: m => `오르막 ${m}m`, st: n => /역$|터미널$/.test(n) ? n : n + '역', wc: '화장실', pk: '주차장', fee: '유료', free: '무료', min: n => `${n}분`, src: '걷는 시간은 약 · 오픈스트리트맵 기준', near: '가까운 곳' },
  en: { up: m => `${m}m uphill`, st: n => /station/i.test(n) ? n : n + ' Stn', wc: 'Toilet', pk: 'Parking', fee: 'paid', free: 'free', min: n => `${n} min`, src: 'Approx. walking time · OpenStreetMap', near: 'Nearby' },
  zh: { up: m => `上坡${m}米`, st: n => /站$/.test(n) ? n : n + '站', wc: '洗手间', pk: '停车场', fee: '收费', free: '免费', min: n => `${n}分钟`, src: '步行时间为大约值 · OpenStreetMap', near: '附近' },
  ja: { up: m => `上り${m}m`, st: n => /駅$/.test(n) ? n : n + '駅', wc: 'トイレ', pk: '駐車場', fee: '有料', free: '無料', min: n => `${n}分`, src: '徒歩時間は目安 · OpenStreetMap', near: '近くの施設' } };
const wyT = () => WY_T[S.lang] || WY_T.en;
const WYD = {}, WYD_P = {}, WYG = {}, WYG_P = {}, WALK_MAX = 1250; let INTER = null, INTER_P = null;
const wayHas = r => (window.__WAYR__ || []).includes(r), wayV = () => window.__WAYV__ || 1;
const wayLoad = rs => Promise.all([...new Set(rs)].filter(r => wayHas(r) && !WYD[r]).map(r => WYD_P[r] || (WYD_P[r] = fetch(`/klink/way/${r}.json?v=${wayV()}`).then(x => x.ok ? x.json() : Promise.reject()).then(j => { j.k = {}; j.i.forEach((x, k) => { j.k[x] = k; }); WYD[r] = j; }).catch(() => { delete WYD_P[r]; })))).then(L => L.length > 0);
const wayGeo = rs => Promise.all([...new Set(rs)].filter(r => wayHas(r) && !WYG[r]).map(r => WYG_P[r] || (WYG_P[r] = fetch(`/klink/way/${r}-g.json?v=${wayV()}`).then(x => x.ok ? x.json() : Promise.reject()).then(j => { WYG[r] = j; }).catch(() => { delete WYG_P[r]; }))));
const interLoad = () => INTER_P || (INTER_P = window.__WAYI__ ? fetch(`/klink/way/inter.json?v=${wayV()}`).then(x => x.ok ? x.json() : Promise.reject()).then(j => { INTER = j; }).catch(() => { INTER_P = null; }) : Promise.resolve());
/* 짧게 기다렸다가 시작한다. 늦으면 어림값으로 먼저 짜고 받은 뒤 다시 그린다 */
const wayReady = (rs, fn) => { if (rs.every(r => WYD[r] || !wayHas(r))) { fn(); return; } let on = 1; const go_ = () => { if (on) { on = 0; fn(); } }; wayLoad(rs).then(go_); setTimeout(go_, 1500); };
const wayKey = (o, r) => o && (o === REGIONS[r] ? '@' + r : o.id);
function wayOf(a, b, r) { const W = WYD[r]; if (!W) return null; const x = W.k[wayKey(a, r)], y = W.k[wayKey(b, r)]; if (x == null || y == null || x === y) return null; const n = W.i.length, p = Math.min(x, y), q = Math.max(x, y), k = p * (2 * n - p - 1) / 2 + (q - p - 1); return { f: W.f[k] * 10, c: W.c[k], d: W.d[k] * 10, up: W.u && W.u[k] ? (x < y ? 1 : -1) * W.u[k] : 0 }; }
/* 막히지 않을 때의 값에 도시 신호와 차 세우는 시간을 더한다. 큰 도시 1.8배, 작은 도시 1.35배, 빠른 길일수록 1.15배까지 줄인다 */
function wayCar(c, d, r) { const k = REGIONS[r] && REGIONS[r].sub ? 1.8 : 1.35, v = d / Math.max(1, c) * 3.6, z = k - clamp((v - 45) / 35, 0, 1) * (k - 1.15); return Math.max(3, Math.round(c * z / 60 + 3)); }
const wayWalk = (f, up) => Math.max(2, Math.round(f / 70 + Math.max(0, up) / 10));
{ const _lr = legRaw; legRaw = function (a, b, r) { const w = a && b && wayOf(a, b, r); if (!w || (!w.f && !w.c)) return _lr(a, b, r); if (hav(a, b) < .05) return _lr(a, b, r);
  const f = w.f, d = (w.d || f * 1.1) / 1000, steep = w.up >= 30, max = S.trip.easy ? (steep ? 0 : 450) : WALK_MAX, L = o => Object.assign({ way: 1 }, o);
  if (f && (f <= max || (!w.c && f <= 4000))) return L({ mode: 'walk', min: wayWalk(f, w.up), km: f / 1000, cost: 0, up: w.up });
  if (!w.c) return _lr(a, b, r); const cm = wayCar(w.c, w.d, r);
  if (inCar(r)) return L({ mode: 'own', min: cm, km: d, cost: 0 });
  if (REGIONS[r] && REGIONS[r].sub && f !== 0 && f <= 1250) return L({ mode: 'taxi', min: cm + 2, km: d, cost: 4800, group: true });
  if (REGIONS[r] && REGIONS[r].sub && d < 38 && !(S.trip.mv === 'taxi' && d < 28)) return L({ mode: 'subway', min: Math.round(10 + d * 1.7), km: d, cost: 1500 });
  if (d < 28) return L({ mode: 'taxi', min: cm + 2, km: d, cost: Math.round((4800 + Math.max(0, d - 1.6) * 760) / 100) * 100, group: true });
  return L({ mode: 'car', min: cm, km: d, cost: Math.round((4800 + d * 760) / 1000) * 1000, group: true }); }; }
/* 도시 사이 자동차 시간(분). 떠나는 도시 28곳과 국내 지역 113곳. carMin 이 먼저 부른다 */
let IK = null; function interKey(o) { if (!IK) { IK = new Map(); Object.keys(AIRPORTS).forEach(k => { if (AIRPORTS[k].home) IK.set(AIRPORTS[k], ['h', INTER.h.indexOf(k)]); }); INTER.r.forEach((r, k) => { if (REGIONS[r]) IK.set(REGIONS[r], ['r', k]); }); } return IK.get(o) || (o && o.r && REGIONS[o.r] && INTER.r.includes(o.r) ? ['r', INTER.r.indexOf(o.r), o] : null); }
function wayInter(a, b) { if (!INTER) return 0; const x = interKey(a), y = interKey(b); if (!x || !y || x[1] < 0 || y[1] < 0) return 0; let m = 0; if (x[0] === 'h' && y[0] === 'h') return 0; if (x[0] === 'h') m = INTER.m[x[1]][y[1]]; else if (y[0] === 'h') m = INTER.m[y[1]][x[1]]; else m = INTER.q[Math.min(x[1], y[1])][Math.max(x[1], y[1])]; if (!m) return 0;
  const ex = z => { if (!z[2]) return 0; const r = INTER.r[z[1]], w = wayOf(REGIONS[r], z[2], r); return w && w.c ? wayCar(w.c, w.d, r) * .5 : 0; }; return Math.round((m * 1.12 + 8 + ex(x) + ex(y)) / 5) * 5; }
{ const _ls = loadSpots; loadSpots = function (rs) { const L = [...new Set((rs || []).filter(Boolean))]; if (L.some(r => REGIONS[r] && !isOv(r))) interLoad(); return Promise.all([_ls(rs), wayLoad(L)]).then(([a, b]) => a || b); }; }
/* 이어 하던 일정을 열었을 때도 받아서 다시 그린다 */
{ const _pp = panelPlan; panelPlan = function () { const P = S.plan; if (P && P.days) { const R = [...new Set(P.days.map(d => d.r))]; if (R.some(r => wayHas(r) && !WYD[r] && !WYD_P[r])) wayLoad(R).then(x => { if (x && S.ui.tab === 'plan') { renderPanel(); try { renderStage(true); } catch (e) {} } }); if (!INTER && !INTER_P && P.days.some(d => !isOv(d.r))) interLoad().then(() => { if (INTER && S.ui.tab === 'plan') renderPanel(); }); } return _pp.apply(this, arguments); }; }
/* ---------- K131 길 모양 ---------- */
function wayDec(s) { const L = []; let i = 0, a = 0, n = 0; while (i < s.length) { for (let w = 0; w < 2; w++) { let r = 0, h = 0, b; do { b = s.charCodeAt(i++) - 63; r |= (b & 31) << h; h += 5; } while (b >= 32); const d = r & 1 ? ~(r >> 1) : r >> 1; if (w) n += d; else a += d; } L.push([n / 1e5, a / 1e5]); } return L; }
/* 두 곳 사이의 [경도, 위도] 줄. real 이 0이면 자료가 없어 곧은 선 */
function wayLine(a, b, r) { const S0 = [[a.lng, a.lat], [b.lng, b.lat]], G = WYG[r]; if (!G || !a.id || !b.id) return { xy: S0, real: 0 }; const x = G[a.id + '~' + b.id], y = x || G[b.id + '~' + a.id]; if (!y) return { xy: S0, real: 0 }; const l = legBetween(STAY_BY[a.id] || PBY[a.id] || a, STAY_BY[b.id] || PBY[b.id] || b, r), s = (l.mode === 'walk' ? y[0] || y[1] : y[1] || y[0]); if (!s) return { xy: S0, real: 0 }; const L = wayDec(s); if (!x) L.reverse(); return { xy: [S0[0], ...L, S0[1]], real: 1 }; }
const wayFC = (pts, r, c) => ({ type: 'FeatureCollection', features: pts.map((p, k) => { const q = pts[(k + 1) % pts.length]; if (p === q) return null; const w = wayLine(p, q, r); return { type: 'Feature', properties: { c, s: w.real ? 0 : 1 }, geometry: { type: 'LineString', coordinates: w.xy } }; }).filter(Boolean) });
/* ---------- K133 둘레 ---------- */
const WY_I = { s: ICONS.subway || ICONS.rail, w: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="7.5" cy="4.5" r="1.6"/><path d="M5 9h5l-.6 6H9v5H6v-5h-.4z"/><circle cx="17" cy="4.5" r="1.6"/><path d="M15.5 9h3l2 6h-2v5h-3v-5h-2z"/></svg>', p: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M10 16V8h3a2.4 2.4 0 0 1 0 5h-3"/></svg>' };
const wayM = m => Math.max(1, Math.round(m * 1.3 / 70));
function wayStn(x) { const [ko, en, zh, ja, n] = x; return S.lang === 'ko' ? ko || en || n : S.lang === 'zh' ? zh || (/^[一-鿿·・()（）]+$/.test(n) ? n : en || n) : S.lang === 'ja' ? ja || (/[一-鿿ぁ-んァ-ヶ]/.test(n) ? n : en || n) : en || n; }
function wayNear(p) { const W = WYD[p.r], x = W && W.n && W.n[p.id]; if (!x) return ''; const t = wyT(), L = [], hasSt = /역(\s|$|\d|·|,|\()/.test(p.st || '') && S.lang === 'ko', pk = ((p.ac || {}).p || [])[0];
  if (x[0] && !hasSt) { const n = wayStn(x[0]); if (n) L.push(`<li>${WY_I.s}<span>${esc(S.lang === 'ko' && !/[가-힣]/.test(n) ? n : t.st(n))}</span><b>${esc(t.min(wayM(x[0][6])))}</b></li>`); } if (x[1]) L.push(`<li>${WY_I.w}<span>${esc(t.wc)}</span><b>${esc(t.min(wayM(x[1])))}</b></li>`); if (x[2] && pk !== 'n') { const f = pk === 'f' ? t.free : pk === 'p' ? t.fee : x[2][1] === 1 ? t.fee : x[2][1] === 0 ? t.free : ''; L.push(`<li>${WY_I.p}<span>${esc(t.pk)}${f ? ` <i>${esc(f)}</i>` : ''}</span><b>${esc(t.min(wayM(x[2][0])))}</b></li>`); }
  return L.length ? `<div class="wy-n"><ul aria-label="${esc(t.near)}">${L.join('')}</ul><small>${esc(t.src)}</small></div>` : ''; }
{ const _d = placeDetail2; placeDetail2 = function (id) { const h = _d.apply(this, arguments), p = PBY[id]; if (!p || p.my || p.noloc || p.lo) return h; if (wayHas(p.r) && !WYD[p.r] && !WYD_P[p.r]) wayLoad([p.r]).then(x => { if (x && S.ui.sel === id) renderPanel(); }); const n = wayNear(p); return n ? h.replace(/(<p class="p2-sub"[^>]*>[\s\S]*?<\/p>)(?![\s\S]*<p class="p2-sub")/, `$1${n}`) : h; }; }
(window.requestIdleCallback || (f => setTimeout(f, 1500)))(() => { if (S.trip && S.trip.kind !== 'ov') interLoad(); });
/* 길을 따라 ms 동안 움직인다. xy [[경도,위도]…] */
function wayRun(xy, ms, step, done) { const D = [0]; for (let i = 1; i < xy.length; i++) D.push(D[i - 1] + Math.hypot((xy[i][0] - xy[i - 1][0]) * Math.cos(xy[i][1] * Math.PI / 180), xy[i][1] - xy[i - 1][1])); const T0_ = performance.now(), all = D[D.length - 1] || 1e-9; const f = t => { const z = clamp((t - T0_) / ms, 0, 1), e = (z < .5 ? 2 * z * z : 1 - (2 - 2 * z) ** 2 / 2) * all; let i = 1; while (i < D.length - 1 && D[i] < e) i++; const k = (e - D[i - 1]) / Math.max(1e-12, D[i] - D[i - 1]); step([xy[i - 1][0] + (xy[i][0] - xy[i - 1][0]) * k, xy[i - 1][1] + (xy[i][1] - xy[i - 1][1]) * k], z); if (z < 1) requestAnimationFrame(f); else if (done) done(); }; requestAnimationFrame(f); }
