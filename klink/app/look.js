'use strict';
/* 2026-12-29 대표 '적용해': 일정 화면. 장소가 먼저 보이고, 도구는 단추 하나로 모은다.
   기능과 글자는 원래 화면이 만든 것을 그대로 옮겨 쓴다(네 나라 말 그대로). */
const LK_T = { ko: ['지도', '도구', '이 날', '여행 전체'], en: ['Map', 'Tools', 'This day', 'Whole trip'], zh: ['地图', '工具', '当天', '整个行程'], ja: ['地図', 'ツール', 'この日', '旅行全体'] };
const LK_IC = { grid: sv('<rect x="4" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.8"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.8"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.8"/>'),
  nav: sv('<path d="M20 4 4 11l6.5 2.5L13 20Z"/>'), won: sv('<circle cx="12" cy="12" r="8.2"/><path d="m7.6 9.4 2 5.4L12 9.8l2.4 5 2-5.4M7 12h10"/>'), rain: sv('<path d="M7 15a4 4 0 0 1 .4-8A5.2 5.2 0 0 1 17.3 8 3.6 3.6 0 0 1 17 15"/><path d="M9 18.5l-.8 2M13 18.5l-.8 2M17 18.5l-.8 2"/>'),
  msg: sv('<rect x="3.5" y="5.5" width="17" height="13" rx="2.6"/><path d="m4.5 7.5 7.5 5.6 7.5-5.6"/>'), hist: sv('<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4h4M12 8v4.4l3 1.6"/>') };
