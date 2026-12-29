'use strict';
/* 2026-12-29 대표 '적용해': 일정 화면. 장소가 먼저 보이고, 도구는 단추 하나로 모은다.
   기능과 글자는 원래 화면이 만든 것을 그대로 옮겨 쓴다(네 나라 말 그대로). */
const LK_T = { ko: ['지도', '도구', '이 날', '여행 전체', '내보내기', '이동 방법', '다시 짜기 · 하루 더 · 공유 · 인쇄', '지나온 곳', '접기'], en: ['Map', 'Tools', 'This day', 'Whole trip', 'Export', 'How to get around', 'Rebuild · add a city · share · print', 'Places you passed', 'Fold'], zh: ['地图', '工具', '当天', '整个行程', '导出', '交通方式', '重新安排 · 加一天 · 分享 · 打印', '已走过的地点', '收起'], ja: ['地図', 'ツール', 'この日', '旅行全体', '書き出し', '移動方法', '作り直す · 1日追加 · 共有 · 印刷', '通り過ぎた場所', '閉じる'] };
const LK_IC = { grid: sv('<rect x="4" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.8"/>'),
  nav: sv('<path d="M20 4 4 11l6.5 2.5L13 20Z"/>'), won: sv('<circle cx="12" cy="12" r="8.2"/><path d="m7.6 9.4 2 5.4L12 9.8l2.4 5 2-5.4M7 12h10"/>'), rain: sv('<path d="M7 15a4 4 0 0 1 .4-8A5.2 5.2 0 0 1 17.3 8 3.6 3.6 0 0 1 17 15"/><path d="M9 18.5l-.8 2M13 18.5l-.8 2M17 18.5l-.8 2"/>'),
  msg: sv('<rect x="3.5" y="5.5" width="17" height="13" rx="2.6"/><path d="m4.5 7.5 7.5 5.6 7.5-5.6"/>'), hist: sv('<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4h4M12 8v4.4l3 1.6"/>') };
