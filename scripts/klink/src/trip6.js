'use strict';
/* =========================================================
   2026-12-29 대표 컨펌(08:43) — K118 걸으며 듣기 · K125 모든 날 한 판 · K126 장소 견주기 ·
   K127 내 날짜에 쉬는 곳 · K128 지도에서 미리 보기. 새로 저장하는 것은 없다.
   ========================================================= */
const T6 = {
  ko: { play: '미리 보기', hear: '듣기', board: '날짜 옮기기', pause: '멈춤', go: '재생', prev: '이전', next: '다음', end: '끝났어요', again: '처음부터',
    hH: n => `${n}일차 듣기`, hNo: '이 기기에서는 소리를 낼 수 없어요', nth: (k, n) => `${['', '첫', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉', '열'][k] || k} 번째, ${n}입니다.`, nx: (n, m, t) => `다음은 ${n}입니다. ${m} 약 ${t}입니다.`, nx0: n => `다음은 ${n}입니다.`, gps: '도착하면 이어서 듣기', gpsS: '위치는 이 화면에서만 써요', gpsX: '위치를 켤 수 없어요', far: m => `다음 곳까지 ${m}`, nogap: '설명이 아직 없어요',
    bH: '날짜 옮기기', bOk: '이대로 하기', bD: '일정을 옮겼어요', offD: '쉬는 날', noR: '다른 도시', bad: n => `${n}곳이 시간에 걸려요`, fin: t => `${t} 끝`, over: '하루가 넘쳐요', none: '빈 날', grip: '끌어서 옮기기', dayS: '날짜',
    vs: '비슷한 곳과 견주기', vH: '나란히 견주기', fee: '입장료', hrs: '여는 시간', stay: '머무는 시간', dist: '숙소에서', dist0: '시내에서', my: '내 날짜', open: '열어요', off: d => `${d} 쉼`, see: '볼거리', near: '가장 가까움', chg: '바꾸기',
    offAll: '내 날짜에 쉬어요', offSome: d => `${d} 쉬어요` },
  en: { play: 'Preview', hear: 'Listen', board: 'Move days', pause: 'Pause', go: 'Play', prev: 'Back', next: 'Next', end: 'All done', again: 'Start over',
    hH: n => `Day ${n} audio`, hNo: 'Audio is not available on this device', nth: (k, n) => `Stop ${k}, ${n}.`, nx: (n, m, t) => `Next is ${n}. About ${t} by ${m}.`, nx0: n => `Next is ${n}.`, gps: 'Continue when I arrive', gpsS: 'Location stays on this screen', gpsX: 'Location is unavailable', far: m => `${m} to next stop`, nogap: 'No description yet',
    bH: 'Move days', bOk: 'Apply', bD: 'Plan updated', offD: 'Closed', noR: 'Other city', bad: n => `${n} won't fit`, fin: t => `Ends ${t}`, over: 'Day runs over', none: 'Empty day', grip: 'Drag to move', dayS: 'Day',
    vs: 'Compare similar places', vH: 'Side by side', fee: 'Fee', hrs: 'Hours', stay: 'Time needed', dist: 'From stay', dist0: 'From centre', my: 'Your dates', open: 'Open', off: d => `Closed ${d}`, see: 'Highlights', near: 'Closest', chg: 'Change',
    offAll: 'Closed on your dates', offSome: d => `Closed ${d}` },
  zh: { play: '预览行程', hear: '收听', board: '调整日期', pause: '暂停', go: '播放', prev: '上一个', next: '下一个', end: '已结束', again: '从头开始',
    hH: n => `第${n}天 语音`, hNo: '此设备无法播放语音', nth: (k, n) => `第${k}站，${n}。`, nx: (n, m, t) => `下一站是${n}，${m}约${t}。`, nx0: n => `下一站是${n}。`, gps: '到达后继续播放', gpsS: '位置仅在此画面使用', gpsX: '无法使用位置', far: m => `距下一站${m}`, nogap: '暂无介绍',
    bH: '调整日期', bOk: '确认', bD: '行程已调整', offD: '休息日', noR: '其他城市', bad: n => `${n}处时间冲突`, fin: t => `${t} 结束`, over: '当天超时', none: '空白日', grip: '拖动调整', dayS: '日期',
    vs: '与相似地点比较', vH: '并排比较', fee: '门票', hrs: '开放时间', stay: '停留时间', dist: '距住宿', dist0: '距市区', my: '我的日期', open: '开放', off: d => `${d}休息`, see: '看点', near: '最近', chg: '更换',
    offAll: '你的日期休息', offSome: d => `${d}休息` },
  ja: { play: 'プレビュー', hear: '聞く', board: '日にちを移す', pause: '一時停止', go: '再生', prev: '前へ', next: '次へ', end: '終わりです', again: '最初から',
    hH: n => `${n}日目を聞く`, hNo: 'この端末では音声を再生できません', nth: (k, n) => `${k}番目、${n}です。`, nx: (n, m, t) => `次は${n}です。${m}で約${t}です。`, nx0: n => `次は${n}です。`, gps: '着いたら続きを聞く', gpsS: '位置情報はこの画面だけで使います', gpsX: '位置情報を使えません', far: m => `次の場所まで${m}`, nogap: '説明はまだありません',
    bH: '日にちを移す', bOk: 'この内容にする', bD: '日程を移しました', offD: '休み', noR: '別の街', bad: n => `${n}か所が時間に合いません`, fin: t => `${t} 終了`, over: '1日に収まりません', none: '予定なし', grip: 'ドラッグで移動', dayS: '日にち',
    vs: '似た場所と比べる', vH: '並べて比べる', fee: '入場料', hrs: '営業時間', stay: '滞在時間', dist: '宿から', dist0: '中心部から', my: '自分の日程', open: '営業', off: d => `${d}休み`, see: '見どころ', near: '一番近い', chg: '変更',
    offAll: '旅行日は休み', offSome: d => `${d}休み` } };
