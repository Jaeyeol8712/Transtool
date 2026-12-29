'use strict';
/* 2026-12-29 대표 '심플하게 할 수 있는 건 최대한 심플하게, 이용자가 보고 한 번에 이해할 수 있게'.
   기능은 하나도 빼지 않는다. 자주 쓰는 것만 펼쳐 두고, 두 번 나오는 것은 합치고, 나머지는 '이름 + 지금 값' 한 줄로 접는다.
   줄 모양은 모든 화면이 같다(.lk-list): 다른 곳으로 가는 줄은 파란 동그라미 화살표, 펼쳐지는 줄은 연파랑 동그라미 화살표.
   일정 화면은 look.js, 나머지 화면은 여기서 원래 화면이 만든 것을 옮긴다(글자는 네 나라 말 그대로). */
const SM_T = {
  ko: { zone: '구역', more: n => ` 외 ${n}`, file: '여행 파일 저장·열기', use: (a, b) => `떠몽이 ${a} · 여행 ${b}`, svc: '국내·해외 서비스 중', rel: '관련 글', guide: '여행 가이드', n: n => `${n}개`, card: '카드 문자로 넣기', spc: '추천 특산물' },
  en: { zone: 'Areas', more: n => ` +${n}`, file: 'Save or open a trip file', rel: 'Related guides', guide: 'Travel guides', n: n => `${n}`, card: 'Add from a card text' },
  zh: { zone: '区域', more: n => ` 等${n + 1}个`, file: '保存或打开行程文件', rel: '相关文章', guide: '旅行指南', n: n => `${n}个`, card: '用刷卡短信添加', spc: '推荐特产' },
  ja: { zone: 'エリア', more: n => ` ほか${n}`, file: '旅行ファイルの保存・読み込み', rel: '関連記事', guide: '旅行ガイド', n: n => `${n}件`, card: 'カードの通知文から入れる', spc: 'おすすめ特産品' } };
const smT = () => SM_T[S.lang] || SM_T.en;
const smF = h => { const t = document.createElement('template'); t.innerHTML = h; return t.content; }, smH = f => { const d = document.createElement('div'); d.append(f); return d.innerHTML; };
const smList = () => { const d = document.createElement('div'); d.className = 'lk-list'; return d; };
/* 접는 줄. 다시 그려도 열어 둔 것은 열린 채로. 지역·장소마다 다른 줄은 이름 뒤에 ':지역'을 붙인다 */
const SM_O = {};
const smFold = (k, nm, val, ...L) => { const d = document.createElement('details'); d.className = 'sm-f'; d.dataset.k = k; if (SM_O[k]) d.open = true; d.innerHTML = `<summary><b>${esc(nm)}</b>${val ? `<em>${esc(val)}</em>` : ''}</summary><div class="in"></div>`; d.lastChild.append(...L.filter(Boolean)); return d; };
document.addEventListener('toggle', e => { const d = e.target; if (!d || !d.classList || !d.classList.contains('sm-f')) return; if (d.open && !SM_O[d.dataset.k]) track('klink_fold', { k: d.dataset.k.split(':')[0] }); SM_O[d.dataset.k] = d.open; }, true);
const smSec = e => { const s = e && e.previousElementSibling; return s && s.matches('.sec') ? s : null; };

