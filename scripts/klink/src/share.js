'use strict';
/* ---------- 일정 저장·공유 (백엔드 1차, 2026-12-04) ----------
   공유 링크 형식(바꾸지 않음): https://www.aroundtool.com/klink/?trip=<8자리>
   서버: Cloudflare Workers(aroundtool-api) → Supabase trips 표. 화면은 이 API만 부른다. */
const SHARE_API = 'https://aroundtool-api.aroundtool.workers.dev';
const SH_TXT = {
  ko: { img: '일정 이미지로 저장', imgDone: '일정 이미지를 저장했어요', btn: '일정 저장·공유', busy: '링크 만드는 중…', title: '일정 링크가 만들어졌어요', sub: '이 링크로 언제든 다시 열 수 있어요. 친구에게 보내면 같은 일정을 볼 수 있어요.', copy: '링크 복사', share: '공유하기', copied: '링크를 복사했어요', fail: '링크를 만들지 못했어요. 잠시 뒤 다시 눌러 주세요.', many: '오늘 만든 링크가 너무 많아요. 내일 다시 시도해 주세요.', loading: '공유받은 일정을 불러오는 중…', loaded: '공유받은 일정을 불러왔어요', missing: '일정을 찾을 수 없어요. 링크가 맞는지 확인해 주세요.', note: '고쳐서 다시 저장하면 새 링크가 생겨요(원래 링크는 그대로).' },
  en: { img: 'Save plan as image', imgDone: 'Plan image saved', btn: 'Save & share plan', busy: 'Creating link…', title: 'Your plan link is ready', sub: 'Open it again any time, or send it to friends to show the same plan.', copy: 'Copy link', share: 'Share', copied: 'Link copied', fail: "Couldn't create the link. Please try again shortly.", many: 'Too many links today. Please try again tomorrow.', loading: 'Loading shared plan…', loaded: 'Shared plan loaded', missing: 'Plan not found. Please check the link.', note: 'Editing and saving again makes a new link (the original stays).' },
  zh: { img: '保存行程图片', imgDone: '已保存行程图片', btn: '保存并分享行程', busy: '正在生成链接…', title: '行程链接已生成', sub: '随时可用此链接重新打开，也可发给朋友查看同一行程。', copy: '复制链接', share: '分享', copied: '已复制链接', fail: '无法生成链接，请稍后再试。', many: '今天生成的链接太多，请明天再试。', loading: '正在加载分享的行程…', loaded: '已加载分享的行程', missing: '找不到行程，请确认链接。', note: '修改后再次保存会生成新链接（原链接不变）。' },
  ja: { img: '日程を画像で保存', imgDone: '日程の画像を保存しました', btn: '日程を保存・共有', busy: 'リンクを作成中…', title: '日程リンクができました', sub: 'このリンクでいつでも開き直せます。友だちに送ると同じ日程を見られます。', copy: 'リンクをコピー', share: '共有', copied: 'リンクをコピーしました', fail: 'リンクを作成できませんでした。少し後でもう一度お試しください。', many: '今日作成したリンクが多すぎます。明日もう一度お試しください。', loading: '共有された日程を読み込み中…', loaded: '共有された日程を読み込みました', missing: '日程が見つかりません。リンクを確認してください。', note: '編集して保存し直すと新しいリンクになります（元のリンクはそのまま）。' }
};
const shT = () => SH_TXT[S.lang] || SH_TXT.en;
/* 2026-12-27 R29: 카톡에 지역 이름·사진이 보이게 여는 쪽(/klink/s/<지역>.html)을 거친다. 예전 링크(/klink/?trip=)도 그대로 열린다 */
const shBase = () => { const p = S.plan && S.plan.days.flatMap(d => d.stops).find(x => x.id && PBY[x.id]), r = p && PBY[p.id].r; return 'https://www.aroundtool.com/klink/' + (S.lang === 'ko' && r && (GEO.sh || []).includes(r) ? 's/' + r + '.html' : ''); };
const Share = {
  url: id => shBase() + '?trip=' + id,
  snapshot() {
    const snap = { v: 1, lang: S.lang, trip: S.trip, saved: S.saved, order: S.order, stayOv: S.stayOv, course: S.course || null };
    { const my = {}; [...S.saved, ...(S.plan ? S.plan.days.flatMap(d => d.stops.map(s => s.id)) : [])].forEach(id => { if (id && S.my && S.my[id]) my[id] = S.my[id]; }); if (Object.keys(my).length) snap.my = my; }
    try { if (S.plan && JSON.stringify(S.plan).length < 14000) snap.plan = S.plan; } catch (e) {}
    return snap;
  },
  button() { return S.plan ? `<div style="margin-top:14px"><button class="btn block soft" data-act="shareTrip">${ICONS.copy}${esc(shT().btn)}</button><button class="btn block ghost" style="margin-top:8px" data-act="planImage">${ICONS.cal || ''}${esc(shT().img)}</button><small style="display:block;margin-top:6px;color:#6b7280">${esc(shT().note)}</small></div>` : ''; },
  async create(btn) {
    const t = shT(), sig = JSON.stringify(Share.snapshot());
    if (Share._last && Share._last.sig === sig) { Share.show(Share._last.u); return; }   // 바뀐 게 없으면 같은 링크 다시 (M4, 2026-12-05)
    if (btn) { btn.disabled = true; btn.dataset.l = btn.innerHTML; btn.textContent = t.busy; }
    try {
      const r = await fetch(SHARE_API + '/trips', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Share.snapshot()) });
      if (r.status === 429) { toast(t.many); return; }
      const j = await r.json(); if (!r.ok || !j.id) throw new Error(j.error || r.status);
      track('klink_share_create', { places: S.saved.length });
      Share._last = { sig, u: Share.url(j.id) }; Share.show(Share._last.u);
    } catch (e) { console.error(e); toast(t.fail); }
    finally { if (btn) { btn.disabled = false; if (btn.dataset.l) btn.innerHTML = btn.dataset.l; } }
  },
  show(u) {
    const t = shT();
    openModal(`<h3>${esc(t.title)}</h3><p style="margin:8px 0 12px;color:#4b5563">${esc(t.sub)}</p>
      <input class="txtin" id="sh-url" readonly value="${esc(u)}" style="width:100%;font-size:var(--f3)" onclick="this.select()">
      ${navigator.share && !isDesk() ? `<div class="row" style="gap:8px;margin-top:12px"><button class="btn grow" id="sh-share">${ICONS.chat || ''}${esc(t.share)}</button><button class="btn grow soft" id="sh-copy">${esc(t.copy)}</button></div>` : `<div class="row" style="gap:8px;margin-top:12px"><button class="btn grow ink" id="sh-copy">${esc(t.copy)}</button>${navigator.share ? `<button class="btn grow soft" id="sh-share">${esc(t.share)}</button>` : ''}</div>`}
      <button class="btn block ghost" style="margin-top:8px" data-close>${esc(T.close)}</button>`, m => {
      $('#sh-copy', m).onclick = async () => { try { await navigator.clipboard.writeText(u); toast(t.copied); } catch (e) { const i = $('#sh-url', m); i.select(); } track('klink_share_copy'); };
      const s = $('#sh-share', m); if (s) s.onclick = async () => { try { await navigator.share({ title: 'K링크 여행 일정', url: u }); track('klink_share_native'); } catch (e) {} };
      if (s && !isDesk()) setTimeout(() => { navigator.share({ title: 'K링크 여행 일정', url: u }).then(() => track('klink_share_native', { auto: 1 })).catch(() => {}); }, 60);   // 휴대폰: 공유창 바로 열기(안 되면 버튼으로)
    });
  },
  async boot() {
    let id = null; try { id = new URLSearchParams(location.search).get('trip'); } catch (e) {}
    if (!id || !/^[A-Za-z0-9]{8}$/.test(id)) return;
    const t0 = shT(); toast(t0.loading);
    try {
      const r = await fetch(SHARE_API + '/trips/' + id);
      if (!r.ok) { toast(shT().missing); track('klink_share_missing'); return; }
      const d = (await r.json()).data || {};
      if (d.lang && I18N[d.lang]) setLang(d.lang);
      if (d.trip) S.trip = Object.assign(DEFAULT().trip, d.trip);
      if (d.my && typeof d.my === 'object') { S.my = Object.assign({}, S.my, d.my); myReg(d.my); }
      S.saved = (d.saved || []).filter(x => PBY[x]); S.order = (d.order || []).filter(x => PBY[x]);
      S.stayOv = d.stayOv || {}; S.course = d.course || null; S.seenIntro = true;
      const rs = S.saved.map(x => PBY[x].r); if (rs.length) { S.ui.r = rs[0]; S.ui.lvl = 'region'; S.ui.scope = isOv(rs[0]) ? 'ov' : 'kr'; }
      S.plan = d.plan && d.plan.sig === planSig() ? d.plan : (S.saved.length ? generatePlan() : null);
      S.ui.day = 0; S.ui.tab = S.plan ? 'plan' : 'saved';
      $$('.intro, .k-intro').forEach(x => x.remove());
      renderAll(); persist(); toast(shT().loaded); track('klink_share_open', { places: S.saved.length });
    } catch (e) { console.error(e); toast(shT().missing); }
  }
};
ACT.shareTrip = (v, el) => Share.create(el);
/* ---------- 여행 한 장으로 저장 (2026-12-05 글자 그림 → 2026-12-25 K68 사진 담긴 한 장) ----------
   '그대로 가도 되는 일정'은 날짜를 정했고, 모든 장소를 확인했고, 쉬는 날·시간 문제가 없을 때만 적는다. */