const t6 = () => T6[S.lang] || T6.en;
const I6 = { play: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.2v13.6c0 .8.9 1.3 1.6.8l10-6.8c.6-.4.6-1.2 0-1.6l-10-6.8c-.7-.5-1.6 0-1.6.8Z"/></svg>', pause: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4.2" height="14" rx="1.4"/><rect x="13.8" y="5" width="4.2" height="14" rx="1.4"/></svg>',
  ear: sv('<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13.5" width="4.4" height="6.5" rx="1.8"/><rect x="16.6" y="13.5" width="4.4" height="6.5" rx="1.8"/>'), grip: sv('<path d="M8 6h.01M8 12h.01M8 18h.01M15 6h.01M15 12h.01M15 18h.01"/>', 'stroke-width="3"'), move: sv('<path d="M7 4v14M7 18l-3-3M7 18l3-3M17 20V6M17 6l-3 3M17 6l3 3"/>'), vs: sv('<rect x="3.5" y="5" width="7" height="14" rx="2"/><rect x="13.5" y="5" width="7" height="14" rx="2"/>') };
/* 창이 닫히면(어떻게 닫히든) 한 번 부른다 */
function onGone(m, fn) { const o = new MutationObserver(() => { if (document.contains(m)) return; o.disconnect(); fn(); }); o.observe(document.body, { childList: true }); }
/* 그날 들르는 곳: 장소가 정해진 것만, 시각과 함께 */
const dayStops = (P, i) => scheduleDay(P, i).rows.filter(o => o.e.id && PBY[o.e.id] && (o.e.k === 'place' || o.e.k === 'meal')).map(o => ({ id: o.e.id, p: PBY[o.e.id], at: o.start, leg: o.leg }));
const say1 = p => { const s = spotOf(p.id).s || {}; return S.lang === 'ko' && s.one ? s.one : p.my ? '' : pd(p.id); };