const LK_ICO = { send: LK_IC.nav, optDay: ICONS.magic, expDay: LK_IC.won, rainDay: LK_IC.rain, easyWalk: ICONS.walk, hist: LK_IC.hist, booking: LK_IC.msg, spOpen: ICONS.people, dayHr: ICONS.clock, goodDay: ICONS.cal };
const LK_DAY = ['playTrip', 'hear', 'send', 'dayHr', 'optDay', 'rainDay', 'easyWalk', 'expDay'];
let LK_TOOLS = [];
ACT.lkTools = () => { const t = LK_T[S.lang] || LK_T.en, tile = x => `<li><button type="button" data-lk="${x.a}"><i>${x.i}</i><span>${x.t}</span></button></li>`, A = LK_DAY.map(a => LK_TOOLS.find(x => x.a === a)).filter(Boolean), B = LK_TOOLS.filter(x => !LK_DAY.includes(x.a));
  openModal(`<h3>${esc(t[1])}</h3><p class="lk-g">${esc(t[2])}</p><ul class="lk-tools">${A.map(tile).join('')}</ul>${B.length ? `<p class="lk-g">${esc(t[3])}</p><ul class="lk-tools">${B.map(tile).join('')}</ul>` : ''}`, m => {
    m.classList.add('lk-sheet'); m.querySelectorAll('[data-lk]').forEach(b => b.onclick = () => { const x = LK_TOOLS.find(q => q.a === b.dataset.lk); closeModal(); if (x.a === 'send') ACT.goSend(); else ACT[x.a](x.v, b); }); }); };
{
  const _p = panelPlan, frag = h => { const t = document.createElement('template'); t.innerHTML = h; return t.content; };
  panelPlan = function () {
    const h = _p.apply(this, arguments); if (!S.plan || !h.includes('v3-day on')) return h; [0, 60, 300].forEach(m => setTimeout(lkHint, m));
    const x0 = S.ui.dayX; S.ui.dayX = 'more'; let hm; try { hm = _p.apply(this, arguments); } finally { S.ui.dayX = x0; }
    const R = frag(h), D = R.querySelector('section.v3-day.on'), t = LK_T[S.lang] || LK_T.en, H = D.querySelector('.h'), q = s => D.querySelector(s);
    /* 1. 단추 모으기: 미리 보기·듣기·날짜 옮기기·하루 시간·길찾기 앱·더 보기 여덟 가지 */
    const L = [], add = e => { if (!e) return; const a = e.dataset.act === 'v3X' ? 'send' : e.dataset.act; if (L.some(x => x.a === a)) return; const s = e.querySelector('svg'); const tx = e.textContent.trim().replace(/\s*›$/, ''); L.push({ a, v: e.dataset.v, t: a === 'dayHr' ? `${esc(e.getAttribute('aria-label') || '')}<em>${esc(tx.replace(/\s/g, ''))}</em>` : esc(tx), i: LK_ICO[a] || (s ? s.outerHTML : LK_IC.grid) }); };
    D.querySelectorAll('.t6-pl button,.t5-hr').forEach(add); add(q('.v3-xb [data-v="send"]')); frag(hm).querySelectorAll('.v3-xm button').forEach(add);
    /* 날짜는 작게: '1일 · 12.29 (화)'가 좁은 화면에서 두세 줄로 갈라지지 않게 */
    R.querySelectorAll('.v3-day>.h>b,.v3-day>.lt-d>b').forEach(b => { const m = /^(.+?) · (.+)$/.exec(b.textContent); if (m) { b.textContent = m[1]; const i = document.createElement('i'); i.className = 'lk-dt'; i.textContent = m[2]; b.append(i); } });
    LK_TOOLS = L; ['.t6-pl', '.t5-hr', '.v3-xb', '.v3-xm'].forEach(s => { const e = q(s); if (e) e.remove(); });
    const act = document.createElement('span'); act.className = 'lk-act';
    act.innerHTML = (isDesk() ? '' : `<button type="button" data-act="v3X" data-v="map" aria-expanded="${x0 === 'map'}">${ICONS.map}${esc(t[0])}</button>`) + `<button type="button" data-act="lkTools">${LK_IC.grid}${esc(t[1])}</button>`; H.append(act);
    const box = q('.routebox'), m = q('.lt-m'); if (box) (m || H).after(box);
    /* 2. 걷는 구간은 점선, 타는 구간은 실선 (지도와 같은 뜻) */
    const wk = ICONS.walk.match(/<circle cx="13"[^>]*>/)[0].slice(0, 30); D.querySelectorAll('.seg').forEach(s => { const g = s.querySelector('svg'); if (g && g.outerHTML.includes(wk)) s.classList.add('w'); });
    D.querySelectorAll('.ent:not(.sp)').forEach(e => { if (e.querySelector('.k-eph')) return; const i = document.createElement('span'); i.className = 'k-eph'; i.setAttribute('aria-hidden', 'true'); i.innerHTML = e.classList.contains('meal') ? ICONS.c_food : ICONS.pin; e.querySelector('.bx').append(i); });
    /* 3. 장소 더하기. 처음 한 번 나오는 '끌어서 바꾸기' 안내는 그 옆에 놓는다(아래 lkHint) */
    const ad = q('.v3-add'); if (ad) { const r = document.createElement('div'); r.className = 'lk-add'; ad.replaceWith(r); r.append(ad); }
    /* 4. 아래 칸들은 한 묶음의 줄로 */
    const P = R.querySelector('.v3-plan'), ls = document.createElement('div'); ls.className = 'lk-list'; const its = [...P.children].filter(e => e.matches('.v3-re,.k-bud-d,.v3-ex')); if (its.length) { its[0].before(ls); its.forEach(e => ls.append(e)); }
    const d = document.createElement('div'); d.append(R); return d.innerHTML;
  };
}
/* extras.js 가 시간표 위에 넣는 안내 글을 장소 더하기 옆으로 */
const lkHint = () => { const d = document.querySelector('.v3-day.on>.k-draghint'), a = document.querySelector('.v3-day.on .lk-add'); if (d && a) { const o = a.querySelector('.k-draghint'); if (o) o.remove(); a.append(d); } };
/* '더 보기'를 여는 다른 길도 도구 창으로 */
{ const _x = ACT.v3X; ACT.v3X = v => v === 'more' ? ACT.lkTools() : _x(v); }