const OP_T = {
  ko: { go: '그대로 가도 되는 일정', trip: '여행 일정', all: n => `${n}곳 모두 확인`, some: (a, n) => `${n}곳 중 ${a}곳 확인`, chk: '시간·요금 확인 필요', ppl: n => `${n}명`, may: '시간은 바뀔 수 있어요', ph: '사진' },
  en: { go: 'Ready to go as planned', trip: 'Trip plan', all: n => `All ${n} checked`, some: (a, n) => `${a} of ${n} checked`, chk: 'Check hours and fees', ppl: n => `${n} traveler${n > 1 ? 's' : ''}`, may: 'Hours may change', ph: 'Photos' },
  zh: { go: '可直接出发的行程', trip: '旅行行程', all: n => `${n} 处均已确认`, some: (a, n) => `${n} 处中已确认 ${a} 处`, chk: '请确认时间·门票', ppl: n => `${n} 人`, may: '时间可能变动', ph: '照片' },
  ja: { go: 'そのまま行ける日程', trip: '旅の日程', all: n => `${n}か所すべて確認済み`, some: (a, n) => `${n}か所中${a}か所を確認`, chk: '時間・料金は要確認', ppl: n => `${n}人`, may: '時間は変わることがあります', ph: '写真' }
};
Share.image = async function () {
  const P = S.plan; if (!P) return;
  const t = OP_T[S.lang] || OP_T.en, nd = noDate(S.trip), ds = P.days, W = 1080, M = 44, IN = 52, L = M + IN, RW = W - (M + IN) * 2;
  const FF = getComputedStyle(document.body).fontFamily || 'sans-serif', font = (w, s) => `${w} ${s}px ${FF}`;
  await Promise.race([loadSpots([...new Set(ds.map(d => d.r))]), new Promise(r => setTimeout(r, 2000))]);
  const BAD = ['closed', 'season', 'shut', 'late', 'depLate'], ids = []; let bad = P.unsched.some(u => PBY[u.id]);
  const days = ds.map((d, i) => { let prev = null; return { d, rows: scheduleDay(P, i).rows.filter(o => !['start', 'end'].includes(o.e.k)).map(o => {
    const lb = slotLbl(o, prev), id = o.e.id && PBY[o.e.id] ? o.e.id : null, ph = id && (spotOf(id).s || {}).photo; prev = o;
    const w = (o.flags || []).find(f => BAD.includes(f[0])); if (w) bad = true; if (id) ids.push(id);
    return { lb, id, ph, nm: entryName(o), ok: !!id && okNow(id), w: w ? flagPill(w).replace(/<[^>]+>/g, '') : '' }; }) }; });
  const uniq = [...new Set(ids)], okN = uniq.filter(okNow).length, all = uniq.length > 0 && okN === uniq.length, R = [...new Set(ds.map(d => d.r))];
  const main = days.flatMap(x => x.rows).filter(x => x.ph && !['food', 'cafe', 'shop'].includes(PBY[x.id].c)).map(x => x.ph)[0];
  const cover = R.map(regionCover).find(Boolean), hero = cover && uniq.some(id => ((spotOf(id).s || {}).photo || {}).src === cover.src) ? cover : main || cover || null;
  const IM = {}, load = src => IM[src] = IM[src] || new Promise(r => { if (!/^\//.test(src)) return r(null); const m = new Image(); m.onload = () => r(m); m.onerror = () => r(null); m.src = src; setTimeout(() => r(null), 3000); });
  const phs = [hero, ...days.flatMap(x => x.rows.map(y => y.ph))].filter(Boolean), got = {};
  await Promise.all([...new Set(phs.map(p => p.src))].map(async s => { got[s] = await load(s); }));
  const cred = [...new Set(phs.filter(p => got[p.src]).map(p => [credTr(p.by), credTr(p.lic)].filter(Boolean).join(' ')))];
  const c = document.createElement('canvas'), x = c.getContext('2d');
  const wrap = (txt, maxW, f) => { x.font = f; const out = []; let line = ''; for (const w of String(txt).match(/\S+\s*|\s+/g) || []) { if (line && x.measureText((line + w).trimEnd()).width > maxW) { out.push(line.trimEnd()); line = ''; } if (x.measureText(w.trimEnd()).width > maxW) { for (const ch of w) { if (x.measureText(line + ch).width > maxW && line) { out.push(line); line = ch; } else line += ch; } } else line += w; } if (line.trim()) out.push(line.trimEnd()); return out; };
  const PH = 168, TX = L + PH + 36, TW = W - M - IN - TX, HH = 640, BH = 128, head = `${R.map(rn).join('·')} ${F.nights ? F.nights(ds.length) : nn(ds.length)}`;
  const hl = wrap(head, RW, font(800, 84)), stays = R.filter(r => P.stays[r]).map(r => `${rn(r)} · ${sn(P.stays[r])}`);
  const foot = [...stays.map(s => [`${T.staysTitle} · ${s}`, '#0D1B3E', 600]), ...wrap([t.may, cred.length ? `${t.ph} ${cred.join(', ')}` : ''].filter(Boolean).join(' · '), RW, font(400, 28)).map(s => [s, '#5B6577', 400]), ['aroundtool.com/klink', '#1D4ED8', 800]];
  days.forEach(D => { D.h = 104; D.rows.forEach(r => { if (r.id) { r.ls = wrap(r.nm, TW, font(800, 46)); r.h = Math.max(PH, r.ls.length * 58 + 56) + 40; } else { r.ls = wrap(r.w ? `${r.nm} · ${r.w}` : r.nm, RW - 190, font(600, 36)); r.h = r.ls.length * 48 + 26; } D.h += r.h; }); D.h += 32; });
  const FH = foot.length * 44 + 68, H = M + HH + BH + days.reduce((a, D) => a + D.h, 0) + FH + M, k = Math.min(1, 15000 / H);
  c.width = Math.round(W * k); c.height = Math.round(H * k); x.scale(k, k); x.textBaseline = 'alphabetic';
  const rr = (a, b, w, h, r) => { x.beginPath(); x.moveTo(a + r, b); x.arcTo(a + w, b, a + w, b + h, r); x.arcTo(a + w, b + h, a, b + h, r); x.arcTo(a, b + h, a, b, r); x.arcTo(a, b, a + w, b, r); x.closePath(); };
  const cov = (m, a, b, w, h) => { const s = Math.max(w / m.naturalWidth, h / m.naturalHeight), sw = w / s, sh = h / s; x.drawImage(m, (m.naturalWidth - sw) / 2, (m.naturalHeight - sh) / 2, sw, sh, a, b, w, h); };
  const put = (s, a, b, f, col, al) => { x.font = f; x.fillStyle = col; x.textAlign = al || 'left'; x.fillText(s, a, b); x.textAlign = 'left'; };
  const tick = (a, b, s, col) => { x.strokeStyle = col; x.lineWidth = s / 6; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(a, b - s * .38); x.lineTo(a + s * .32, b - s * .06); x.lineTo(a + s * .9, b - s * .74); x.stroke(); };
  x.fillStyle = '#0D1B3E'; x.fillRect(0, 0, W, H);
  x.save(); rr(M, M, W - M * 2, H - M * 2, 56); x.clip(); x.fillStyle = '#fff'; x.fillRect(M, M, W - M * 2, H - M * 2);
  x.fillStyle = '#1D4ED8'; x.fillRect(M, M, W - M * 2, HH); if (hero && got[hero.src]) cov(got[hero.src], M, M, W - M * 2, HH);
  const g = x.createLinearGradient(0, M + HH * .25, 0, M + HH); g.addColorStop(0, 'rgba(13,27,62,0)'); g.addColorStop(1, 'rgba(13,27,62,.88)'); x.fillStyle = g; x.fillRect(M, M, W - M * 2, HH);
  const meta = [nd ? '' : `${F.date(ds[0].date)}${ds.length > 1 ? ` – ${F.date(ds[ds.length - 1].date)}` : ''}`, S.trip.people ? t.ppl(S.trip.people) : ''].filter(Boolean).join(' · ');
  put(meta, L, M + HH - 48, font(600, 40), '#fff'); hl.forEach((s, i) => put(s, L, M + HH - 116 - (hl.length - 1 - i) * 98, font(800, 84), '#fff'));
  let y = M + HH; x.fillStyle = '#1D4ED8'; x.fillRect(M, y, W - M * 2, BH);
  put(all && !bad && !nd ? t.go : t.trip, L, y + 79, font(800, 42), '#fff');
  if (okN) { const s = all ? t.all(okN) : t.some(okN, uniq.length); put(s, W - L, y + 77, font(600, 36), '#fff', 'right'); x.font = font(600, 36); tick(W - L - x.measureText(s).width - 44, y + 77, 32, '#fff'); }
  y += BH;
  days.forEach((D, i) => {
    if (i) { x.strokeStyle = '#C9D6FB'; x.lineWidth = 4; x.setLineDash([16, 12]); x.beginPath(); x.moveTo(M, y); x.lineTo(W - M, y); x.stroke(); x.setLineDash([]); }
    put([T.day(i + 1), nd ? '' : F.date(D.d.date, true), R.length > 1 ? rn(D.d.r) : ''].filter(Boolean).join(' · '), L, y + 74, font(800, 42), '#D94800'); y += 104;
    D.rows.forEach(r => {
      if (!r.id) { put(r.lb, L, y + 42, font(600, 34), '#5B6577'); r.ls.forEach((s, q) => put(s, L + 190, y + 42 + q * 48, font(600, 36), '#5B6577')); y += r.h; return; }
      const h0 = r.h - 40, py = y + 10 + (h0 - PH) / 2, m = r.ph && got[r.ph.src]; x.save(); rr(L, py, PH, PH, 32); x.clip(); x.fillStyle = '#EAF0FF'; x.fillRect(L, py, PH, PH);
      if (m) cov(m, L, py, PH, PH); else { const w = wrap(T.cats[PBY[r.id].c], PH - 24, font(800, 34)); w.forEach((s, q) => put(s, L + PH / 2, py + PH / 2 + 12 + (q - (w.length - 1) / 2) * 42, font(800, 34), '#1D4ED8', 'center')); } x.restore();
      const th = r.ls.length * 58 + 56; let ty = y + 10 + (h0 - th) / 2; r.ls.forEach((s, q) => put(s, TX, ty + 46 + q * 58, font(800, 46), '#0D1B3E')); ty += r.ls.length * 58 + 42;
      let tx = TX; if (r.lb) { put(r.lb, tx, ty, font(600, 36), '#5B6577'); x.font = font(600, 36); tx += x.measureText(r.lb).width + 22; }
      if (r.w) put(r.w, tx, ty, font(600, 36), '#D94800'); else if (r.ok) { tick(tx, ty, 30, '#1D4ED8'); put(okTxt(r.id), tx + 40, ty, font(600, 36), '#1D4ED8'); } else put(t.chk, tx, ty, font(600, 36), '#5B6577');
      y += r.h; });
    y += 32; });
  x.fillStyle = '#F3F5FA'; x.fillRect(M, y, W - M * 2, H - M - y); foot.forEach(([s, col, w], i) => put(s, L, y + 62 + i * 44, font(w, 28), col)); x.restore();
  const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .92)); if (!blob) throw new Error('image');
  const name = `k-link-trip-${nd ? R[0] : ds[0].date}.jpg`, file = new File([blob], name, { type: 'image/jpeg' });
  track('klink_plan_image');
  try { if (navigator.canShare && navigator.canShare({ files: [file] }) && !isDesk()) { await navigator.share({ files: [file], title: 'K링크 일정' }); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  toast(shT().imgDone);
};
ACT.planImage = () => Share.image().catch(e => { console.error(e); toast(shT().fail); });