/* ---------- K128 지도에서 미리 보기: 날마다 순서대로 지도가 옮겨 가고 사진과 시각이 나온다 ---------- */
ACT.playTrip = async v => { const P = S.plan, t = t6(); if (!P) return; try { const R = [...new Set(P.days.map(d => d.r))]; await loadSpots(R); await Promise.race([wayGeo(R), new Promise(q => setTimeout(q, 2500))]); } catch (e) {}
  const L = []; P.days.forEach((d, i) => dayStops(P, i).forEach((x, k) => L.push(Object.assign({ i, k }, x)))); if (!L.length) return; const quiet = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let n = Math.max(0, L.findIndex(x => x.i >= (+v || 0))), on = !quiet, day = -1, tm = 0; track('klink_play', { n: L.length });
  openModal(`<button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><div class="t6-map" id="pl-map"></div><div class="t6-seg" id="pl-seg" aria-hidden="true"></div><div id="pl-cap" aria-live="off"></div><div class="t6-ctl"><button type="button" data-m="-1" aria-label="${esc(t.prev)}">${ICONS.left}</button><button type="button" class="p" data-m="0"></button><button type="button" data-m="1" aria-label="${esc(t.next)}">${ICONS.right}</button></div>`, m => { m.classList.add('t6-play');
    const box = $('#pl-map', m), cap = $('#pl-cap', m), seg = $('#pl-seg', m), pb = $('.t6-ctl .p', m);
    const btn = () => { const e = !on && n === L.length - 1; pb.innerHTML = (on ? I6.pause : I6.play) + `<span>${esc(on ? t.pause : e ? t.again : t.go)}</span>`; };
    const mark = x => { const g = [...box.querySelectorAll('.g-num')], z = g.length ? g : [...box.querySelectorAll('g.pin')].slice(1); z.forEach((e, k) => e.classList.toggle('t6-on', k === x.k)); };
    /* 지도 도구가 늦게 오거나 실제 지도를 못 받아 기본 지도로 바뀌어도 이 칸에 다시 붙인다 */
    const hook = () => { if (!window.d3 || Map2D.host === box) return false; box.innerHTML = ''; try { Map2D.mount(box); } catch (e) {} day = -1; return true; };
    const show = () => { hook(); const x = L[n], s = spotOf(x.id).s || {}, ph = s.photo, sum = L.filter(y => y.i === x.i).length; clearTimeout(tm);
      try { if (day !== x.i) { day = x.i; Map2D.showRoute(P, x.i, { top: 20 }); } else if (!x.p.noloc) { const q = L[n - 1], go_ = on && q && q.i === x.i && !q.p.noloc && !quiet; if (go_ && Map2D.travel) { Map2D.travel(wayLine(q.p, x.p, x.p.r).xy, 1300, LINE[x.i % LINE.length]); setTimeout(() => { if (document.contains(m) && L[n] === x) Map2D.focusOn(x.p.lat, x.p.lng); }, 1000); } else Map2D.focusOn(x.p.lat, x.p.lng); } setTimeout(() => { if (!document.contains(m) || L[n] !== x) return; mark(x); if (x.k === 0 && sum > 1 && !x.p.noloc) Map2D.focusOn(x.p.lat, x.p.lng); }, day === x.i && x.k === 0 ? 900 : 60); } catch (e) {}
      seg.innerHTML = Array.from({ length: sum }, (_, k) => `<i class="${k < x.k ? 'd' : k === x.k ? 'o' : ''}"></i>`).join('');
      cap.innerHTML = `<div class="t6-cap">${ph ? `<img src="${esc(ph.src)}" alt="${esc(ph.alt || pn(x.id))}">` : `<span class="no">${catIcon(x.p.c)}</span>`}<div><small>${esc(T.day(x.i + 1))}${noDate(S.trip) ? '' : ' · ' + esc(F.date(P.days[x.i].date))}</small><b>${esc(spHm(x.at))} ${esc(pn(x.id))}</b><p>${esc(say1(x.p))}</p>${ph ? `<small class="cr">${photoCredit(ph)}</small>` : ''}</div></div>`;
      btn(); if (on) tm = setTimeout(() => { if (!document.contains(m)) return; if (n < L.length - 1) { n++; show(); } else { on = false; btn(); } }, 3600); };
    onGone(m, () => { clearTimeout(tm); stageKey = ''; renderPanel(); try { renderStage(true); } catch (e) {} });
    $$('[data-m]', m).forEach(b => b.onclick = () => { const k = +b.dataset.m; if (!k) { if (!on && n === L.length - 1) n = 0; on = !on; } else { on = false; n = clamp(n + k, 0, L.length - 1); } show(); });
    $$('[data-close]', m).forEach(b => b.onclick = closeModal);
    if (!window.d3) try { Map2D.mount(box); } catch (e) {}
    show(); let left = 16; const w = setInterval(() => { if (!document.contains(m) || !left--) { clearInterval(w); return; } if (window.d3 && Map2D.host !== box) show(); }, 500); }); };

