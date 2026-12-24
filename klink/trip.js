'use strict';
/* ================================================================
   K링크 '나만의 여행' 화면 (2026-12-23 대표: 시안대로 적용)
   - 필요한 사람만 받는 파일이다: src/triplog.js 의 tlLoad() 가 /klink/trip.js 로 부른다. klink/index.html 에는 들어가지 않는다.
   - 기록은 여행마다 따로 남는다(일정을 고쳐도 지워지지 않는다):
       log = { a: [[장소 id, '2026-12-19T11:40'], …], n: { id: 한 줄 }, p: { id: [사진 id, …] }, s: [안 간 곳 id, …], at: 고친 때 }
     시각은 그 자리 휴대폰의 시각을 글자로 둔다(해외에서 남기고 한국에서 봐도 그대로). 위치(GPS)는 쓰지 않는다.
   - 사진은 비공개 저장 공간에 두고 로그인한 본인만 받는다(workers/api /klink/photo). 올리기 전에 줄이면서 촬영 위치 정보도 지워진다.
   - 지도: 제주는 그림 지도 두 장(동쪽 e · 섬 전체 a), 다른 곳은 K링크 실제 지도(MapLibre). 지도를 못 받으면 지역 윤곽만 그린다.
   ================================================================ */
(() => {
const W0 = 390, H0 = 620, col = k => LINE[k % LINE.length], EMPTY = { a: [], n: {}, p: {}, s: [] };
const svg = (d, s = 20, w = 2) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const IC = { pin: '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>', cam: '<path d="M4 8.5A2.5 2.5 0 0 1 6.5 6H8l1.5-2h5L16 6h1.5A2.5 2.5 0 0 1 20 8.5v8a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 16.5z"/><circle cx="12" cy="12.5" r="3.5"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', plus: '<path d="M12 5v14M5 12h14"/>', moon: '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/>', pen: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m14 6 4 4"/>', send: '<path d="M21 3L10 14M21 3l-7 18-4-7-7-4z"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>' };
const PLAY = '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.6v10.8a.8.8 0 0 0 1.2.7l8.6-5.4a.8.8 0 0 0 0-1.4L4.2.9A.8.8 0 0 0 3 1.6z" fill="currentColor"/></svg>';
/* 제주 장소의 그림 위 자리(390×620): [동쪽 그림 x, y, 섬 전체 그림 x, y]. 동쪽 그림에서 안 보이는 곳은 0 */
const JP = {"jj_seongsan":[134,511,240,507],"jj_halla":[0,0,180,222],"jj_pork":[269,235,308,281],"jj_dongmun":[266,232,306,278],"jj_aewol":[208,157,271,202],"jj_jusang":[0,0,111,225],"jj_dutyfree":[237,212,289,260],"jj_sunset":[212,166,273,212],"jj_udo":[239,535,291,522],"jj_hyeopjae":[0,0,230,176],"jj_osulloc":[0,0,171,182],"jj_cheonjiyeon":[0,0,98,271],"jj_seopji":[66,482,209,482],"jeju_olle":[0,0,99,275],"jeju_noodle":[260,232,302,278],"jeju_minsok":[243,210,293,257],"jeju_hallim":[0,0,242,183],"jeju_moseulpo":[0,0,118,171],"jeju_chilseong":[268,232,307,278],"jeju_nuwe":[237,213,289,261],"jeju_underground":[266,231,306,277],"jeju_ijungseop":[0,0,96,276],"jj_hamdeok":[313,304,332,345],"jj_woljeong":[335,388,341,415],"jj_bijarim":[212,388,277,415],"jj_gamgyul":[0,0,108,291],"jeju_saryeoni_forest_path":[84,282,205,329],"jeju_yongduam_rock":[265,225,305,272],"jeju_jeongbang_falls":[0,0,93,279],"jeju_cheonjeyeon_falls":[0,0,121,222],"jeju_sanbangsan_mountain":[0,0,126,177],"jeju_yongmeori_coast":[0,0,122,180],"jeju_songaksan_trail":[0,0,105,181],"jeju_saebyeol_oreum":[0,0,206,193],"jeju_eco_land_theme":[175,288,255,333],"jeju_jeju_stone_park":[162,275,248,325],"jeju_manjanggul_cave":[290,366,318,398],"jeju_halla_arboretum":[212,200,275,254],"jeju_soesokkak_estuary":[0,0,92,301],"jeju_gwangchigi_beach":[108,484,234,492],"jeju_geumneung_beach":[0,0,228,175],"jeju_hueree_natural_park":[0,0,134,295],"jeju_aqua_planet_jeju":[52,470,220,486],"jeju_snoopy_garden":[139,354,238,389],"jeju_gimnyeong_beach":[324,344,337,380],"jeju_pyoseon_beach":[0,0,118,420],"jeju_seongeup_folk_village":[46,375,189,401],"jeju_abu_oreum":[146,356,241,390],"jeju_gapado_island":[0,0,83,176],"jeju_marado_island":[0,0,52,172],"jeju_oedolgae_rock":[0,0,94,268],"jeju_st_isidore_ranch":[0,0,197,192],"jeju_jeju_43_peace":[173,260,253,307],"jeju_iho_tewoo_beach":[245,203,294,249]};
/* 직접 넣은 제주 장소: 그림을 그린 카메라로 자리를 계산한다 */
const CAM = { e: [[80.955, 33.544, -14.96], [11.387, -.344, -9.794], 31.585], a: [[80, 64, -10], [6.4, 0, 0], 46] };
function camXY(v, lat, lng) {
  const [p, t, f] = CAM[v], sub = (a, b) => a.map((q, i) => q - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], nrm = a => { const l = Math.hypot(...a); return a.map(q => q / l); }, crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const z = nrm(sub(p, t)), x = nrm(crs([0, 1, 0], z)), y = crs(z, x), q = sub([(lng - 126.55) * 92.95, .4, -(lat - 33.38) * 110.9], p), s = 1 / Math.tan(f * Math.PI / 360), d = -dot(q, z);
  return [Math.round((dot(q, x) / d * s / (W0 / H0) + 1) / 2 * W0), Math.round((1 - dot(q, y) / d * s) / 2 * H0)];
}

/* ---------- 기록 읽고 쓰기 ---------- */
const refOf = id => id === tripId() ? S : tripList().find(x => x.id === id);   // 그 여행이 실제로 들어 있는 곳
const logOf = (x, make) => { if (x && make) { if (!x.log) x.log = { a: [], n: {}, p: {}, s: [] }; x.log.at = Date.now(); } return (x && x.log) || EMPTY; };   // make: 고칠 때
const nowT = () => { const d = new Date(), z = n => String(n).padStart(2, '0'); return `${ymd(d)}T${z(d.getHours())}:${z(d.getMinutes())}`; };
const xy = id => { const p = PBY[id]; return p && !p.noloc && p.lat && p.lng ? p : null; };
const phs = (g, id) => (g.p && g.p[id]) || [];
/* 다녀온 곳을 시각 순으로. k = 며칠째(도착한 날짜 기준) */
function visits(x) {
  const g = logOf(x), n = x.plan ? x.plan.days.length : 1, plan = x.plan ? tlStops(x) : [];
  return g.a.filter(a => PBY[a[0]]).map(a => { const d = a[1] ? a[1].slice(0, 10) : '', i = d ? Math.round((toDate(d) - toDate(x.trip.start)) / 864e5) : -1, pk = plan.find(s => s.id === a[0]);
    return { id: a[0], t: a[1] ? a[1].slice(11, 16) : '', d: d || (pk ? pk.date : x.trip.start), k: i >= 0 && i < n ? i : pk ? pk.k : 0, at: a[1] || (pk ? pk.date + 'T99' : '~') }; }).sort((a, b) => a.at < b.at ? -1 : a.at > b.at ? 1 : 0);
}
const nameOf = x => { const R = [...new Set(x.plan.days.map(d => d.r))]; return `${R.slice(0, 3).map(rn).join(' · ')} ${nn(x.plan.days.length, x.trip)}`; };
const datesOf = x => `${F.date(x.trip.start)} – ${F.date(x.trip.end)}`;
const kmOf = A => { let s = 0; for (let i = 1; i < A.length; i++) { const a = xy(A[i - 1].id), b = xy(A[i].id); if (a && b) { const d = hav(a, b); if (d < 200) s += d * 1.3; } } return Math.round(s); };   // 1.3: K링크가 길 거리를 어림할 때 쓰는 값
const done = (fn, ev, p) => { fn(); persist(); renderPanel(); if (ev) track(ev, p || {}); };

/* ---------- 사진 ---------- */
const PH = new Map();
function phUrl(pid) {
  if (pid[0] === '/') return Promise.resolve(pid);   // 체험 화면의 예시 사진
  if (!PH.has(pid)) PH.set(pid, kToken().then(t => t ? fetch(K_API + '/klink/photo/' + pid, { headers: { Authorization: 'Bearer ' + t } }) : null).then(r => r && r.ok ? r.blob() : null).then(b => { if (!b) { PH.delete(pid); return ''; } return URL.createObjectURL(b); }).catch(() => { PH.delete(pid); return ''; }));
  return PH.get(pid);
}
const fillPh = root => root.querySelectorAll('img[data-ph]').forEach(im => { const pid = im.dataset.ph; im.removeAttribute('data-ph'); phUrl(pid).then(u => { if (u) im.src = u; else im.classList.add('bad'); }); });
function shrink(file) {   // 긴 쪽 1280px JPEG. 다시 그리면서 촬영 위치 같은 사진 정보도 사라진다
  return new Promise((ok, no) => { const u = URL.createObjectURL(file), im = new Image(); im.onerror = () => { URL.revokeObjectURL(u); no(new Error('img')); };
    im.onload = () => { const k = Math.min(1, 1280 / Math.max(im.naturalWidth, im.naturalHeight)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(im.naturalWidth * k)); c.height = Math.max(1, Math.round(im.naturalHeight * k)); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(u);
      (function q(v) { c.toBlob(b => { if (!b) return no(new Error('blob')); if (b.size > 900000 && v > .5) return q(v - .12); ok(b); }, 'image/jpeg', v); })(.82); }; im.src = u; });
}
async function upload(blob) {
  const local = URL.createObjectURL(blob);
  if (TLG.demo) { const id = 'demo' + PH.size; PH.set(id, Promise.resolve(local)); return id; }
  const t = await kToken(); if (!t) throw new Error('login');
  const r = await fetch(K_API + '/klink/photo', { method: 'POST', headers: { Authorization: 'Bearer ' + t, 'Content-Type': 'image/jpeg' }, body: blob }), j = await r.json().catch(() => ({}));
  if (!r.ok || !j.id) throw new Error(j.error || 'up'); PH.set(j.id, Promise.resolve(local)); return j.id;
}
let UP = 0;
function pick(tid, id, after) {
  const x = refOf(tid); if (!x) return; if (phs(logOf(x), id).length >= 5) { toast('한 곳에 사진 5장까지 남길 수 있어요'); return; }
  const f = document.createElement('input'); f.type = 'file'; f.accept = 'image/jpeg,image/png,image/webp'; f.multiple = true; f.hidden = true; document.body.appendChild(f); setTimeout(() => f.remove(), 6e5);
  f.onchange = async () => { f.remove(); const L = [...f.files].slice(0, 5 - phs(logOf(x), id).length); if (!L.length) return; UP = L.length; after(); let bad = '';
    for (const file of L) { try { const pid = await upload(await shrink(file)), y = refOf(tid); if (y) { const g = logOf(y, true); g.p = g.p || {}; (g.p[id] = g.p[id] || []).push(pid); persist(); track('klink_tl_photo', {}); } } catch (e) { bad = e.message; } UP--; after(); }
    UP = 0; if (bad) toast(bad === 'img' ? '이 사진은 열 수 없어요. 다른 사진을 골라 주세요' : bad === 'full' ? '사진 보관 공간이 가득 찼어요. 예전 사진을 지워 주세요' : '사진을 올리지 못했어요. 잠시 뒤 다시 해 주세요'); after(); };
  f.click();
}

/* ---------- 여행 중: 도착 버튼 ---------- */
function block(x) {
  const L = tlStops(x), g = logOf(x), got = new Set(g.a.map(a => a[0])), off = new Set(g.s || []), n = L.filter(s => !off.has(s.id)).length, c = L.filter(s => got.has(s.id)).length;
  const here = TLG.here && TLG.here.t === x.id && got.has(TLG.here.id) ? TLG.here.id : null, nx = here ? null : tlNext(x), v = x.id, cnt = `${n}곳 중 ${c}곳 도착`;
  const show = L.filter(s => !off.has(s.id)), ks = show.map(s => got.has(s.id) ? 2 : nx && nx.id === s.id ? 1 : 0);   // 2 도착 · 1 다음 · 0 남음
  const dots = show.length > 1 && show.length <= 12 ? `<div class="tl-dots" role="img" aria-label="${cnt}">${ks.map((k, i) => (i ? `<u class="${ks[i - 1] === 2 && k ? 'on' : ''}${ks[i - 1] ? '' : ' l'}${k ? '' : ' r'}"></u>` : '') + (k === 2 ? `<i class="ok">${svg(IC.check, 14, 3.4)}</i>` : k ? '<i class="nx"></i>' : '<i></i>')).join('')}</div>` : '';
  if (here) { const t = (g.a.find(a => a[0] === here)[1] || '').slice(11, 16), P = phs(g, here);
    return `<div class="tl-now"><div class="tl-top"><b aria-live="polite">${esc(pn(here))} 도착, ${t}</b><button type="button" class="tl-link" data-act="tlUndo" data-v="${esc(v)}">잘못 눌렀어요</button></div>${dots}
      ${P.length || UP ? `<div class="tl-ths">${P.map(p => `<img data-ph="${esc(p)}" alt="">`).join('')}${UP ? '<span class="tl-spin" role="status" aria-label="사진 올리는 중"></span>' : ''}</div>` : ''}
      <div class="tl-two"><button type="button" class="tl-btn" data-act="tlPhoto" data-v="${esc(v)}">${svg(IC.cam)}<span>${P.length ? '사진 더 남기기' : '사진 남기기'}</span></button><button type="button" class="tl-btn gh" data-act="tlNextStop">${P.length ? '다음' : '다음에'}</button></div></div>`; }
  return `<div class="tl-now"><div class="tl-top"><b aria-live="polite">${esc(tlNextT(nx.id))}</b>${c ? `<button type="button" class="tl-cnt" data-act="tlOpen" data-v="${esc(v)}">${cnt} ›</button>` : `<span class="tl-cnt">${cnt}</span>`}</div>${dots}
    <button type="button" class="tl-btn" data-act="tlHere" data-v="${esc(v)}|${esc(nx.id)}">${svg(IC.pin, 20, 2.2)}<span>${esc(pn(nx.id))}에 도착했어요</span></button>
    <button type="button" class="tl-link mid" data-act="tlOther" data-v="${esc(v)}">다른 곳에 왔어요</button></div>`;
}
const arrive = (tid, id) => { const x = refOf(tid); if (!x) return; done(() => { const g = logOf(x, true); if (!g.a.some(a => a[0] === id)) g.a.push([id, nowT()]); g.s = (g.s || []).filter(i => i !== id); TLG.here = { t: tid, id }; }, 'klink_arrive', { region: PBY[id].r }); };
Object.assign(ACT, {
  tlHere: v => { const i = v.lastIndexOf('|'); arrive(v.slice(0, i), v.slice(i + 1)); },
  tlUndo: v => { const x = refOf(v); if (!x || !TLG.here) return; const g = logOf(x, true), id = TLG.here.id; tlDropPh(phs(g, id)); done(() => { g.a = g.a.filter(a => a[0] !== id); if (g.p) delete g.p[id]; TLG.here = null; }, 'klink_arrive_undo'); },
  tlNextStop: () => { TLG.here = null; renderPanel(); },
  tlPhoto: v => { if (TLG.here) pick(v, TLG.here.id, () => { if (S.ui.tab === 'mine') renderPanel(); }); },
  tlOther: v => { const x = refOf(v); if (!x) return; const g0 = logOf(x), inP = new Set(tlStops(x).map(s => s.id)), L = tlLeft(x).concat((x.saved || []).filter(i => PBY[i] && !inP.has(i) && !g0.a.some(a => a[0] === i) && !(g0.s || []).includes(i)).map(id => ({ id, k: -1 })));   // 일정에 못 넣은 곳도 고를 수 있게
    openModal(`<h2 class="h2">어디에 왔나요?</h2><div class="tl-list">${L.map(s => `<div><button type="button" class="nm" data-id="${esc(s.id)}"><b>${esc(pn(s.id))}</b><small>${s.k < 0 ? '일정에 못 넣은 곳' : `${s.k + 1}일 · ${esc(F.date(s.date))}`}</small></button><button type="button" class="no" data-no="${esc(s.id)}">안 가요</button></div>`).join('')}</div>`, m => {
      m.querySelectorAll('[data-id]').forEach(b => { b.onclick = () => { closeModal(); arrive(v, b.dataset.id); }; });
      m.querySelectorAll('[data-no]').forEach(b => { b.onclick = () => { const g = logOf(x, true); g.s = [...new Set([...(g.s || []), b.dataset.no])]; persist(); b.closest('div').remove(); renderPanel(); if (!m.querySelector('[data-id]')) closeModal(); }; }); }); }
});

/* ---------- 마이 여행: 여행 중 카드에 도착 버튼, 다녀온 뒤 '방금 다녀온 여행' ---------- */
function mine(h, W) {
  const tp = document.createElement('template'); tp.innerHTML = h; const R = tp.content, x = W.live[0], today = ymd(new Date()), cards = [...R.querySelectorAll('.v3-tw')];
  const cardOf = id => cards.find(c => c.querySelector('.v3-trip').dataset.v === id);
  if (x) { const c = cardOf(x.id); if (c) { c.classList.add('has-ac'); const ac = c.querySelector('.v3-tac'), b = block(x); if (ac) ac.insertAdjacentHTML('beforebegin', b); else c.insertAdjacentHTML('beforeend', b); if (cards[0] !== c) cards[0].before(c); } }
  const d = W.done[0], h2 = R.querySelector('.v3-h2');
  if (d && h2 && today <= addDays(d.trip.end, 14)) { const A = visits(d), g = logOf(d), np = A.reduce((s, a) => s + phs(g, a.id).length, 0);
    h2.insertAdjacentHTML('beforebegin', `<h2 class="v3-h2">방금 다녀온 여행</h2><div class="tl-done"><div class="tl-dc">${mini(A, g)}<span class="tx"><span class="bd">나만의 여행 완성</span><b>${esc(nameOf(d))}</b><small>${esc(datesOf(d))}<br>${A.length}곳${np ? ` · 사진 ${np}장` : ''}</small></span></div><button type="button" class="tl-btn" data-act="tlOpen" data-v="${esc(d.id)}">나만의 여행 보기</button></div>`); }
  const ids = new Set(W.done.map(t => t.id));
  R.querySelectorAll('.v3-row[data-act="v3Open"]').forEach(b => { if (!ids.has(b.dataset.v)) return; b.dataset.act = 'tlOpen'; const i = b.querySelector('i'); if (i) { i.textContent = '나만의 여행 ›'; i.className = 'tl-go'; } });
  const o = document.createElement('div'); o.appendChild(R); return o.innerHTML;
}
/* 작은 지도 그림: 제주는 그림 지도에서 다닌 곳 둘레만 잘라 보이고, 다른 곳은 다녀온 곳 사진 */
function mini(A, g) {
  const J = jeju(A);
  if (!J) { const own = A.map(a => phs(g, a.id)[0]).find(Boolean), id = A.map(a => a.id).find(i => spotOf(i).s && spotOf(i).s.photo); if (own) return `<img class="tl-mini" data-ph="${esc(own)}" alt="">`; if (id) return `<span class="tl-mini" style="background-image:url('${esc(spotOf(id).s.photo.src)}')"></span>`; }
  const G = J || merc(A); if (!G) return '<span class="tl-mini"></span>';
  const P = A.filter(a => G.at[a.id]).map(a => G.at[a.id]), xs = P.map(p => p[0]), ys = P.map(p => p[1]), mw = 132, mh = 148;
  let w = Math.max(Math.max(...xs) - Math.min(...xs) + 70, 150), ht = Math.max(Math.max(...ys) - Math.min(...ys) + 70, w * mh / mw); w = Math.min(W0, ht * mw / mh); ht = w * mh / mw;
  const x0 = clamp((Math.min(...xs) + Math.max(...xs)) / 2 - w / 2, 0, W0 - w), y0 = clamp((Math.min(...ys) + Math.max(...ys)) / 2 - ht / 2, 0, H0 - ht), k = mw / w, sg = segs(A, G.at);
  return `<span class="tl-mini" ${J ? `style="background:url(/klink/img/trip-jeju-${J.v}-s.webp) ${-x0 * k}px ${-y0 * k}px/${W0 * k}px ${H0 * k}px"` : ''}><svg viewBox="${x0} ${y0} ${w} ${ht}" fill="none" stroke-linecap="round" aria-hidden="true">${sg.map(s => `<path d="${s.d}" stroke="#fff" stroke-width="${9 / k * 1.1}"/>`).join('')}${sg.map(s => `<path d="${s.d}" stroke="${col(s.k)}" stroke-width="${5.4 / k}"/>`).join('')}${A.filter(a => G.at[a.id]).map(a => `<circle cx="${G.at[a.id][0]}" cy="${G.at[a.id][1]}" r="${6 / k}" fill="#fff" stroke="${col(a.k)}" stroke-width="${3.6 / k}"/>`).join('')}</svg></span>`;
}

/* ---------- 지도 위 자리와 길 ---------- */
function jeju(A) {
  const L = A.filter(a => xy(a.id)); if (!L.length || L.some(a => PBY[a.id].r !== 'jeju')) return null;
  const raw = (v, id) => { const j = JP[id]; if (!j) return camXY(v, PBY[id].lat, PBY[id].lng); return v === 'e' ? [j[0], j[1]] : [j[2], j[3]]; };
  const inE = L.every(a => { const q = raw('e', a.id); return q[0] >= 20 && q[0] <= 372 && q[1] >= 150 && q[1] <= 575; }), v = inE ? 'e' : 'a', at = {};
  L.forEach(a => { at[a.id] = raw(v, a.id); }); return { v, at: spread(at) };
}
/* 너무 붙은 점은 살짝 벌려 번호가 보이게 */
function spread(at) {
  const K = Object.keys(at), P = K.map(k => at[k].slice());
  for (let n = 0; n < 40; n++) { let mv = 0; for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { let dx = P[j][0] - P[i][0], dy = P[j][1] - P[i][1], d = Math.hypot(dx, dy); if (d >= 24) continue; if (d < .5) { dx = (j % 2 ? 1 : -1); dy = .6; d = 1.17; } const s = (24 - d) / 2 / d; P[i][0] -= dx * s; P[i][1] -= dy * s; P[j][0] += dx * s; P[j][1] += dy * s; mv = 1; } if (!mv) break; }
  const o = {}; K.forEach((k, i) => { o[k] = [Math.round(clamp(P[i][0], 16, W0 - 16)), Math.round(clamp(P[i][1], 120, H0 - 40))]; }); return o;
}
/* 실제 지도: 다닌 곳이 모두 들어오는 가운데와 확대 정도(웹 메르카토르)를 직접 계산해, 지도와 길이 어긋나지 않게 한다 */
const MX = g => (g + 180) / 360, MY = a => { const s = Math.sin(a * Math.PI / 180); return .5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
function merc(A) {
  const L = A.filter(a => xy(a.id)).map(a => ({ id: a.id, X: MX(PBY[a.id].lng), Y: MY(PBY[a.id].lat) })); if (!L.length) return null;
  const x0 = Math.min(...L.map(p => p.X)), x1 = Math.max(...L.map(p => p.X)), y0 = Math.min(...L.map(p => p.Y)), y1 = Math.max(...L.map(p => p.Y)), box = [54, 150, W0 - 54, H0 - 130];
  const z = Math.min(Math.log2((box[2] - box[0]) / 512 / Math.max(x1 - x0, 1e-9)), Math.log2((box[3] - box[1]) / 512 / Math.max(y1 - y0, 1e-9)), 13.6), Z = 512 * 2 ** z, ox = (box[0] + box[2]) / 2 - (x0 + x1) / 2 * Z, oy = (box[1] + box[3]) / 2 - (y0 + y1) / 2 * Z, at = {};
  L.forEach(p => { at[p.id] = [Math.round(p.X * Z + ox), Math.round(p.Y * Z + oy)]; });
  const cx = (W0 / 2 - ox) / Z, cy = (H0 / 2 - oy) / Z;
  return { v: 'map', at: spread(at), z, c: [cx * 360 - 180, 360 / Math.PI * Math.atan(Math.exp((.5 - cy) * 2 * Math.PI)) - 90], f: (lng, lat) => [MX(lng) * Z + ox, MY(lat) * Z + oy] };
}
function segs(A, at) {   // 도착한 순서대로 잇는 길. 색은 도착한 날, 우도는 배라서 점선
  const o = []; let pr = null; A.forEach((a, i) => { const q = at[a.id]; if (!q) return; if (pr) { const [x1, y1] = pr.q, [x2, y2] = q, dx = x2 - x1, dy = y2 - y1, b = Math.min(26, Math.hypot(dx, dy) * .16) * (i % 2 ? 1 : -1), l = Math.hypot(dx, dy) || 1;
    o.push({ d: `M${x1} ${y1}Q${Math.round((x1 + x2) / 2 - dy / l * b)} ${Math.round((y1 + y2) / 2 + dx / l * b)} ${x2} ${y2}`, k: a.k, i, sea: /udo|gapado|marado|ulleung/.test(a.id) || /udo|gapado|marado/.test(pr.id) }); } pr = { q, id: a.id }; }); return o;
}
let CTX = null;
const tw = s => { CTX = CTX || document.createElement('canvas').getContext('2d'); CTX.font = '600 12px "Pretendard Variable",Pretendard,sans-serif'; return Math.ceil(CTX.measureText(s).width) + 18; };
/* 이름표·사진을 점과 서로 겹치지 않는 자리에 놓는다. 자리가 없으면 그 이름표만 뺀다(번호와 아래 목록에는 그대로 있다) */
function labels(A, at, g) {
  const dots = A.filter(a => at[a.id]).map(a => at[a.id]), bl = dots.filter(d => d[0] < 160 && d[1] > 450).length, br = dots.filter(d => d[0] > 230 && d[1] > 450).length, side = bl < br ? 'l' : 'r';
  const taken = [[0, 0, W0, 112], side === 'r' ? [246, 500, 140, 94] : [8, 500, 140, 94]], out = [], cut = (a, b) => Math.max(0, Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]));
  const cost = r => (r[0] < 4 || r[1] < 104 || r[0] + r[2] > W0 - 4 || r[1] + r[3] > H0 - 28 ? 9e3 : 0) + taken.reduce((s, t) => s + cut(r, t) * 3, 0) + dots.reduce((s, d) => s + cut(r, [d[0] - 12, d[1] - 12, 24, 24]) * 4, 0);
  const put = (a, c, max) => { const b = c.map(q => ({ q, c: cost(q.r) })).sort((x, y) => x.c - y.c)[0]; if (b && b.c <= max) { taken.push(b.q.r); out.push(Object.assign({ a }, b.q)); } };
  const vis = A.map((a, i) => ({ a, n: i + 1, ph: phs(g, a.id)[0] })).filter(o => at[o.a.id]);
  vis.filter(o => o.ph).slice(0, 6).forEach(o => { const [x, y] = at[o.a.id], C = []; for (const s of [-35, -56, -14, -20, -50]) { C.push({ r: [x + s, y - 91, 70, 70], tip: ['b', -s], ph: o.ph, n: o.n }, { r: [x + s, y + 19, 70, 70], tip: ['t', -s], ph: o.ph, n: o.n }); } put(o.a, C, 500); });
  vis.filter(o => !out.some(q => q.a === o.a)).forEach(o => { const [x, y] = at[o.a.id], w = tw(pn(o.a.id)), C = [[x + 16, y - 12], [x - 16 - w, y - 12], [x - w / 2, y + 16], [x - w / 2, y - 40], [x + 9, y + 13], [x - 9 - w, y + 13], [x + 9, y - 37], [x - 9 - w, y - 37]].map(q => ({ r: [Math.round(q[0]), Math.round(q[1]), w, 24], n: o.n })); put(o.a, C, 160); });
  return { out, side };
}
function mapHTML(x, A) {
  const g = logOf(x), G = jeju(A) || merc(A); if (!G) return { h: '', G: null };
  const S1 = segs(A, G.at), L = labels(A, G.at, g), ln = (w, c, sw) => S1.map(s => `<path d="${s.d}" stroke="${c || col(s.k)}" stroke-width="${w}"${s.sea ? ` stroke-dasharray=".1 ${sw}"` : ''}/>`).join('');
  const nm = p => { const s = pn(p); return s.length > 7 && tw(s) > 78 ? s.slice(0, 6) + '…' : s; };
  const pins = L.out.map(o => o.ph ? `<div class="tl-pol" data-pin="${o.n}" style="left:${Math.round(o.r[0])}px;top:${Math.round(o.r[1])}px;transform-origin:${o.tip[1]}px ${o.tip[0] === 'b' ? '100%' : '0'}"><i style="left:${clamp(o.tip[1], 12, 58) - 5}px;${o.tip[0] === 'b' ? 'bottom' : 'top'}:-4px"></i><img data-ph="${esc(o.ph)}" alt=""><span>${esc(nm(o.a.id))}</span></div>` : `<span class="tl-tag" data-pin="${o.n}" style="left:${o.r[0]}px;top:${o.r[1]}px">${esc(pn(o.a.id))}</span>`).join('');
  const base = G.v === 'map' ? '<div class="tl-base"></div>' : `<img class="tl-pic" src="/klink/img/trip-jeju-${G.v}.webp" alt="동쪽 하늘에서 내려다본 제주도 그림 지도">`;
  return { G, h: `<section class="tl-map" aria-label="여행 지도">${base}<div class="tl-in"><div class="tl-scrim"></div>
    <svg width="${W0}" height="${H0}" viewBox="0 0 ${W0} ${H0}" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><defs><mask id="tlm" maskUnits="userSpaceOnUse" x="0" y="0" width="${W0}" height="${H0}"><path class="tl-full" d="${S1.map(s => s.d).join('')}" stroke="#fff" stroke-width="20"/></mask></defs>
      <g class="tl-b">${ln(9, '#fff', 11)}${ln(5, '', 11)}</g><g class="tl-pg" mask="url(#tlm)" style="opacity:0">${ln(9, '#fff', 11)}${ln(5, '', 11)}</g>
      ${A.map((a, i) => G.at[a.id] ? `<g><circle cx="${G.at[a.id][0]}" cy="${G.at[a.id][1]}" r="10.5" fill="#fff" stroke="${col(a.k)}" stroke-width="3.5"/><text x="${G.at[a.id][0]}" y="${G.at[a.id][1] + 4.3}" text-anchor="middle" class="tl-n">${i + 1}</text></g>` : '').join('')}</svg>
    ${pins}${S1.length ? `<img class="tl-mong ${L.side}" src="/klink/img/trip-mong.webp" alt=""><button type="button" class="tl-play ${L.side}" data-act="tlPlay">${PLAY}<span>길 따라가기</span></button>` : ''}<div class="tl-cap" aria-live="polite"></div></div></section>` };
}

/* ---------- 나만의 여행 ---------- */
let CUR = null;
const DEG = [-7, 5, -4, 8, -6, 4, -5];
function story(id) {
  const x = refOf(id); if (!x || !x.plan) return ''; const A = visits(x); if (!A.length) return '';
  const g = logOf(x), M = mapHTML(x, A), dn = new Set(A.map(a => a.d)).size, km = kmOf(A), v = esc(id); CUR = { id, x, A, G: M.G };
  const days = [...new Set(A.map(a => a.k))].sort((a, b) => a - b), last = A[A.length - 1];
  const item = (a, i) => { const P = phs(g, a.id), n = (g.n || {})[a.id] || '', any = P.length || n;
    return `<li class="tl-st${a === last ? ' last' : ''}" style="--c:${col(a.k)}"><div class="tl-tm" style="transform:rotate(${DEG[i % 7]}deg)"><b>${a.t || '✓'}</b></div><div class="tx"><div class="nm"><b>${esc(pn(a.id))}</b>${any ? `<button type="button" class="tl-pen" data-act="tlEdit" data-v="${v}|${esc(a.id)}" aria-label="${esc(pn(a.id))} 기록 고치기">${svg(IC.pen, 18)}</button>` : ''}</div>
      ${n ? `<p>${esc(n)}</p>` : ''}${P.length ? `<div class="tl-phs n${Math.min(P.length, 3)}">${P.map(p => `<img data-ph="${esc(p)}" alt="${esc(pn(a.id))}에서 찍은 사진">`).join('')}</div>` : ''}
      ${any ? '' : `<button type="button" class="tl-add" data-act="tlEdit" data-v="${v}|${esc(a.id)}">${svg(IC.plus, 18, 2.2)}<span>사진이나 한 줄 더하기</span></button>`}</div></li>`; };
  const night = k => { const d = x.plan.days[k], st = d && (x.stayOv || {})[d.r]; return st && STAY_BY[st] ? `<li class="tl-nt"><span class="mo">${svg(IC.moon, 18)}</span><b>${esc(sn(st))}에서 1박</b></li>` : ''; };
  const tl = days.map((k, j) => `<li class="tl-dh${j ? '' : ' first'}"><h3>${k + 1}일<span>${esc(F.date(addDays(x.trip.start, k)))}</span></h3></li>` + A.map((a, i) => a.k === k ? item(a, i) : '').join('') + (j < days.length - 1 ? night(k) : '')).join('');
  return `<div class="tl-story">${TLG.demo ? `<div class="tl-demo"><span>체험 화면이에요. 저장되지 않아요</span><button type="button" data-act="tlQuit">끝내기</button></div>` : ''}
    ${M.h ? '<div class="tl-hd">' : '<div class="tl-hd flat">'}<button type="button" class="tl-back" data-act="tlClose">‹ 마이 여행</button><h1>${esc(nameOf(x))}</h1><p>${esc(datesOf(x))}</p></div>${M.h}
    <section class="tl-sheet" aria-label="여행 기록"><h2>${km >= 1 ? `${dn}일 동안 ${A.length}곳, 약 ${km}km를 다녔어요` : `${A.length}곳에 다녀왔어요`}</h2>${TLG.demo || hintOnce('tl') ? '<p class="s">도착할 때 누른 시간과 사진으로 저절로 만들어졌어요.</p>' : ''}<ol>${tl}</ol></section>
    <section class="tl-share"><h2>이 여행 보여 주기</h2><p>지금은 내 계정에만 저장돼 있어요.</p><div class="tl-wait" aria-disabled="true">${svg(IC.send)}<span>친구에게 공유</span><em>준비 중</em></div><button type="button" class="tl-btn gh" data-act="tlReview" data-v="${v}">어라운드툴에 후기 남기기</button></section>
    <div class="tl-ft"><button type="button" class="tl-link" data-act="v3Open" data-v="${v}">계획했던 일정 보기</button><button type="button" class="tl-link del" data-act="tlErase" data-v="${v}">이 기록 지우기</button></div>${TLG.demo ? '<p class="tl-cr">예시 여행입니다. 사진: Grapesurgeon (CC BY-SA 4.0), -Jérôme-·cattan2011 (CC BY 2.0), song songroov·thddbwnd (CC BY 3.0)</p>' : ''}</div>`;
}
Object.assign(ACT, {
  tlQuit: () => { location.replace(location.pathname); },
  tlPlay: () => play(),
  tlErase: v => { const x = refOf(v); if (!x || !confirm('이 여행의 도착 기록, 한 줄, 사진을 모두 지울까요?\n되돌릴 수 없어요. 여행 일정은 그대로 남아요.')) return; tlDropPh(Object.values(logOf(x).p || {}).flat()); TLG.view = TLG.here = null; done(() => { x.log = { a: [], n: {}, p: {}, s: [], at: Date.now() }; }, 'klink_tl_erase'); toast('기록을 지웠어요'); },
  tlEdit: v => { const i = v.lastIndexOf('|'), tid = v.slice(0, i), id = v.slice(i + 1), x = refOf(tid); if (!x) return; const g = logOf(x), a = g.a.find(q => q[0] === id); if (!a) return; g.p = g.p || {};
    const draw = m => { const P = phs(g, id); m.querySelector('.tl-ths').innerHTML = P.map(p => `<span><img data-ph="${esc(p)}" alt=""><button type="button" data-del="${esc(p)}" aria-label="사진 지우기">${svg(IC.x, 14, 2.6)}</button></span>`).join('') + (UP ? '<span class="tl-spin" role="status" aria-label="사진 올리는 중"></span>' : P.length < 5 ? `<button type="button" class="ad">${svg(IC.cam)}<small>사진</small></button>` : ''); fillPh(m);
      const ad = m.querySelector('.ad'); if (ad) ad.onclick = () => pick(tid, id, () => { if (m.isConnected) draw(m); }); m.querySelectorAll('[data-del]').forEach(b => { b.onclick = () => { const p = b.dataset.del; g.p[id] = phs(g, id).filter(q => q !== p); if (!g.p[id].length) delete g.p[id]; logOf(x, true); persist(); tlDropPh([p]); draw(m); }; }); };
    openModal(`<h2 class="h2">${esc(pn(id))}</h2><div class="tl-ed"><label><span>도착 시각</span><input type="time" value="${esc((a[1] || '').slice(11, 16))}"></label><label><span>한 줄</span><input type="text" maxlength="80" value="${esc((g.n || {})[id] || '')}" placeholder="기억하고 싶은 한마디"></label><div class="tl-ths ed"></div></div>
      <button type="button" class="btn block" data-ok>저장하기</button><button type="button" class="tl-link mid" data-rm>안 간 곳이에요</button>`, m => { draw(m);
      const close = () => { const n = m.querySelector('input[type=text]').value.trim(), t = m.querySelector('input[type=time]').value; g.n = g.n || {}; if (n) g.n[id] = n; else delete g.n[id]; if (/^\d\d:\d\d$/.test(t) && a[1]) a[1] = a[1].slice(0, 11) + t; };
      m.querySelector('[data-ok]').onclick = () => { done(() => { logOf(x, true); close(); }); closeModal(); };
      m.querySelector('[data-rm]').onclick = () => { closeModal(); tlDropPh(phs(g, id)); done(() => { logOf(x, true); g.a = g.a.filter(q => q !== a); if (g.p) delete g.p[id]; if (g.n) delete g.n[id]; g.s = [...new Set([...(g.s || []), id])]; if (!g.a.length) TLG.view = null; }); }; }); },
  /* 후기: 도착 기록과 한 줄로 여행 이야기 초안을 채워 글쓰기 화면으로 보낸다(기존 후기 초안과 같은 형식) */
  tlReview: v => { if (TLG.demo) { toast('체험 화면에서는 후기를 쓰지 않아요'); return; } const x = refOf(v); if (!x) return; const A = visits(x), g = logOf(x), m = MYT(), rs = [...new Set(A.map(a => PBY[a.id].r))], ks = [...new Set(A.map(a => a.k))].sort((a, b) => a - b);
    const lines = ks.map(k => `${k + 1}일차 · ${F.date(addDays(x.trip.start, k))} · ${A.filter(a => a.k === k).map(a => pn(a.id)).join(' → ')}`), ns = A.filter(a => (g.n || {})[a.id]).map(a => `- ${pn(a.id)}: ${g.n[a.id]}`);
    const b = ['■ 다녀온 코스 (K링크 나만의 여행에서 불러왔어요)', ...lines, '', ...(ns.length ? ['■ 남긴 한 줄', ...ns, ''] : []), '■ 가장 좋았던 곳과 이유', '', '', '■ 아쉬웠던 점', '', '', '■ 다음에 가는 사람에게 팁 (이동·시간·비용)', '', ''].join('\n');
    try { const old = JSON.parse(localStorage.getItem('story_draft') || 'null'); if (old && old.b && old.b.trim() && old.from !== 'klink' && !confirm(m.draftQ)) return; localStorage.setItem('story_draft', JSON.stringify({ t: m.rvT(rs.slice(0, 3).map(krName).join('·'), nn(x.plan.days.length, x.trip)).replace(/\s+/g, ' ').slice(0, 60), r: rs[0] || '', b, from: 'klink' })); } catch (e) {}
    track('klink_review_start', { member: MEMBER, n: A.length }); LEAVING_OK = true; location.href = '/story/?write=1'; }
});
/* ---------- 그린 뒤: 크기 맞추기·사진·지도 ---------- */
let MAP = null;
const dropMap = () => { if (MAP && MAP.m) try { MAP.m.remove(); } catch (e) {} MAP = null; };
function after() {
  fillPh(pin); const box = pin.querySelector('.tl-map'), st = pin.querySelector('.tl-story');
  if (st) { const c = getComputedStyle(pin); st.style.setProperty('--tl-t', c.paddingTop); st.style.setProperty('--tl-x', c.paddingLeft); }
  if (!box) { if (!TLG.view) dropMap(); stop(); return; } stop();
  const inn = box.querySelector('.tl-in'), fit = () => { const k = box.clientWidth / W0; if (k) { inn.style.transform = `scale(${k})`; box.style.height = H0 * k + 'px'; } }; fit();
  const G = CUR.G, base = box.querySelector('.tl-base'); if (!base) { dropMap(); return; }
  const key = CUR.id + JSON.stringify(G.at); if (MAP && MAP.key === key) { base.replaceWith(MAP.el); if (MAP.m) MAP.m.resize(); return; }
  dropMap(); const me = MAP = { key, el: base, m: null }; outline(base, G, CUR.A);
  klLibs().then(() => { if (MAP !== me || !base.isConnected || !MapGL.glOK()) return; const d = document.createElement('div'); d.className = 'tl-gl'; base.appendChild(d); const kr = CUR.A.every(a => !isOv(PBY[a.id].r));
    let m; try { m = new maplibregl.Map({ container: d, style: MapGL.STYLE, center: G.c, zoom: G.z + Math.log2((box.clientWidth || W0) / W0), interactive: false, attributionControl: false, fadeDuration: 0, localIdeographFontFamily: '"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif' }); } catch (e) { d.remove(); return; }
    me.m = m; m.addControl(new maplibregl.AttributionControl({ compact: true }), box.querySelector('.tl-play.l') ? 'bottom-right' : 'bottom-left'); m.once('style.load', () => { MapGL.restyle(m); for (const l of m.getStyle().layers) { if (l.type !== 'symbol') continue; if (/poi|transit|housenum|shield|ref/.test(l.id)) { try { m.setLayoutProperty(l.id, 'visibility', 'none'); } catch (e) {} continue; }
      if (l.layout && l.layout['text-field'] && JSON.stringify(l.layout['text-field']).includes('name')) try { m.setLayoutProperty(l.id, 'text-field', kr ? ['coalesce', ['get', 'name:ko'], ['get', 'name']] : ['coalesce', ['get', 'name:ko'], ['get', 'name:latin'], ['get', 'name']]); } catch (e) {} } });
    m.once('load', () => { d.classList.add('on'); const at = d.querySelector('.maplibregl-ctrl-attrib.maplibregl-compact-show'); if (at) setTimeout(() => { at.classList.remove('maplibregl-compact-show'); at.removeAttribute('open'); }, 5000); }); m.on('error', () => {}); });
}
/* 실제 지도가 오기 전·못 받을 때: 지역 윤곽 */
function outline(el, G, A) {
  const rs = [...new Set(A.map(a => PBY[a.id].r))].slice(0, 4), d = p => p.map(r => 'M' + r.map(q => G.f(q[0], q[1]).map(n => Math.round(n)).join(' ')).join('L') + 'Z').join('');
  Promise.all(rs.map(r => fetch(`/klink/geo/${r}.json?v=${window.__GEOV__ || 1}`).then(q => q.ok ? q.json() : null).catch(() => null))).then(L => { if (!el.isConnected || !L.some(Boolean)) return;
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', `0 0 ${W0} ${H0}`); s.setAttribute('class', 'tl-ol');
    s.innerHTML = L.filter(Boolean).map(j => j.neigh.map(p => `<path class="n" d="${d(p)}"/>`).join('')).join('') + L.filter(Boolean).map(j => j.munis.map(m => m.g.map(p => `<path d="${d(p)}"/>`).join('')).join('')).join(''); el.prepend(s); });
}
window.addEventListener('resize', () => { const box = pin && pin.querySelector('.tl-map'); if (box) { const k = box.clientWidth / W0; box.querySelector('.tl-in').style.transform = `scale(${k})`; box.style.height = H0 * k + 'px'; if (MAP && MAP.m && CUR.G.z) { MAP.m.resize(); MAP.m.jumpTo({ center: CUR.G.c, zoom: CUR.G.z + Math.log2(k) }); } } });

/* ---------- 길 따라가기: 떠몽이가 도착한 순서대로 다니고, 닿으면 사진·이름이 나타난다 ---------- */
let RAF = 0, ON = false;
function stop() { cancelAnimationFrame(RAF); ON = false; }
function play() {
  const box = pin.querySelector('.tl-map'); if (!box || ON) return; const q = s => box.querySelector(s), full = q('.tl-full'), mong = q('.tl-mong'), cap = q('.tl-cap'), b0 = q('.tl-b'), pg = q('.tl-pg'), A = CUR.A.filter(a => CUR.G.at[a.id]), S1 = segs(CUR.A, CUR.G.at), T = full.getTotalLength(); if (!T) return;
  ON = true; track('klink_tl_replay', {}); const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, tmp = document.createElementNS('http://www.w3.org/2000/svg', 'path'), at = [0]; S1.forEach(s => { tmp.setAttribute('d', s.d); at.push(at[at.length - 1] + tmp.getTotalLength()); });
  const pins = [...box.querySelectorAll('[data-pin]')], mx = mong.offsetLeft + 46, my = mong.offsetTop + 78, num = a => CUR.A.indexOf(a) + 1;
  pins.forEach(p => { p.style.transition = calm ? 'none' : 'transform .35s cubic-bezier(.2,1.6,.4,1),opacity .2s'; p.style.transform = 'scale(.3)'; p.style.opacity = '0'; });
  b0.style.opacity = '.3'; pg.style.opacity = '1'; full.style.strokeDasharray = T + ' ' + T; full.style.strokeDashoffset = T; mong.style.zIndex = 3; cap.style.opacity = '1'; if (box.getBoundingClientRect().top < 40) box.scrollIntoView({ block: 'start', behavior: calm ? 'auto' : 'smooth' });
  const place = d => { const p = full.getPointAtLength(d); mong.style.transform = `translate(${p.x - mx}px,${p.y - my}px) scale(.62)`; full.style.strokeDashoffset = T - d; };
  const got = k => { const a = A[k], p = pins.find(e => +e.dataset.pin === num(a)); if (p) { p.style.transform = 'none'; p.style.opacity = '1'; } cap.textContent = `${a.k + 1}일 ${a.t} ${pn(a.id)}`; };
  const SP = Math.max(.26, T / 9000); let i = 0, t0 = performance.now(), hold = true, seg = 0; place(0); got(0);
  const fin = () => { ON = false; b0.style.opacity = ''; pg.style.opacity = '0'; cap.style.opacity = '0'; mong.style.transition = 'transform .5s ease'; mong.style.transform = 'none'; mong.style.zIndex = ''; setTimeout(() => { mong.style.transition = ''; pins.forEach(p => { p.style.transition = p.style.transform = p.style.opacity = ''; }); }, 520); };
  const step = now => { if (!box.isConnected) { ON = false; return; } const dt = now - t0;
    if (hold) { if (dt > (calm ? 900 : 560)) { if (i === A.length - 1) return fin(); hold = false; t0 = now; seg = Math.max(260, (at[i + 1] - at[i]) / SP); } }
    else { let k = calm ? 1 : Math.min(1, dt / seg); k = k * k * (3 - 2 * k); place(at[i] + (at[i + 1] - at[i]) * k); if (k >= 1) { i++; got(i); hold = true; t0 = now; } }
    RAF = requestAnimationFrame(step); };
  RAF = requestAnimationFrame(step);
}

/* ---------- 체험 (/klink/#trip-demo): 예시 제주 여행 ---------- */
function demo() {
  if (S.lang !== 'ko') setLang('ko'); const D = [['jj_hamdeok', 'jj_woljeong'], ['jj_seongsan', 'jj_udo', 'jj_seopji', 'jj_bijarim'], ['jj_dongmun']], s = addDays(ymd(new Date()), -1), P = '/assets/photos/';
  S.trips = []; S.tripId = 'tdemo'; S.trip = Object.assign(DEFAULT().trip, { start: s, end: addDays(s, 2), kind: 'kr', pick: 1 }); S.saved = D.flat(); S.order = ['jeju']; S.stayOv = {}; S.check = undefined; S.course = { r: 'jeju', days: D, exact: true }; S.plan = generatePlan(); S.plan.fixed = true; S.plan.fixSig = v3Sig();
  S.log = { a: [['jj_hamdeok', s + 'T11:40'], ['jj_woljeong', s + 'T14:10'], ['jj_seongsan', addDays(s, 1) + 'T06:50']], n: { jj_hamdeok: '렌터카 받자마자 온 첫 바다. 바람은 찬데 물색은 그대로예요.', jj_seongsan: '구름 사이로 해가 잠깐. 그래도 올라간 보람 있었어요.' }, p: { jj_hamdeok: [P + 'k-jj-hamdeok.jpg'], jj_seongsan: [P + 'jeju-seongsan.jpg', P + 'jeju-seongsan-coast.jpg'] }, s: [] };
  TLG.view = null; S.aiRes = null; S.ui.tab = 'home'; go('mine');
}
{ const _b = bindPanel; bindPanel = function () { const r = _b.apply(this, arguments); try { after(); } catch (e) { console.error(e); } return r; }; }

const css = document.createElement('style'); css.id = 'tl-css'; css.textContent = `
.tl-now{margin:0 12px;padding:14px 4px 4px;border-top:1px solid #ECEEF2;display:flex;flex-direction:column;gap:12px}
.tl-top{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:24px}.tl-top>b{font-size:var(--f2);line-height:24px;font-weight:var(--w1);word-break:keep-all;text-wrap:balance}
.tl-cnt{flex:none;font:inherit;font-size:var(--f4);line-height:21px;color:#667085;border:0;background:none;padding:0;white-space:nowrap}button.tl-cnt{min-height:44px;margin:-10px -4px;padding:0 4px;cursor:pointer}
.tl-link{flex:none;min-height:44px;margin:-10px -8px;padding:0 8px;border:0;background:none;color:#1D4ED8;font:inherit;font-size:var(--f4);font-weight:var(--w2);cursor:pointer}.tl-link.mid{align-self:center;display:block;margin:-6px auto -2px}.tl-link.del{color:#667085}.tl-ft{display:flex;justify-content:space-between;padding:0 26px}
.tl-dots{display:flex;align-items:center;height:22px}.tl-dots i{flex:none;width:12px;height:12px;margin:0 5px;border-radius:50%;background:#B6C5E8}.tl-dots i.ok,.tl-dots i.nx{width:22px;height:22px;margin:0;display:flex;align-items:center;justify-content:center;color:#fff;background:#1D4ED8}.tl-dots i.nx{background:#fff;border:5px solid #1D4ED8;box-sizing:border-box}.tl-dots u{flex:1;height:3px;background:#D5DEF2}.tl-dots u.on{background:#1D4ED8}.tl-dots u.l{margin-left:-5px}.tl-dots u.r{margin-right:-5px}
.tl-btn{width:100%;min-height:52px;padding:8px 14px;border:0;border-radius:16px;background:#1D4ED8;color:#fff;display:flex;align-items:center;justify-content:center;gap:7px;font:inherit;font-size:var(--f3);font-weight:var(--w2);line-height:1.3;word-break:keep-all;cursor:pointer}.tl-btn svg{flex:none}.tl-btn.gh{background:#fff;color:#12151F;box-shadow:inset 0 0 0 1.5px #E6E8EE}
.tl-now+.v3-tac .btn:not(.ghost){background:#fff;color:#12151F;box-shadow:inset 0 0 0 1.5px #E6E8EE}
.tl-two{display:grid;grid-template-columns:minmax(0,1fr) 96px;gap:8px}
.tl-ths{display:flex;gap:8px;flex-wrap:wrap}.tl-ths img{width:56px;height:56px;border-radius:12px;object-fit:cover;background:#E9ECF2;display:block}.tl-ths>span{position:relative;display:block}.tl-ths.ed img,.tl-ths.ed .ad{width:72px;height:72px}.tl-ths button[data-del]{position:absolute;right:-10px;top:-10px;width:44px;height:44px;border:0;background:none;padding:0;cursor:pointer;color:#fff}.tl-ths button[data-del] svg{width:24px;height:24px;padding:5px;box-sizing:border-box;border-radius:50%;background:rgba(18,21,31,.82);margin:auto;display:block}
.tl-ths .ad{border:1px dashed #9DB4F0;border-radius:12px;background:#F3F6FF;color:#1D4ED8;font:inherit;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;cursor:pointer}.tl-ths .ad small{font-size:var(--f5)}
.tl-spin{width:56px;height:56px;border-radius:12px;background:#E9ECF2;display:grid!important;place-items:center}.tl-spin::after{content:"";width:20px;height:20px;border:3px solid #C9D3EA;border-top-color:#1D4ED8;border-radius:50%;animation:tlsp .8s linear infinite}@keyframes tlsp{to{transform:rotate(1turn)}}
.tl-list>div{display:flex;align-items:center;border-bottom:1px solid #ECEEF2}.tl-list button{border:0;background:none;font:inherit;cursor:pointer;min-height:60px}.tl-list .nm{flex:1;min-width:0;text-align:left;padding:8px 0}.tl-list .nm b{display:block;font-size:var(--f3);font-weight:var(--w2)}.tl-list .nm small{font-size:var(--f4);color:#667085}.tl-list .no{flex:none;padding:0 4px 0 14px;font-size:var(--f4);color:#667085}
.tl-done{background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 2px 10px rgba(20,40,90,.06);margin-bottom:8px}.tl-done>.tl-btn{width:calc(100% - 24px);margin:12px}.tl-dc{display:grid;grid-template-columns:132px minmax(0,1fr);min-height:148px}.tl-mini{display:block;width:132px;height:100%;min-height:148px;background:#dbe4f3 center/cover;position:relative;object-fit:cover}.tl-mini svg{position:absolute;inset:0;width:100%;height:100%}.tl-dc .tx{display:flex;flex-direction:column;justify-content:center;gap:4px;padding:16px 12px 16px 18px;min-width:0}.tl-dc .bd{color:#D94800;font-size:var(--f4);font-weight:var(--w1)}.tl-dc b{font-size:var(--f3);font-weight:var(--w2);word-break:keep-all}.tl-dc small{font-size:var(--f4);line-height:1.4;color:#667085}
.v3-row i.tl-go{color:#1D4ED8;font-weight:var(--w2)}
.tl-story{color:#12151F;word-break:keep-all;position:relative;margin:calc(-1*var(--tl-t,0px)) calc(-1*var(--tl-x,0px)) 0}
.tl-hd{position:absolute;left:18px;right:18px;z-index:4;padding-top:6px;pointer-events:none}.tl-hd.flat{position:static;padding:6px 18px 14px}.tl-hd h1{margin:0;font-size:var(--f1);line-height:32px;font-weight:var(--w1)}.tl-hd p{margin:2px 0 0;font-size:var(--f4);line-height:20px;font-weight:var(--w2);color:#2A2F3D}.tl-back{pointer-events:auto;min-height:36px;margin-left:-8px;padding:0 10px 0 8px;border:0;background:none;color:#1D4ED8;font:inherit;font-size:var(--f4);font-weight:var(--w2);cursor:pointer;display:block}
.tl-map{position:relative;overflow:hidden;background:#C9DDF2;height:620px}.tl-pic{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.tl-base,.tl-gl,.tl-ol{position:absolute;inset:0;width:100%;height:100%}.tl-gl{opacity:0;transition:opacity .4s}.tl-gl.on{opacity:1}.tl-ol path{fill:#EEF0F2;stroke:#C3CBD8;stroke-width:1}.tl-ol path.n{fill:#E4E8ED;stroke:none}
.tl-in{position:absolute;left:0;top:0;width:390px;height:620px;transform-origin:0 0}.tl-in>svg{position:absolute;left:0;top:0;display:block}.tl-scrim{position:absolute;left:0;top:0;width:390px;height:176px;background:linear-gradient(#fff 0,rgba(255,255,255,.88) 46%,rgba(255,255,255,0) 100%)}.tl-n{font-size:var(--f5);font-weight:var(--w1);fill:#12151F}
.tl-map .maplibregl-ctrl-bottom-right,.tl-map .maplibregl-ctrl-bottom-left{bottom:22px;max-width:calc(64% - 8px)}
.tl-pol{position:absolute;width:70px;height:70px;border-radius:11px;background:#fff;box-shadow:0 5px 14px rgba(18,21,31,.32)}.tl-pol i{position:absolute;width:10px;height:10px;border-radius:2px;background:#fff;transform:rotate(45deg)}.tl-pol img{position:absolute;left:4px;top:4px;width:62px;height:45px;border-radius:8px;object-fit:cover;background:#E9ECF2}.tl-pol span{position:absolute;left:0;top:49px;width:70px;font-size:var(--f5);line-height:20px;font-weight:var(--w2);text-align:center;white-space:nowrap;overflow:hidden}
.tl-tag{position:absolute;height:24px;padding:0 9px;box-sizing:border-box;border-radius:12px;background:#fff;box-shadow:0 3px 8px rgba(18,21,31,.26);font-size:var(--f5);line-height:24px;font-weight:var(--w2);white-space:nowrap}
.tl-mong{position:absolute;top:478px;width:92px;height:92px;filter:drop-shadow(0 4px 6px rgba(18,21,31,.3))}.tl-mong.r{left:283px}.tl-mong.l{left:29px}
.tl-play{position:absolute;top:546px;width:126px;height:44px;border:0;border-radius:22px;background:#fff;box-shadow:0 5px 14px rgba(18,21,31,.3);color:#1D4ED8;display:flex;align-items:center;justify-content:center;gap:7px;font:inherit;font-size:var(--f4);font-weight:var(--w1);cursor:pointer;z-index:2}.tl-play.r{left:250px}.tl-play.l{left:14px}
.tl-cap{position:absolute;left:18px;top:112px;height:34px;padding:0 14px;border-radius:17px;background:rgba(18,21,31,.82);color:#fff;font-size:var(--f4);line-height:34px;font-weight:var(--w2);white-space:nowrap;opacity:0;pointer-events:none;z-index:4}
.tl-sheet{position:relative;z-index:3;margin-top:-22px;padding:24px 18px 34px;border-radius:22px 22px 0 0;background:#fff}.tl-hd.flat+.tl-sheet{margin-top:0}.tl-sheet h2,.tl-share h2{margin:0;font-size:var(--f2);line-height:27px;font-weight:var(--w1);text-wrap:balance}.tl-sheet .s{margin:4px 0 0;font-size:var(--f4);line-height:21px;color:#5E6577}.tl-sheet ol{list-style:none;margin:26px 0 0;padding:0}
.tl-sheet li{position:relative;display:grid;grid-template-columns:60px minmax(0,1fr);column-gap:16px}.tl-dh{padding-bottom:12px}.tl-dh h3{grid-column:2;margin:0;display:flex;align-items:baseline;gap:8px;font-size:var(--f2);line-height:27px;font-weight:var(--w1)}.tl-dh h3 span{font-size:var(--f4);font-weight:var(--w3);color:#5E6577}
.tl-dh:not(.first)::before,.tl-nt::before{content:"";position:absolute;left:27.5px;top:0;bottom:0;width:5px;background:radial-gradient(circle at 2.5px 2.5px,#98A0B5 2.2px,rgba(152,160,181,0) 2.5px) 0 0/5px 12px}
.tl-st{padding-bottom:26px}.tl-st::before{content:"";position:absolute;left:27.5px;top:30px;bottom:0;width:5px;background:var(--c)}.tl-st.last{padding-bottom:0}.tl-st.last::before{display:none}
.tl-tm{position:relative;z-index:1;width:60px;height:60px;box-sizing:border-box;border:3px solid var(--c);border-radius:30px;background:#fff;display:flex;align-items:center;justify-content:center}.tl-tm::after{content:"";position:absolute;inset:2px;border:1px dashed var(--c);border-radius:25px;opacity:.55}.tl-tm b{font-size:var(--f4);line-height:20px;font-weight:var(--w1);font-variant-numeric:tabular-nums}
.tl-st .tx{display:flex;flex-direction:column;gap:8px;padding-top:17px;min-width:0}.tl-st .nm{display:flex;align-items:flex-start;gap:4px}.tl-st .nm b{flex:1;min-width:0;font-size:var(--f3);line-height:26px;font-weight:var(--w2)}.tl-pen{flex:none;width:44px;height:44px;margin:-9px -13px -9px 0;border:0;background:none;color:#667085;display:grid;place-items:center;cursor:pointer}.tl-st p{margin:0;font-size:var(--f3);line-height:24px;color:#2A2F3D;text-wrap:pretty;overflow-wrap:anywhere}
.tl-phs{display:grid;gap:8px}.tl-phs.n2{grid-template-columns:repeat(2,minmax(0,1fr))}.tl-phs.n3{grid-template-columns:repeat(3,minmax(0,1fr))}.tl-phs img{width:100%;height:188px;border-radius:16px;object-fit:cover;display:block;background:#E9ECF2}.tl-phs.n2 img{height:137px}.tl-phs.n3 img{height:96px;border-radius:12px}
.tl-add{align-self:flex-start;display:inline-flex;align-items:center;gap:6px;height:44px;padding:0 16px 0 12px;border:1px dashed #9DB4F0;border-radius:14px;background:#F3F6FF;color:#1D4ED8;font:inherit;font-size:var(--f4);font-weight:var(--w2);cursor:pointer}
.tl-nt{padding-bottom:22px;align-items:center}.tl-nt .mo{position:relative;z-index:1;justify-self:center;width:36px;height:36px;border-radius:18px;background:#12151F;color:#FFE14D;display:grid;place-items:center}.tl-nt b{font-size:var(--f4);font-weight:var(--w2);color:#2A2F3D}
.tl-share{margin:18px;display:flex;flex-direction:column;gap:10px;padding:20px;border-radius:22px;background:#fff;box-shadow:0 2px 10px rgba(20,40,90,.06)}.tl-share p{margin:-6px 0 6px;font-size:var(--f4);line-height:21px;color:#5E6577}
.tl-wait{display:flex;align-items:center;justify-content:center;gap:8px;min-height:52px;border-radius:16px;background:#F1F3F7;color:#667085;font-size:var(--f3);font-weight:var(--w2)}.tl-wait em{font-style:normal;font-size:var(--f5);padding:3px 9px;border-radius:11px;background:#fff;color:#475467}
.tl-ed{display:flex;flex-direction:column;gap:14px;margin:14px 0 18px}.tl-ed label span{display:block;font-size:var(--f4);color:#5E6577;margin-bottom:6px}.tl-ed input{width:100%;box-sizing:border-box;height:48px;padding:0 14px;border:1.5px solid #E2E6EE;border-radius:12px;background:#fff;color:#12151F;font:inherit;font-size:var(--f3)}.tl-ed input[type=time]{width:150px}.modal .tl-link.mid{margin:8px auto 0}
.tl-demo{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 8px 6px 18px;background:#12151F;color:#fff;font-size:var(--f4)}.tl-demo button{min-height:44px;padding:0 12px;border:0;background:none;color:#FFE14D;font:inherit;font-size:var(--f4);font-weight:var(--w2);cursor:pointer}.tl-demo.in{border-radius:14px;margin:0 0 12px}.tl-cr{margin:14px 18px 0;font-size:var(--f5);line-height:1.5;color:#667085;overflow-wrap:anywhere}
.tl-story button:focus-visible,.tl-now button:focus-visible,.tl-done button:focus-visible,.tl-list button:focus-visible,.tl-demo button:focus-visible{outline:3px solid #12151F;outline-offset:2px}
@media (prefers-reduced-motion:reduce){.tl-spin::after{animation-duration:2.4s}.tl-gl{transition:none}}`;
document.head.appendChild(css);
window.KLTrip = { mine: (h, W) => { const o = mine(h, W); return TLG.demo ? '<div class="tl-demo in"><span>체험 화면이에요. 저장되지 않아요</span><button type="button" data-act="tlQuit">끝내기</button></div>' + o : o; }, story, visits, jeju, merc, labels };
if (TLG.demo) { const t0 = Date.now(), t = setInterval(() => { if ((pin && T && S.lang) || Date.now() - t0 > 9000) { clearInterval(t); try { demo(); } catch (e) { console.error(e); } } }, 60); }
})();
