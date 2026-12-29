'use strict';
function safeStage() { try { renderStage(); } catch (e) { console.error(e); const s = document.getElementById('mapbox'); if (s && !window.d3) s.innerHTML = `<div class="empty" style="padding-top:30vh">${esc(T.noMap || 'Map unavailable')}</div>`; } }
function init() {
  let l = S.lang;
  if (!l || !I18N[l]) { const n = (navigator.language || 'en').toLowerCase(); l = n.startsWith('zh') ? 'zh' : n.startsWith('ja') ? 'ja' : n.startsWith('ko') ? 'ko' : 'en'; }
  let h = (location.hash || '').slice(1), course = null;
  let cDate = '';   /* 2026-12-28 F40 글에서 고른 날짜: #course-<지역>-<n>@2027-01-09 */
  { const m = /^course-([a-z_]+)-(\d+)(?:@(\d{4}-\d{2}-\d{2}))?$/.exec(h); if (m && REGIONS[m[1]]) { h = m[1]; course = `${m[1]}:${m[2]}`; cDate = m[3] && m[3] >= ymd(new Date()) ? m[3] : ''; } }
  /* 2026-12-27 F36 경비 계산기에서: #go:<지역>:<박>:<인원>:<예산 원> — 날수·인원·예산을 채우고 날수가 가장 가까운 코스를 담는다 */
  let goPlan = null; { const m = /^go:([a-z_]+):(\d{1,2}):(\d{1,2}):(\d{0,9})$/.exec(h); if (m && REGIONS[m[1]]) { h = m[1]; goPlan = { r: h, n: Math.min(13, +m[2]), ppl: Math.max(1, Math.min(20, +m[3])), won: +m[4] || 0 }; if (!S.lang) l = 'ko'; if (!isOv(h)) S.trip.kind = 'kr'; } }
  /* 2026-12-29 F55 글에서 고른 여러 곳: #pick:<장소,장소> · F57 고른 맛집으로 하루: #meal:<가게,가게> */
  let picked = null; { const m = /^(pick|meal):([\w,]{2,600})$/.exec(h); if (m) { const ids = m[2].split(',').filter(id => PBY[id]); if (ids.length) { picked = { ids, meal: m[1] === 'meal' }; h = PBY[ids[0]].r; if (!S.lang) l = 'ko'; if (!S.trip.kind) S.trip.kind = isOv(h) ? 'ov' : 'kr'; } else h = ''; } }
  let mbtiPlan = null;   // 2026-12-18 MBTI 여행 성향 테스트 '떠몽이 일정'을 그대로 K링크 일정으로: #mbti:<지역>:<MBTI>:<인원>:<1일차 id,id~2일차 id,id>
  { const m = /^mbti:([a-z_]+):([EI][SN][TF][JP]):(\d):([\w,~]+)$/.exec(h); if (m && REGIONS[m[1]]) { h = m[1]; mbtiPlan = { r: m[1], mbti: m[2], ppl: +m[3], days: m[4].split('~').map(d => d.split(',').filter(id => PBY[id] && PBY[id].r === m[1])).filter(d => d.length) }; if (!mbtiPlan.days.length) mbtiPlan = null; } }
  if (mbtiPlan) { if (!S.lang) l = 'ko'; if (!S.trip.kind) S.trip.kind = 'kr'; }   // 여행 가이드 'K링크에서 이 코스 담기'(i261113-01)
  if (course) { if (!S.lang) l = 'ko'; if (!S.trip.kind && !isOv(h)) S.trip.kind = 'kr'; }   // 한국어 여행 가이드에서 왔으면 한국어 · 국내 여행으로 시작
  if ((REGIONS[h] && isOv(h)) || h === 'overseas' || (PBY[h] && isOv(PBY[h].r))) S.trip.kind = 'ov';
  if (REGIONS[h]) { S.seenIntro = true; S.ui.lvl = 'region'; S.ui.r = h; S.ui.scope = isOv(h) ? 'ov' : 'kr'; }
  else if (h === 'overseas') { S.seenIntro = true; S.ui.scope = 'ov'; }
  else if (h === 'korea') { S.seenIntro = true; S.ui.scope = 'kr'; if (!S.trip.kind) S.trip.kind = 'kr'; }   // 2026-12-14 메인 배너 '국내 전체'
  else if (PBY[h]) { S.seenIntro = true; S.ui.lvl = 'region'; S.ui.r = PBY[h].r; S.ui.scope = isOv(PBY[h].r) ? 'ov' : 'kr'; S.ui.sel = h; }   // 여행 가이드 '명소 안내'에서 바로 이 장소로
  /* 2026-12-24 글에서 장소·지역 링크로 왔으면 지난번에 보던 탭(마이 여행 등)이 아니라 그 장소를 연다. 새로고침·앞뒤 이동은 보던 화면 그대로 */
  { const nt = (performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {};
    if ((PBY[h] || REGIONS[h]) && !course && !goPlan && !picked && !mbtiPlan && (!nt.type || nt.type === 'navigate')) { S.ui.tab = 'map'; if (PBY[h]) { S.ui.filter = 'all'; S.ui.sheet = 'half'; try { const u = new URL(document.referrer); if (u.host === location.host && !u.pathname.startsWith('/klink')) NAVB.entry = h; } catch (e) {} } else S.ui.sel = null; } }
  setLang(l); v2First(); setKindTimes(S.trip, tripKind()); buildShell();
  if (S._replan) { delete S._replan; if (S.saved.length) { try { S.plan = generatePlan(); } catch (e) { S.plan = null; } } persist(); }
  if (S.plan && S.plan.days && S.plan.days.some(d => d.stops.some(x => x.id && !PBY[x.id]))) S.plan = S.saved.length ? generatePlan() : null;
  loadAround(() => { if (S.ui.tab !== 'saved') renderPanel(); try { renderStage(true); } catch (e) {}
    if (goPlan) { const g = goPlan; goPlan = null; try { const k = v3Fresh(); if (k) { S.trip.people = g.ppl; if (g.won) S.trip.money = g.won; const cs = ((aroundRegion(g.r) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
      if (cs.length) { let b = 0; cs.forEach((c, i) => { if (Math.abs(crsDays(c).length - g.n - 1) < Math.abs(crsDays(cs[b]).length - g.n - 1)) b = i; }); loadCourse(g.r + ':' + b); } else { S.trip.end = addDays(S.trip.start, g.n); persist(); openRegion(g.r); } track('klink_from_calc', { region: g.r }); v3Kept(k); } } catch (e) { console.error(e); } try { history.replaceState(null, '', '#' + g.r); } catch (e) {} }
    if (picked) { const g = picked; picked = null; wayReady([PBY[g.ids[0]].r], () => { try { pickTrip(g.ids, g.meal); } catch (e) { console.error(e); } }); try { history.replaceState(null, '', '#' + h); } catch (e) {} }
    if (course) { const c = course; course = null; wayReady([c.split(':')[0]], () => { try { loadCourse(c); if (cDate && S.plan) { const was = JSON.parse(JSON.stringify(S.trip)), n = tripDates().length; S.trip.start = cDate; S.trip.end = addDays(cDate, n - 1); S.trip.pick = 1; S.trip.nd = 0; v3Redate(was); persist(); renderAll(true); } } catch (e) { console.error(e); } }); } });   // 2026-12-23 글의 '이 코스 담기' 링크: 코스 자료를 받은 뒤에 담는다(전에는 자료보다 먼저 불려 지역만 열렸다)
  renderChrome(); renderPanel(); safeStage();
  if (course) { try { history.replaceState(null, '', '#' + h); } catch (e) {} }
  if (mbtiPlan) { try { const k = v3Fresh(); if (k) { loadMbtiPlan(mbtiPlan); v3Kept(k); } } catch (e) { console.error(e); } try { history.replaceState(null, '', '#' + h); } catch (e) {} }
  { const pre = () => (window.requestIdleCallback || (f => setTimeout(f, 300)))(() => klLibs()); document.readyState === 'complete' ? pre() : window.addEventListener('load', pre); }   // K5: 화면이 다 뜬 뒤 지도 도구를 미리 받아 지도 탭도 바로 열리게
  if (v3Splash()) v2Splash();   // 2026-12-19 대표: 인트로는 이 기기에서 처음 한 번만, 사이트 안에서 오가면 안 나옴 (2026-12-07 리디자인: 첫 안내 창 대신 시작 화면 (2026-12-14: 열 때마다)
  if (RESTORED && S.saved.length) toast(KL_UX().resumed(S.saved.length));
  Share.boot(); coBoot();
}
document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
  let u; try { u = new URL(a.getAttribute('href'), location.href); } catch (x) { return; }
  if (!/(^|\.)aroundtool\.com$/.test(u.hostname) || u.pathname.startsWith('/klink/')) return;
  const f = u.pathname.replace(/^\//, ''), kind = /_calculator\.html$/.test(f) || f === 'tools.html' ? 'calculator' : /^guide[-_]/.test(f) ? 'guide' : /^travel[-.]/.test(f) ? 'travel' : /^season/.test(f) ? 'season' : /^(shop|connect)/.test(f) ? 'recommend' : /\.html$/.test(f) ? 'food' : 'other';
  track('klink_out', { kind });
}, true);
const _renderAll0 = renderAll;
renderAll = function (keep) { renderChrome(); renderPanel(); safeStage(); };
/* 2026-12-14 가볍게: 해외 장소(places-ov.json)가 필요한 시작이면 받은 뒤 init, 아니면 바로 init 하고 뒤에서 받는다 */
function ovNeeded() {
  if (OV_READY) return false;
  { const m = /^#(?:pick|meal):([\w,]+)$/.exec(location.hash || ''); if (m && m[1].split(',').some(id => !PBY[id])) return true; if (m) return false; }
  const h = (location.hash || '').slice(1).replace(/^course-(.+)-\d+$/, '$1').replace(/^go:([a-z_]+):.*$/, '$1');
  if (h === 'overseas' || (REGIONS[h] && isOv(h)) || (h && !PBY[h] && !REGIONS[h] && /_/.test(h))) return true;
  if (/[?&](trip|co)=/.test(location.search)) return true;
  if (S.ui && (S.ui.scope === 'ov' || (S.ui.r && isOv(S.ui.r)))) return true;
  const ids = [...(S.saved || []), ...(S.order || [])];
  if (S.plan && S.plan.days) for (const d of S.plan.days) { if (isOv(d.r)) return true; for (const x of d.stops || []) if (x.id) ids.push(x.id); }
  for (const t of (Array.isArray(S.trips) ? S.trips : [])) ids.push(...(t.saved || []));
  return ids.some(id => !PBY[id]);
}
function boot() {
  if (ovNeeded()) { let done = false; const t = setTimeout(() => { if (!done) { done = true; init(); } }, 8000); ovLoad(() => { if (!done) { done = true; clearTimeout(t); init(); } else { try { renderAll(); } catch (e) {} } }); }
  else { init(); ovLoad(() => { try { renderAll(); } catch (e) {} }); }
}
/* 받기 전에 해외로 가는 동작은 받은 뒤 이어서 한다 */
{
  const gate = (obj, fn, need) => { const o = obj[fn]; if (typeof o !== 'function') return; obj[fn] = function (...a) { if (!OV_READY && need(...a)) { ovLoad(() => o.apply(this, a)); return; } return o.apply(this, a); }; };
  gate(window, 'openRegion', r => isOv(r));
  gate(window, 'openKorea', v => v === 'ov' || (v == null && S.ui.scope === 'ov'));
  gate(ACT, 'v2scope', v => v === 'ov');
  gate(ACT, 'trips', () => true);
  gate(ACT, 'scope', v => v === 'ov');
  gate(ACT, 'region', r => isOv(r));
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