/* ---------- K118 걸으며 듣기: 휴대폰의 읽어 주기 기능을 쓴다 ---------- */
const HEAR = { tok: 0, u: null, w: null, lock: null };
const hearOn = () => 'speechSynthesis' in window && 'SpeechSynthesisUtterance' in window;
const hearLg = () => ({ ko: 'ko-KR', en: 'en-US', zh: 'zh-CN', ja: 'ja-JP' }[S.lang] || 'en-US');
function hearCut() { HEAR.tok++; try { speechSynthesis.cancel(); } catch (e) {} }
function hearSay(L, from, step, done, fail) { hearCut(); const tok = HEAR.tok, lg = hearLg(); const go = k => { if (tok !== HEAR.tok) return; if (k >= L.length) { done(); return; } step(k); const u = new SpeechSynthesisUtterance(L[k]); u.lang = lg; const v = (speechSynthesis.getVoices() || []).find(x => x.lang.replace('_', '-').slice(0, 2) === lg.slice(0, 2)); if (v) u.voice = v; u.onend = () => go(k + 1); u.onerror = e => { if (tok === HEAR.tok && !/interrupted|canceled/.test(e.error || '')) fail(); }; HEAR.u = u; speechSynthesis.speak(u); }; go(from); }
/* 한 곳에서 들려줄 문장. 기호(~, ·)는 읽기 좋게 바꾼다 */
const hearClean = x => String(x || '').replace(/\s*·\s*/g, ', ').replace(/(\d)\s*~\s*(\d)/g, S.lang === 'ko' ? '$1에서 $2' : '$1 - $2').replace(/[()]/g, ' ').replace(/\s+/g, ' ').trim();
function hearTx(L, k) { const x = L[k], t = t6(), s = spotOf(x.id).s || {}, ko = S.lang === 'ko', out = [t.nth(k + 1, pn(x.id))], a = say1(x.p); if (a) out.push(a);
  if (ko && s.see) s.see.slice(0, 3).forEach(([h, b]) => { if (b) out.push(`${h}. ${b}`); }); const tip = ko ? s.tips : (window.__TIPS__ || {})[x.id]; (tip || []).slice(0, 2).forEach(y => out.push(y)); if (out.length < 2) out.push(t.nogap);
  const nx = L[k + 1]; if (nx) out.push(nx.leg && nx.leg.min ? t.nx(pn(nx.id), modeLabel(nx.leg), F.dur(nx.leg.min)) : t.nx0(pn(nx.id))); return out.flatMap(z => hearClean(z).split(/(?<=[.!?。！？])\s*/)).filter(z => z.trim()); }