/* ---------- 경비: 큰 단추 하나(경비 추가), 카드 문자는 추가 창 안으로, 면세 한도는 한 줄로 ---------- */
const smDf = df => { const b = df && df.querySelector('.b.ov em,.b em'); return b ? b.textContent.trim() : ''; };
{ const _b = budgetBox; budgetBox = function () {
    const h = _b.apply(this, arguments); if (!h) return h; const R = smF(h), q = s => R.querySelector(s), cb = q('.t7-cb'), df = q('.t7-df'), ac = q('.acts'); if (cb) cb.remove(); if (ac) ac.classList.add('sm-ac');
    if (df) { const L = smList(), nm = [...df.querySelector('h3').childNodes].filter(x => x.nodeType === 3).map(x => x.data.trim()).join(''); df.before(L); L.append(smFold('df', nm, smDf(df), df)); if (!DF_R) rateGet().then(() => { const e = document.querySelector('.sm-f[data-k=df]'), m = e && e.querySelector('summary em'); if (m) m.textContent = smDf(e); }).catch(() => {}); }
    return smH(R); };
  const _e = expModal; expModal = function (edit) { const r = _e.apply(this, arguments); if (edit) return r; const m = document.querySelector('.scrim .modal'), put = () => { const c = m && m.querySelector('.ex-cats'); if (!c || m.querySelector('.sm-card')) return; const b = document.createElement('button'); b.type = 'button'; b.className = 'sm-card'; b.innerHTML = `${I7.paste}<span>${esc(smT().card)}</span>`; b.onclick = () => { closeModal(); ACT.cardMsg(); }; const h2 = m.querySelector('h2'); if (h2) { const w = document.createElement('div'); w.className = 'sm-h'; h2.before(w); w.append(h2, b); } else c.before(b); };
    put(); if (m) new MutationObserver(put).observe(m, { childList: true }); return r; };
  /* 넣은 금액이 없으면 '모두 약 0원' 상자는 아직 뜻이 없다 */
  const _l = expListModal; expListModal = function () { const r = _l.apply(this, arguments), e = document.querySelector('.scrim .ex-settle'); if (e && !expList().some(x => x.amt)) e.remove(); return r; }; }

/* ---------- 준비물: 언제 할지는 왼쪽 작은 글자, 나머지는 한 묶음 줄로. 글자 크게·홈 화면에 추가는 마이 여행으로 ---------- */
{ const _p = panelPrep; panelPrep = function () {
    const R = smF(_p.apply(this, arguments)), q = s => R.querySelector(s), t = smT(), L = smList(); ['.k-bigrow', '.k-pwa'].forEach(s => { const e = q(s); if (e) e.remove(); });
    const ul = q('.k-chk-l.t7-go'); let was = 0; if (ul) ul.querySelectorAll('li.h').forEach(h => { const n = h.nextElementSibling, late = h.classList.contains('l'), b = h.querySelector('b'), sm = h.querySelector('small'); if (n && !(late && was)) { const s = document.createElement('span'); s.className = 'sm-due' + (late ? ' l' : ''); if (late && sm) b.textContent = sm.textContent; else if (sm) { sm.textContent = sm.textContent.replace(/\s*[(（][^)）]*[)）]/, ''); } s.append(b, ...(sm && !late ? [sm] : [])); n.prepend(s); n.classList.add('d'); } was = late; h.remove(); });
    R.querySelectorAll('.k-chk-u').forEach(e => { e.textContent = e.textContent.replace(/\s*›$/, ''); });
    R.querySelectorAll('.t7-two>.t7-row').forEach(e => L.append(e)); const two = q('.t7-two');
    const sp = q('.k-sp'); if (sp) { const s = smSec(sp), w = q('.k-sp-w'), nm = [...sp.querySelectorAll('li:not(.m)>span>i')].slice(0, 2).map(e => e.textContent.replace(/[(（].*?[)）]/g, '').trim()).join(', '); L.append(smFold('spc', t.spc || (s ? s.textContent.trim() : ''), nm, sp, w)); if (s) s.remove(); }
    const M = [...R.querySelectorAll('details.k-pmore')], g = M.find(e => /가이드/.test(e.firstElementChild.textContent)), c = M.find(e => e !== g), ti = q('.k-ptiles'), pr = q('.k-prows'), len = e => e ? e.querySelectorAll('a').length : 0;
    if (ti || c) { const s = ti && smSec(ti), n = len(ti) + len(c), mo = c && c.querySelector('div'); if (mo) mo.className = 'sm-links two'; L.append(smFold('calc', s ? s.textContent.trim() : '', t.n(n), ti, mo)); if (s) s.remove(); if (c) c.remove(); }
    if (pr || g) { const s = pr && smSec(pr), n = len(pr) + len(g), mo = g && g.querySelector('div'); if (mo) mo.className = 'sm-links'; if (n) L.append(smFold('guide', t.guide, t.n(n), pr, mo)); if (s) s.remove(); if (g) g.remove(); if (pr && !n) pr.remove(); }
    if (two) two.replaceWith(L); else R.append(L); if (!L.children.length) L.remove(); return smH(R); }; }