const LK_ICO = { send: LK_IC.nav, optDay: ICONS.magic, reSheet: ICONS.magic, replanAsk: ICONS.magic, expDay: LK_IC.won, rainDay: LK_IC.rain, easyWalk: ICONS.walk, mvCmp: ICONS.bus, hist: LK_IC.hist, booking: LK_IC.msg, spOpen: ICONS.people, dayHr: ICONS.clock, goodDay: ICONS.cal, cityMore: ICONS.map };
/* 2026-12-29 대표 '심플하게': 도구는 세 갈래로 나눠 한 번에 여덟 개까지만 보인다. 화면 곳곳에 있던 다시 짜기·하루 더·공유·파일·인쇄도 여기 한 곳에 모았다 */
const LK_DAY = ['optDay', 'rainDay', 'easyWalk', 'mvCmp', 'dayHr', 'playTrip', 'hear', 'send'], LK_OUT = ['shareSheet', 'fileSave', 'book', 'offline'];
let LK_TOOLS = [];
ACT.lkTools = v => { const t = LK_T[S.lang] || LK_T.en, tile = x => `<li><button type="button" data-lk="${x.a}"><i>${x.i}</i><span>${x.t}</span></button></li>`, by = L => L.map(a => LK_TOOLS.find(x => x.a === a)).filter(Boolean);
  const G = [['day', t[2], by(LK_DAY)], ['all', t[3], LK_TOOLS.filter(x => !LK_DAY.includes(x.a) && !LK_OUT.includes(x.a))], ['out', t[4], by(LK_OUT)]].filter(g => g[2].length), on = G.some(g => g[0] === v) ? v : G[0][0];
  openModal(`<h3>${esc(t[1])}</h3><div class="v3-gseg lk-tabs" role="tablist">${G.map(g => `<button type="button" role="tab" data-lg="${g[0]}" aria-selected="${g[0] === on}" class="${g[0] === on ? 'on' : ''}">${esc(g[1])}</button>`).join('')}</div>${G.map(g => `<ul class="lk-tools" data-g="${g[0]}"${g[0] === on ? '' : ' hidden'}>${g[2].map(tile).join('')}</ul>`).join('')}`, m => {
    m.classList.add('lk-sheet'); m.querySelectorAll('[data-lg]').forEach(b => b.onclick = () => { m.querySelectorAll('[data-lg]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); }); m.querySelectorAll('.lk-tools').forEach(u => { u.hidden = u.dataset.g !== b.dataset.lg; }); });
    m.querySelectorAll('[data-lk]').forEach(b => b.onclick = () => { const x = LK_TOOLS.find(q => q.a === b.dataset.lk); track('klink_tool', { tool: x.a }); closeModal(); if (x.a === 'send') ACT.goSend(); else ACT[x.a](x.v, b); }); }); };
{
  const _p = panelPlan, frag = h => { const t = document.createElement('template'); t.innerHTML = h; return t.content; };
  panelPlan = function () {
    const h = _p.apply(this, arguments); if (!S.plan || !h.includes('v3-day on')) return h; [0, 60, 300].forEach(m => setTimeout(lkHint, m));
    const x0 = S.ui.dayX; S.ui.dayX = 'more'; let hm; try { hm = _p.apply(this, arguments); } finally { S.ui.dayX = x0; }
    const R = frag(h), D = R.querySelector('section.v3-day.on'), t = LK_T[S.lang] || LK_T.en, H = D.querySelector('.h'), q = s => D.querySelector(s);
    /* 1. 단추 모으기: 하루 카드의 여덟 가지 + 화면 아래에 흩어져 있던 다시 짜기·옆 도시·공유·파일·인쇄·인터넷 없이 */
    const L = [], add = (e, tt) => { if (!e) return; const a = e.dataset.act === 'v3X' ? 'send' : e.dataset.act; if (a === 'expDay' || L.some(x => x.a === a)) return; const s = e.querySelector('svg'); let tx = tt || (e.querySelector('b') || e).textContent.trim().replace(/\s*›$/, ''); if (S.lang === 'ko') tx = tx.replace(/^이 날 /, ''); L.push({ a, v: e.dataset.v, t: a === 'dayHr' ? `${esc(e.getAttribute('aria-label') || '')}<em>${esc(e.textContent.replace(/\s/g, ''))}</em>` : esc(tx), i: LK_ICO[a] || (s ? s.outerHTML : LK_IC.grid) }); };
    D.querySelectorAll('.t6-pl button,.t5-hr').forEach(e => add(e)); add(q('.v3-xb [data-v="send"]')); frag(hm).querySelectorAll('.v3-xm button').forEach(e => add(e)); add(q('.lt-m [data-act=mvCmp]'), t[5]);
    R.querySelectorAll('.v3-re,.k-nexts button').forEach(e => { add(e); e.remove(); }); R.querySelectorAll('.k-nexts').forEach(e => e.remove());
    /* 날짜는 작게: '1일 · 12.29 (화)'가 좁은 화면에서 두세 줄로 갈라지지 않게 */
    R.querySelectorAll('.v3-day>.h>b,.v3-day>.lt-d>b').forEach(b => { const m = /^(.+?) · (.+)$/.exec(b.textContent); if (m) { b.textContent = m[1]; const i = document.createElement('i'); i.className = 'lk-dt'; i.textContent = m[2]; b.append(i); } });
    LK_TOOLS = L; ['.t6-pl', '.t5-hr', '.v3-xb', '.v3-xm'].forEach(s => { const e = q(s); if (e) e.remove(); });
    const mv = q('.lt-m [data-act=mvCmp]'); if (mv) { mv.querySelectorAll('svg').forEach(e => e.remove()); mv.replaceWith(...mv.childNodes); }
    const act = document.createElement('span'); act.className = 'lk-act';
    act.innerHTML = (isDesk() ? '' : `<button type="button" data-act="v3X" data-v="map" aria-expanded="${x0 === 'map'}">${ICONS.map}${esc(t[0])}</button>`) + `<button type="button" data-act="lkTools">${LK_IC.grid}${esc(t[1])}</button>`; H.append(act);
    const box = q('.routebox'), m = q('.lt-m'); if (box) (m || H).after(box);
    /* 2. 걷는 구간은 점선, 타는 구간은 실선 (지도와 같은 뜻) */
    const wk = ICONS.walk.match(/<circle cx="13"[^>]*>/)[0].slice(0, 30); D.querySelectorAll('.seg').forEach(s => { const g = s.querySelector('svg'); if (g && g.outerHTML.includes(wk)) s.classList.add('w'); });
    D.querySelectorAll('.ent:not(.sp)').forEach(e => { if (e.querySelector('.k-eph')) return; const i = document.createElement('span'); i.className = 'k-eph'; i.setAttribute('aria-hidden', 'true'); i.innerHTML = e.classList.contains('meal') ? ICONS.c_food : ICONS.pin; e.querySelector('.bx').append(i); });
    /* 3. 장소 더하기. 처음 한 번 나오는 '끌어서 바꾸기' 안내는 그 옆에 놓는다(아래 lkHint) */
    const ad = q('.v3-add'); if (ad) { const r = document.createElement('div'); r.className = 'lk-add'; ad.replaceWith(r); r.append(ad); }
    /* 장소마다 한 줄로: 머무는 시간 · 여는 시간. 갈래 이름은 사진이 말해 주고 장소 화면에도 있다 */
    D.querySelectorAll('.ent:not(.sp) .tx').forEach(e => { const s = e.querySelector('.sub'), k = e.querySelector('.k-eok'), m = s && !s.children.length && /^(.+) · ([^·]*\d[^·]*)$/.exec(s.textContent.trim()); if (m) s.textContent = S.lang === 'ko' ? m[2].replace(/시간 30분$/, '시간 반') : m[2]; if (s && k) { const r = document.createElement('div'); r.className = 'lk-ln'; s.before(r); r.append(s, k); }
      const sg = e.querySelector('.pill.sug'), tm = e.closest('.ent').querySelector('.tm'); if (sg && tm && tm.textContent.trim()) { const i = document.createElement('i'); i.textContent = ' · ' + sg.textContent.trim(); tm.append(i); const g = sg.parentElement; sg.remove(); if (!g.children.length) g.remove(); }
      const n = e.querySelector('.nm'), x = n && n.lastChild; if (x && x.nodeType === 3) { const v = x.data.trimEnd(), sp = v.lastIndexOf(' ') + 1, k = v.length - sp > 7 && /[\u3040-\u30ff\u4e00-\u9fff]/.test(v) ? v.length - 2 : sp, i = document.createElement('span'); i.className = 'lk-go'; i.textContent = v.slice(k); x.data = v.slice(0, k); n.append(i); } });   /* 마지막 낱말과 화살표가 따로 떨어지지 않게. 띄어 쓰지 않는 말은 끝 두 글자만 */
    /* 4. 아래는 한 묶음 세 줄: 교통편 · 숙소 · 여행 전체 도구. 경비는 위 '경비' 탭에 있어 여기서는 뺐다 */
    const P = R.querySelector('.v3-plan'), ls = document.createElement('div'), ex = R.querySelector('.v3-ex'), bd = R.querySelector('.k-bud-d'); ls.className = 'lk-list';
    const dock = P.querySelector('.k-gline,.k-saved,.v3-dock'); if (bd) bd.before(ls); else if (ex) ex.before(ls); else if (dock) dock.before(ls); else P.append(ls); if (bd) bd.remove();
    if (ex) { const td = ex.querySelector('.k-trd'), ks = ex.querySelector('.k-stays'), al = ex.querySelector('.k-stayallow'), sec = ks && ks.previousElementSibling, row = (d, em) => { const s = d.querySelector('summary'), n = s.querySelector('.n'); if (n) n.remove(); const i = document.createElement('em'); i.textContent = em; s.querySelector('.tx').after(i); };
      if (td) { row(td, [...new Set([...td.querySelectorAll('.k-tr .k')].map(e => e.textContent.trim()))].join(' · ')); ls.append(td); }
      if (ks) { const one = ks.querySelectorAll('.k-stay'), nm = [...ks.querySelectorAll('.k-stay summary .nm')].map(e => e.textContent.trim()).filter(Boolean), d = document.createElement('details'), h3 = sec && sec.querySelector('h3'), vs = sec && sec.querySelector('.t7-lk'), soon = sec && sec.querySelector('.tl-soon');
        d.className = 'k-trd lk-st'; if (S.ui.stOpen) d.open = true; d.innerHTML = `<summary><span class="tx"><b>${esc(h3 ? h3.textContent.trim() : '')}</b></span></summary><div class="k-trs"></div>`; row(d, nm[0] ? nm[0] + (nm.length > 1 ? ` +${nm.length - 1}` : '') : ''); const box = d.querySelector('.k-trs'); if (soon) box.append(soon); box.append(ks); if (al) box.append(al); if (vs) box.append(vs); if (one.length === 1) one[0].open = true; ls.append(d); }
      ex.remove(); }
    const sos = P.querySelector(':scope>.t7-row.s'); if (sos) { sos.classList.remove('t'); ls.append(sos); }
    ls.insertAdjacentHTML('beforeend', `<button type="button" class="v3-re lk-all" data-act="lkTools" data-v="all"><i class="ic">${LK_IC.grid}</i><span><b>${esc(t[3])} ${esc(S.lang === 'en' ? t[1].toLowerCase() : t[1])}</b><small>${esc(t[6])}</small></span>${ICONS.right}</button>`);
    /* 5. 알림은 한 번에 하나만: 바뀐 내용이 있으면 '다시 짜기' 먼저 */
    if (P.querySelector(':scope>.banner')) P.querySelectorAll(':scope>.t5-fx').forEach(e => e.remove());
    const d = document.createElement('div'); d.append(R); return d.innerHTML;
  };
}
/* extras.js 가 시간표 위에 넣는 안내 글을 장소 더하기 옆으로 */
const lkHint = () => { const d = document.querySelector('.v3-day.on>.k-draghint'), a = document.querySelector('.v3-day.on .lk-add'); if (d && a) { const o = a.querySelector('.k-draghint'); if (o) o.remove(); a.append(d); } };
/* '더 보기'를 여는 다른 길도 도구 창으로 */
{ const _x = ACT.v3X; ACT.v3X = v => v === 'more' ? ACT.lkTools() : _x(v); }
document.addEventListener('toggle', e => { const d = e.target; if (d && d.classList && d.classList.contains('lk-st')) S.ui.stOpen = d.open; }, true);
/* 여행 당일: 지나온 곳은 한 줄로 접어 지금 갈 곳이 먼저 보이게 (둘 이상 지났을 때만) */
ACT.lkPast = () => { S.ui.pastOpen = !S.ui.pastOpen; renderPanel(); };
{ const _r = renderPanel; renderPanel = function () { const r = _r.apply(this, arguments); try { const tl = document.querySelector('#pin .v3-day.on .tl'), now = tl && tl.querySelector('.ent.v2-now'), n = tl ? tl.querySelectorAll('.ent.v2-past:not(.sp)').length : 0, t = LK_T[S.lang] || LK_T.en;
    if (now && n > 1) { const b = document.createElement('button'); b.type = 'button'; b.className = 'lk-past'; b.dataset.act = 'lkPast'; b.setAttribute('aria-expanded', !!S.ui.pastOpen); b.innerHTML = `${ICONS.check}<b>${esc(t[7])} ${n}</b>${ICONS.right}`; tl.before(b); if (!S.ui.pastOpen) for (const e of [...tl.children]) { if (e === now) break; e.classList.add('lk-old'); } if (!S.ui.pastOpen) now.classList.add('first'); } } catch (e) { console.error(e); } return r; }; }