function hearGps(off) { if (HEAR.w != null && navigator.geolocation) navigator.geolocation.clearWatch(HEAR.w); HEAR.w = null; if (HEAR.lock) { try { HEAR.lock.release(); } catch (e) {} HEAR.lock = null; } if (off) hearCut(); }
ACT.hear = async v => { const P = S.plan, i = +v || 0, t = t6(); if (!P || !P.days[i]) return; if (!hearOn()) { toast(t.hNo); return; } try { await loadSpots([P.days[i].r]); } catch (e) {}
  const L = dayStops(P, i); if (!L.length) return; let k = 0, on = false, at = 0, gps = false, wait = false, TX = hearTx(L, 0); track('klink_hear', { n: L.length });
  openModal('<div></div>', m => { m.classList.add('t6-hear');
    const mk = () => { const x = L[k], s = spotOf(x.id).s || {}, ph = s.photo, ds = $('.t6-gps small', m), d0 = ds && ds.dataset.d;
      m.innerHTML = `<div class="grab2"></div><button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><h3>${esc(t.hH(i + 1))}</h3><div class="t6-hp">${ph ? `<img src="${esc(ph.src)}" alt="${esc(ph.alt || pn(x.id))}">` : `<span class="no">${catIcon(x.p.c)}</span>`}<div><small>${k + 1} / ${L.length}</small><b>${esc(pn(x.id))}</b></div></div>
        <div class="t6-tx">${TX.map((z, j) => `<p data-j="${j}" class="${j === at && on ? 'o' : ''}">${esc(z)}</p>`).join('')}</div>
        <div class="t6-ctl"><button type="button" data-m="-1"${k ? '' : ' disabled'} aria-label="${esc(t.prev)}">${ICONS.left}</button><button type="button" class="p" data-m="0">${on ? I6.pause : I6.play}<span>${esc(on ? t.pause : t.go)}</span></button><button type="button" data-m="1"${k < L.length - 1 ? '' : ' disabled'} aria-label="${esc(t.next)}">${ICONS.right}</button></div>
        ${navigator.geolocation && L.length > 1 ? `<button type="button" class="k-bigrow t6-gps" role="switch" aria-checked="${gps}"><span class="tx"><b>${esc(t.gps)}</b><small${d0 ? ` data-d="${esc(d0)}"` : ''}>${esc(gps && d0 ? t.far(d0) : t.gpsS)}</small></span><span class="k-sw2${gps ? ' on' : ''}"><i></i></span></button>` : ''}`;
      $$('[data-close]', m).forEach(b => b.onclick = closeModal); $$('[data-m]', m).forEach(b => b.onclick = () => { const q = +b.dataset.m; if (!q) { if (on) { on = false; hearCut(); mk(); } else run(at >= TX.length ? 0 : at); } else to(k + q); });
      const g = $('.t6-gps', m); if (g) g.onclick = () => { gps = !gps; if (gps) follow(); else hearGps(); mk(); }; };
    const run = f => { on = true; at = f; wait = false; mk(); hearSay(TX, f, j => { at = j; $$('.t6-tx p', m).forEach((p, z) => p.classList.toggle('o', z === j)); const e = $('.t6-tx p.o', m); if (e) e.scrollIntoView({ block: 'nearest' }); }, () => { on = false; at = TX.length; wait = true; mk(); }, () => { on = false; mk(); toast(t.hNo); }); };
    const to = q => { k = clamp(q, 0, L.length - 1); TX = hearTx(L, k); run(0); };
    const follow = () => { if (HEAR.w != null) return; if (navigator.wakeLock && navigator.wakeLock.request) navigator.wakeLock.request('screen').then(x => { HEAR.lock = x; }).catch(() => {});
      HEAR.w = navigator.geolocation.watchPosition(pos => { const nx = L[k + 1]; if (!nx || nx.p.noloc) return; const me = { lat: pos.coords.latitude, lng: pos.coords.longitude }, d = hav(me, nx.p), s = $('.t6-gps small', m); if (s) { s.dataset.d = kmT(d); s.textContent = t.far(kmT(d)); } if (d < .15 && !on && wait) to(k + 1); }, () => { gps = false; hearGps(); mk(); toast(t.gpsX); }, { enableHighAccuracy: true, maximumAge: 5000 }); };
    onGone(m, () => hearGps(true)); mk(); run(0); }); };
window.addEventListener('pagehide', () => { if (hearOn()) hearCut(); });