/* ---------- 마이 여행: 내 여행이 맨 위, 달력은 날짜가 있는 여행이 있을 때 펼치고, 나머지는 한 묶음 줄로 ---------- */
const smDated = () => { const ok = (t, s, p) => t && !noDate(t) && ((s || []).length || p); return ok(S.trip, S.saved, S.plan) || tripList().some(x => ok(x.trip, x.saved, x.plan)); };
{ const _m = panelMine; panelMine = function () {
    const h = _m.apply(this, arguments); if (!/class="v2-mine/.test(h)) return h; const R = smF(h), M = R.querySelector('.v2-mine'), q = s => R.querySelector(s), t = smT(), L = smList();
    const cal = q('.v3-cal'), ch = cal && cal.previousElementSibling; if (cal) { const nw = q('.v3-newtrip'), fl0 = q('.t4-fl'); if (smDated()) { if (nw) { (fl0 && fl0.previousElementSibling === nw ? fl0 : nw).after(ch, cal); } } else { const nm = ch.textContent.trim(); ch.remove(); L.append(smFold('cal', nm, '', cal)); } }
    const fl = q('.t4-fl'); if (fl) L.append(smFold('file', t.file, '', fl));
    R.querySelectorAll('.v3-use').forEach(e => { const nm = e.querySelector('h2'), sv = e.classList.contains('tl-svc'), v = [...e.querySelectorAll('.g>div>b')].map(x => x.textContent.trim()); nm.remove(); L.append(smFold(sv ? 'svc' : 'use', nm.textContent.trim(), sv ? t.svc : v.length > 1 && t.use ? t.use(v[0], v[1]) : '', e)); });
    R.querySelectorAll('.v3-tac').forEach(e => { const B = [...e.querySelectorAll('button.ghost')], ic = { v3TripPrep: I7.bag, v3TripCal: ICONS.cal, v3TripShare: sv('<path d="M12 15V4m0 0L8 8m4-4 4 4M6 12v7h12v-7"/>'), preGo: ICONS.check }; if (B.length < 3) return; const d = document.createElement('div'); d.className = 'sm-4'; e.classList.add('sm-1'); B.forEach(b => { b.className = ''; b.innerHTML = `<i>${ic[b.dataset.act] || ICONS.right}</i><span>${b.innerHTML.replace('떠나기 전', '떠나기&nbsp;전')}</span>`; d.append(b); }); e.append(d); });
    R.querySelectorAll('.v3-row i').forEach(e => { e.textContent = e.textContent.replace(/\s*›$/, ''); });
    const b = BIG_T[S.lang] || BIG_T.en; L.insertAdjacentHTML('beforeend', `<button type="button" class="k-bigrow" data-act="bigText" role="switch" aria-checked="${!!S.big}"><span class="tx"><b>${esc(b[0])}</b></span><span class="k-sw2 ${S.big ? 'on' : ''}"><i></i></span></button>`);
    const pw = pwaCard(); if (pw) { const p = PW(); if (PWA_EVT) L.insertAdjacentHTML('beforeend', `<button type="button" class="sm-r" data-act="pwaAdd"><b>${esc(p.t)}</b></button>`); else { const x = document.createElement('p'); x.className = 'sm-p'; x.textContent = p.ios; L.append(smFold('pwa', p.t, '', x)); } }
    const rs = q('.v2-reset'); if (rs) { rs.before(L); const k = rs.querySelector('button'); if (k) { k.classList.add('sm-del'); L.append(k); } rs.remove(); } else M.append(L);
    return smH(R); };
  window.addEventListener('beforeinstallprompt', () => { if (S.ui.tab === 'mine') setTimeout(renderPanel, 0); }); }

/* ---------- 테마: '확인 끝난 코스'는 따로 한 줄을 쓰지 않고 목록 제목 옆에 ---------- */
{ const _t = panelTheme; panelTheme = function () {
    const h = _t.apply(this, arguments).replace(/ ›<\/span><\/button>/g, '</span></button>'); if (!/class="eu-l ck-l"/.test(h)) return h; const R = smF(h), ck = R.querySelector('.ck-l'), h2 = R.querySelector('.v3-tiles') && R.querySelector('.v3-h2'); if (!h2) return h;
    const d = document.createElement('div'), n = (/\d+/.exec(ck.querySelector('.n').textContent) || [''])[0]; d.className = 'sm-h'; h2.before(d); ck.className = 'sm-pill'; ck.innerHTML = `${ICONS.check}<span>${esc(ckT().all)} ${n}</span>`; d.append(h2, ck); R.querySelectorAll('.v3-tile>b').forEach(e => { e.textContent = e.textContent.replace(/(\d+박) (\d+일)/g, '$1\u00a0$2'); }); return smH(R); }; }

/* ---------- 지역: 사진은 낮게, 구역은 '대표 장소' 옆 단추로 접고, 종류는 한 줄로 ---------- */
ACT.smZone = () => { SM_O.zone = !SM_O.zone; renderPanel(); };
{ const _m = panelMap; panelMap = function () {
    const h = _m.apply(this, arguments); if (!/class="chips k-zones"/.test(h)) return h; const R = smF(h), z = R.querySelector('.k-zones'), zs = smSec(z), f = R.querySelector('.k-fchips'), fs = smSec(f); if (!f || !fs) return h; if (zs) zs.remove();
    const EL = smList(); [...R.querySelectorAll('.sec')].forEach((e, i) => { const l = e.nextElementSibling; if (e === fs || !l || !l.matches('.list') || !l.querySelector('.ev-r,[data-act=place]') || fs.compareDocumentPosition(e) & 4) return; const nm = e.querySelector('h3').textContent.trim(), n = +((e.querySelector('small') || {}).textContent || 0), f1 = l.querySelector('.nm,b'), d = l.nextElementSibling; if (!EL.isConnected && !EL.parentNode) e.before(EL); EL.append(smFold(`ev${i}:${S.ui.r}`, nm, (f1 ? [...f1.childNodes].filter(x => x.nodeType === 3).map(x => x.data).join('').trim() || f1.textContent.trim() : '') + (n > 1 ? smT().more(n - 1) : ''), l, d && d.matches('details.k-pmore2') ? d : null)); e.remove(); });
    if (!z.children.length) { z.remove(); return smH(R); }
    const on = !!SM_O.zone || !!z.querySelector('.on'), sm = fs.querySelector('small'); if (sm) sm.remove(); fs.classList.add('sm-h'); fs.insertAdjacentHTML('beforeend', `<button type="button" class="sm-pill dn" data-act="smZone" aria-expanded="${on}"><span>${esc(smT().zone)}</span></button>`); fs.after(z); if (!on) z.hidden = true; return smH(R); }; }

/* ---------- 장소: 답(요금·걸리는 시간·여는 시간·확인한 날)이 먼저, 관련 글은 한 줄로 ---------- */
{ const _d = placeDetail2; placeDetail2 = function (id) {
    const h = _d.apply(this, arguments); if (!/class="p2-nums"/.test(h)) return h; const R = smF(h), q = s => R.querySelector(s), nums = q('.p2-nums'), bar = q('.lt-h'), chk = q('.p2-chk'), tips = q('.lt-tips,.p2-tips'), box = nums.parentElement;
    if (tips && tips.parentElement === box && tips.compareDocumentPosition(nums) & 4) { tips.before(nums); if (bar) nums.after(bar); }
    if (chk) (bar || nums).after(chk);
    R.querySelectorAll('.p2-near small').forEach(e => { const m = e.textContent.split(' · '); if (m.length > 1) e.textContent = m[m.length - 1]; });
    const L = smList(), vs = q('.t6-vb'), H = [...R.querySelectorAll('h3.p2-h.p2-line')], IT = [];
    H.forEach(x => { let n = x.nextElementSibling; while (n && n.matches('.p2-it,.p2-more')) { const m = n.nextElementSibling; if (n.matches('.p2-more')) IT.push(...n.querySelectorAll('.p2-it')); else IT.push(n); n = m; } });
    const at = vs || H[0]; if (at) { const nr = q('.p2-nears'); if (nr) nr.after(L); else at.before(L); if (vs) { vs.className = 'sm-r'; const b = vs.querySelector('b'); vs.replaceChildren(b); L.append(vs); } if (IT.length) L.append(smFold('rel:' + id, smT().rel, smT().n(IT.length), ...IT)); H.forEach(x => x.remove()); R.querySelectorAll('details.p2-more').forEach(x => { if (!x.querySelector('.p2-it') && !x.querySelector('.list,.p2-chips')) x.remove(); }); }
    return smH(R); }; }
