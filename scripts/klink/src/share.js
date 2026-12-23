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
const Share = {
  url: id => 'https://www.aroundtool.com/klink/?trip=' + id,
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
/* ---------- 일정 이미지로 저장 (2026-12-05): 일정 텍스트와 같은 내용을 1080px 그림 한 장으로 ---------- */
Share.image = async function () {
  const P = S.plan; if (!P) return;
  const W = 1080, pad = 64, FF = '"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",system-ui,sans-serif';
  const ds = P.days, blocks = [];
  ds.forEach((d, i) => { const rows = []; let prev = null;
    scheduleDay(P, i).rows.forEach(o => { if (['start', 'end'].includes(o.e.k)) return; const lb = slotLbl(o, prev); prev = o; rows.push([lb || '', entryName(o)]); });
    blocks.push({ h: `${T.day(i + 1)} · ${F.date(d.date, true)} · ${rn(d.r)}`, rows, c: LINE[i % LINE.length] }); });
  const stays = [...new Set(ds.map(d => d.r))].map(r => `${rn(r)} · ${sn(P.stays[r])}`);
  const c = document.createElement('canvas'), x = c.getContext('2d');
  const wrap = (txt, maxW, font) => { x.font = font; const out = []; let line = ''; for (const ch of String(txt)) { if (x.measureText(line + ch).width > maxW && line) { out.push(line); line = ch; } else line += ch; } if (line) out.push(line); return out; };
  // 높이 계산
  let H = pad + 70 + 50 + 30;
  const laid = blocks.map(b => { const rs = b.rows.map(([lb, nm]) => ({ lb, ls: wrap(nm, W - pad * 2 - 190, `500 34px ${FF}`) })); const h = 90 + rs.reduce((a, r) => a + r.ls.length * 46 + 14, 0) + 20; H += h; return { b, rs, h }; });
  H += 40 + stays.length * 44 + 90;
  const dpr = 1; c.width = W * dpr; c.height = H * dpr;
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, W, H);
  let y = pad;
  x.fillStyle = '#111827'; x.font = `800 56px ${FF}`; x.fillText(T.planTitle || 'My plan', pad, y + 50); y += 80;
  x.fillStyle = '#6b7280'; x.font = `500 32px ${FF}`; x.fillText(`${F.date(ds[0].date)} – ${F.date(ds[ds.length - 1].date)} · ${F.nights(ds.length)}`, pad, y + 30); y += 70;
  for (const { b, rs, h } of laid) {
    x.fillStyle = b.c; x.fillRect(pad, y + 8, 10, h - 40);
    x.fillStyle = '#111827'; x.font = `800 38px ${FF}`; x.fillText(b.h, pad + 32, y + 44); let yy = y + 96;
    for (const r of rs) { x.fillStyle = '#d32f2f'; x.font = `700 28px ${FF}`; x.fillText(r.lb, pad + 32, yy); x.fillStyle = '#1f2937'; x.font = `500 34px ${FF}`; r.ls.forEach((l, k) => x.fillText(l, pad + 190, yy + k * 46)); yy += r.ls.length * 46 + 14; }
    y += h;
  }
  x.fillStyle = '#111827'; x.font = `700 32px ${FF}`; x.fillText(T.staysTitle, pad, y + 30); y += 50;
  x.fillStyle = '#374151'; x.font = `500 30px ${FF}`; for (const st of stays) { x.fillText(st, pad, y + 30); y += 44; }
  x.fillStyle = '#2443E8'; x.font = `700 30px ${FF}`; x.fillText('aroundtool.com/klink', pad, H - pad + 10);
  const blob = await new Promise(r => c.toBlob(r, 'image/png'));
  const name = `k-link-plan-${ds[0].date}.png`, file = new File([blob], name, { type: 'image/png' });
  track('klink_plan_image');
  try { if (navigator.canShare && navigator.canShare({ files: [file] }) && !isDesk()) { await navigator.share({ files: [file], title: 'K링크 일정' }); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  toast(shT().imgDone);
};
ACT.planImage = () => Share.image().catch(e => { console.error(e); toast(shT().fail); });