/* ---------- K125 모든 날을 한 판에서 옮기기 ---------- */
const brdWhy = (Q, id, j) => { const p = PBY[id], d = Q.days[j]; return !p || !d ? 'no' : p.r !== d.r && !d.stops.some(s => s.id === id) ? 'no' : !openOn(p, d.date) ? 'off' : ''; };
function brdMove(Q, a, k, b, at) { const s = Q.days[a].stops[k]; if (!s) return false; Q.days[a].stops.splice(k, 1); if (a === b && at > k) at--; if (a !== b) { delete s.at; delete s.lt; } Q.days[b].stops.splice(clamp(at, 0, Q.days[b].stops.length), 0, s); return a !== b || at !== k; }
ACT.board = () => { const P = S.plan, t = t6(); if (!t5Edit()) return; let Q = t5Copy(P), did = 0; track('klink_board', { a: 'open', n: P.days.length });
  openModal('<div></div>', m => { m.classList.add('t6-brd');
    const draw = () => { const y = m.scrollTop; m.innerHTML = `<div class="grab2"></div><button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><h3>${esc(t.bH)}</h3><div class="t6-days">${Q.days.map((d, i) => { const sc = scheduleDay(Q, i), bad = new Set(fxIssues(Q).filter(x => x.i === i && x.id).map(x => x.id)).size, ov = dayOver(Q, i).over, lr = sc.rows[sc.rows.length - 1];
        return `<section data-day="${i}" style="--c:${LINE[i % LINE.length]}"><header><b>${esc(T.day(i + 1))}</b><small>${esc([noDate(S.trip) ? '' : F.date(d.date), rn(d.r)].filter(Boolean).join(' · '))}</small><em class="${bad || ov ? 'bad' : ''}">${esc(bad ? t.bad(bad) : ov ? t.over : d.stops.length && lr ? t.fin(spHm(lr.end)) : t.none)}</em></header><ul>${d.stops.map((s, k) => { const p = s.id && PBY[s.id], o = sc.rows.find(z => z.e.si === k), f = o && fxFlag(o);
          return `<li data-k="${k}" class="${f ? 'bad' : ''}${p ? '' : ' st'}">${p ? ltPh(s.id, 40) : `<i class="lt-ph" style="--s:40px">${ICONS.food2 || ''}</i>`}<span class="n"><b>${esc(p ? pn(s.id) : s.slot === 'dinner' ? T.dinner : T.lunch)}</b><small>${esc([o ? spHm(o.start) : '', f ? fxWhy(f[0]) : ''].filter(Boolean).join(' · '))}</small></span>${p && Q.days.length > 1 ? `<select aria-label="${esc(pn(s.id))} ${esc(t.dayS)}">${Q.days.map((q, j) => { const w = brdWhy(Q, s.id, j); return `<option value="${j}"${j === i ? ' selected' : ''}${w === 'no' ? ' disabled' : ''}>${esc(T.day(j + 1))}${w ? ` (${esc(w === 'no' ? t.noR : t.offD)})` : ''}</option>`; }).join('')}</select>` : ''}${p ? `<span class="g" role="img" aria-label="${esc(t.grip)}">${I6.grip}</span>` : ''}</li>`; }).join('')}</ul></section>`; }).join('')}</div><div class="t6-dock"><button type="button" class="btn block" id="bd-ok"${did ? '' : ' disabled'}>${esc(t.bOk)}</button></div>`; m.scrollTop = y;
      $$('[data-close]', m).forEach(b => b.onclick = closeModal);
      $$('.t6-days select', m).forEach(s => s.onchange = () => { const li = s.closest('li'), a = +s.closest('section').dataset.day, k = +li.dataset.k, b = +s.value, id = Q.days[a].stops[k].id; if (b === a) return; brdMove(Q, a, k, b, bestInsertAt(Q, b, id)); did++; draw(); });
      $$('.t6-days .g', m).forEach(g => g.onpointerdown = e => { if (e.button > 0) return; e.preventDefault(); const li = g.closest('li'), a = +li.closest('section').dataset.day, k = +li.dataset.k, id = Q.days[a].stops[k].id, r = li.getBoundingClientRect(), gh = li.cloneNode(true); gh.className = 't6-gh'; gh.style.cssText = `left:${r.left}px;top:${r.top}px;width:${r.width}px`; document.body.appendChild(gh); li.classList.add('dg'); if (navigator.vibrate) try { navigator.vibrate(10); } catch (x) {}
        $$('section', m).forEach((s, j) => { const w = brdWhy(Q, id, j); s.classList.add(w ? 'w-' + w : 'w-ok'); if (w) s.dataset.w = w === 'no' ? t.noR : t.offD; });
        const ln = document.createElement('div'); ln.className = 't6-ln'; let to = null, my = e.clientY, raf = 0;
        const place = (x, y) => { gh.style.transform = `translateY(${y - e.clientY}px) translateX(${x - e.clientX}px)`; const el = document.elementFromPoint(x, y), s = el && el.closest && el.closest('.t6-days section'); if (!s || s.classList.contains('w-no')) { to = null; ln.remove(); return; } const U = [...s.querySelectorAll('li')], n = U.findIndex(q => { const z = q.getBoundingClientRect(); return y < z.top + z.height / 2; }), ul = s.querySelector('ul'); to = [+s.dataset.day, n < 0 ? U.length : n]; ul.insertBefore(ln, n < 0 ? null : U[n]); };
        const roll = () => { const z = m.getBoundingClientRect(); if (my < z.top + 70) m.scrollTop -= 9; else if (my > z.bottom - 90) m.scrollTop += 9; raf = requestAnimationFrame(roll); }; raf = requestAnimationFrame(roll);
        const mv = x => { my = x.clientY; place(x.clientX, x.clientY); x.preventDefault(); }, up = x => { cancelAnimationFrame(raf); removeEventListener('pointermove', mv); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); gh.remove(); ln.remove(); if (x.type === 'pointerup' && to && brdMove(Q, a, k, to[0], to[1])) did++; draw(); };
        addEventListener('pointermove', mv, { passive: false }); addEventListener('pointerup', up); addEventListener('pointercancel', up); });
      $('#bd-ok', m).onclick = () => { const back = t5Undo(), fresh = P.sig === planSig(); S.course = null; S.plan = Q; if (fresh) Q.sig = planSig(); persist(); closeModal(); reDraw(); track('klink_board', { a: 'save', n: did }); undoBar(t.bD, back); }; };
    draw(); }); };

/* ---------- K127 내 날짜에 쉬는 곳 ---------- */
const myDates = r => { const P = S.plan; if (P && P.days && P.days.some(d => d.r === r)) return noDate(S.trip) ? [] : P.days.filter(d => d.r === r).map(d => d.date); return noDate(S.trip) || !S.trip.pick ? [] : tripDates(); };
const shutOn = p => p.my || p.ev ? [] : myDates(p.r).filter(d => !openOn(p, d) || !inSeason(p, d));
const shutAll = p => { const D = myDates(p.r); return D.length > 0 && shutOn(p).length === D.length; };
const shutTx = p => { const X = shutOn(p); return !X.length ? '' : shutAll(p) ? t6().offAll : t6().offSome(X.slice(0, 2).map(d => F.date(d)).join(', ') + (X.length > 2 ? '…' : '')); };
{ const _r = placeRow; placeRow = function (p) { const h = _r.apply(this, arguments), x = p && shutTx(p); if (!x) return h; const pill = `<span class="mt"><span class="pill warn t6-off">${esc(x)}</span></span>`; return h.replace(/<\/span><\/button>(?=<button class="heart)/, pill + '</span></button>'); };
  const _p = renderPanel; renderPanel = function () { const r = _p.apply(this, arguments); try { if (S.ui.tab === 'map' && S.ui.lvl !== 'korea' && !S.ui.sel) $$('.list', pin).forEach(u => { [...u.children].filter(c => { const b = c.querySelector && c.querySelector('[data-act="place"]'), p = b && PBY[b.dataset.v]; return p && shutAll(p); }).forEach(c => { c.classList.add('t6-shut'); u.appendChild(c); }); }); } catch (e) { console.error(e); } return r; };
  const _d = placeDetail2; placeDetail2 = function (id) { let h = _d.apply(this, arguments); const p = PBY[id], x = p && shutTx(p); if (x) h = h.replace(/(<h2 class="p2-name">[\s\S]*?<\/h2>)/, `$1<p class="t6-off2">${ICONS.warn}${esc(x)}</p>`); if (p && !p.my && !p.ev && vsNear(id).length) h = h.replace(/(<h3 class="p2-h">)/, `<button type="button" class="t6-vb" data-act="vs" data-v="${esc(id)}">${I6.vs}<b>${esc(t6().vs)}</b>${ICONS.right}</button>$1`); return h; }; }

/* ---------- K126 두세 곳 나란히 견주기 ---------- */
function vsNear(id) { const p = PBY[id]; return PLACES.filter(q => q.r === p.r && q.id !== id && !q.na && !q.ev && !q.my && isFood(q) === isFood(p)).map(q => ({ q, s: hav(p, q) + (q.c === p.c ? 0 : 12) + ((spotOf(q.id).s || {}).photo ? 0 : 3) + (shutAll(q) ? 20 : 0) + (q.far && !p.far ? 8 : 0) })).sort((a, b) => a.s - b.s).map(x => x.q.id); }
ACT.vs = async id => { const p0 = PBY[id], t = t6(); if (!p0) return; try { await loadSpots([p0.r]); } catch (e) {} const N = vsNear(id), C = [id].concat(N.slice(0, 2)), r = p0.r, st = S.plan && S.plan.stays && STAY_BY[S.plan.stays[r]], from = st || REGIONS[r]; let ch = 0; track('klink_vs', { r });
  const own = PLACES.filter(q => q.r === r && !q.na && !q.ev && !q.my).sort((a, b) => (TOP.has(b.id) - TOP.has(a.id)) || pn(a.id).localeCompare(pn(b.id)));
  openModal('<div></div>', m => { m.classList.add('t6-vs'); onGone(m, () => { if (ch) renderAll(); });
    const draw = () => { const A = C.map(x => PBY[x]), leg = A.map(p => p.noloc ? null : legBetween(from, p, r).min), mn = Math.min(...leg.filter(x => x != null)), D = myDates(r), row = (l, f) => `<div class="r"><h4>${esc(l)}</h4>${A.map((p, k) => `<div>${f(p, k)}</div>`).join('')}</div>`, un = `<em class="u">${esc(ckT().unk || T.unk || '확인 필요')}</em>`;
      m.innerHTML = `<div class="grab2"></div><button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><h3>${esc(t.vH)}</h3><div class="t6-tb" style="--n:${C.length}"><div class="r hd">${A.map((p, k) => { const ph = (spotOf(p.id).s || {}).photo; return `<div>${ph ? `<img src="${esc(smallPh(ph.src))}" alt="">` : `<span class="no">${catIcon(p.c)}</span>`}<b>${esc(pn(p.id))}</b><label class="c">${esc(t.chg)}<select data-c="${k}" aria-label="${esc(pn(p.id))} ${esc(t.chg)}">${own.filter(q => q.id === p.id || !C.includes(q.id)).map(q => `<option value="${q.id}"${q.id === p.id ? ' selected' : ''}>${esc(pn(q.id))}</option>`).join('')}</select></label></div>`; }).join('')}</div>
        ${row(t.fee, p => feeOf(p).known ? esc(feeTx(p) || feeShort(p)) : un)}${row(t.hrs, p => hoursKnown(p) && okTxt(p.id) ? esc(okTxt(p.id)) : hoursKnown(p) ? `${spHm(p.o[0])}–${spHm(p.o[1])}` : un)}${row(t.stay, p => esc(F.dur(p.h * 60)))}${row(st ? t.dist : t.dist0, (p, k) => leg[k] == null ? un : `${esc(leg[k] ? F.dur(leg[k]) : '0')}${leg[k] === mn && C.length > 1 && leg.filter(x => x === mn).length === 1 ? `<em>${esc(t.near)}</em>` : ''}`)}${D.length ? row(t.my, p => { const x = shutOn(p); return !hoursKnown(p) && !x.length ? un : x.length ? `<span class="w">${esc(t.off(x.slice(0, 2).map(d => F.date(d)).join(', ')))}</span>` : esc(t.open); }) : ''}${S.lang === 'ko' && A.some(p => ((spotOf(p.id).s || {}).see || []).length) ? row(t.see, p => ((spotOf(p.id).s || {}).see || []).slice(0, 3).map(z => esc(z[0])).join('<br>') || '–') : ''}
        <div class="r ft">${A.map(p => `<div><button type="button" class="btn sm${isSaved(p.id) ? ' on' : ''}" data-t="${p.id}" aria-pressed="${isSaved(p.id)}">${pickIn(p.id)}</button></div>`).join('')}</div></div>`;
      $$('[data-close]', m).forEach(b => b.onclick = closeModal); $$('[data-c]', m).forEach(s => s.onchange = () => { C[+s.dataset.c] = s.value; draw(); }); $$('[data-t]', m).forEach(b => b.onclick = () => { toggleSave(b.dataset.t); ch = 1; draw(); }); };
    draw(); }); };

/* ---------- 일정 화면: 지도로 보기 · 듣기 · 날짜 옮기기 단추 한 줄 ---------- */
{ const _p = panelPlan; panelPlan = function () { let h = _p.apply(this, arguments); const P = S.plan; if (!P || !P.days || !/class="v3-day on"/.test(h)) return h; const t = t6(), i = clamp(S.ui.day, 0, P.days.length - 1), n = P.days[i].stops.filter(s => s.id && PBY[s.id]).length;
    const b = [n > 1 ? `<button type="button" data-act="playTrip" data-v="${i}">${I6.play}${esc(t.play)}</button>` : '', n && hearOn() ? `<button type="button" data-act="hear" data-v="${i}">${I6.ear}${esc(t.hear)}</button>` : '', !P.fixed && P.days.length > 1 ? `<button type="button" data-act="board">${I6.move}${esc(t.board)}</button>` : ''].join('');
    return b ? h.replace('<div class="tl">', `<div class="t6-pl">${b}</div><div class="tl">`) : h; }; }
