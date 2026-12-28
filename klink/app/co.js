'use strict';
/* ---------- 친구와 같이 고치기 (2026-12-23 대표 컨펌 K16-가) ----------
   링크: https://www.aroundtool.com/klink/?co=<8자리>   서버: workers/api/src/co.js
   S.co = {id, u(내 표시), n(내 이름), key(만든 사람만), v, rev, sig} — 여행마다 따로 갖는다(TRIP_KEYS).
   고치면 1.2초 뒤 올리고, 보고 있는 동안 5초마다 새 내용이 있는지 묻는다. 둘이 동시에 고치면 coMerge 로 둘 다 살린다.
   개인정보처리방침 7일 전 공지에 맞춰 2026-12-30 0시(한국)부터 보인다. 그 전 시험은 ?cotest=1 */
const CO_FROM = Date.UTC(2026, 11, 29, 15);
try { if (/[?&]cotest=1/.test(location.search)) sessionStorage.setItem('klink-cotest', '1'); } catch (e) {}
const coOn = () => { if (Date.now() >= CO_FROM) return true; try { return sessionStorage.getItem('klink-cotest') === '1'; } catch (e) { return false; } };
const CO_COL = ['#1D4ED8', '#C2410C', '#0B7A53', '#7C3AED', '#B4236B', '#0E7490', '#8A5A00', '#475569'];
const CO = { id: null, base: null, doc: null, act: Date.now(), last: 0, busy: 0, again: 0, off: 0, t: null, ops: null };
/* 받침에 맞춰 을/를 */
const eul = w => { const c = String(w).replace(/[)\]\s'"]+$/, '').slice(-1).charCodeAt(0); return c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 ? '을' : '를'; };
const CO_T = {
  ko: { send: '친구에게 보내기', view: '보기만', viewS: '지금 일정을 그대로 보여 줘요', co: '같이 고치기', coS: '친구도 장소를 넣고 순서를 바꿔요', me: '내 이름', go: '링크 보내기', busy: '링크 만드는 중…', needN: '이름을 넣어 주세요',
    made: '같이 고치는 링크예요', madeS: '친구는 이름만 넣으면 바로 고칠 수 있어요. 링크가 있으면 누구나 들어오니 같이 가는 친구에게만 보내세요.', join: l => `${l},<br>같이 짜 볼까요?`, joinS: '이름은 이 일정을 같이 보는 사람에게만 보여요', enter: '들어가기', yourN: '이름 또는 별명',
    bar: n => n < 2 ? '친구를 기다리는 중' : (({ 2: '둘이', 3: '셋이', 4: '넷이' })[n] || `${n}명이`) + ' 같이 짜는 중', inv: '초대', ask: '같이 짜려면 이름을 넣어 주세요', askB: '이름 넣기', off: '연결되면 이어서 맞춰요', log: '바뀐 내용', undo: '되돌리기', undone: '되돌렸어요', same: '이미 되돌려져 있어요', old: '너무 오래된 내용이라 되돌릴 수 없어요',
    end: '같이 고치기 끝내기', endQ: '정말 끝낼까요? 일정은 그대로 남아요', leave: '나가기', leaveQ: '정말 나갈까요? 일정은 그대로 남아요', ended: '같이 고치기가 끝났어요. 일정은 그대로 있어요', gone: '끝났거나 없는 링크예요', full: '12명까지 같이 고칠 수 있어요', fail: '연결하지 못했어요. 잠시 뒤 다시 눌러 주세요', who: n => `${n}님이 `, some: '친구',
    now: '방금', min: n => `${n}분 전`, joined: '님이 들어왔어요',
    op: { add: (p, o) => o.c > 1 ? `${p} 등 ${o.c}곳을 넣었어요` : `${p}${eul(p)} 넣었어요`, del: (p, o) => o.c > 1 ? `${p} 등 ${o.c}곳을 뺐어요` : `${p}${eul(p)} 뺐어요`, mv: (p, o) => `${p}${eul(p)} ${o.d}일로 옮겼어요`, ord: (p, o) => `${o.d}일 순서를 바꿨어요`, date: () => '날짜를 바꿨어요', ppl: () => '인원을 바꿨어요', stay: () => '숙소를 바꿨어요', fix: () => '일정을 정했어요', unfix: () => '정한 일정을 풀었어요', new: () => '일정을 새로 짰어요', etc: () => '일정을 고쳤어요', undo: () => '바뀐 내용을 되돌렸어요', make: () => '일정을 만들었어요', join: () => '들어왔어요' } },
  en: { send: 'Send to friends', view: 'View only', viewS: 'Shows the plan as it is now', co: 'Edit together', coS: 'Friends can add places and change the order', me: 'Your name', go: 'Send link', busy: 'Creating link…', needN: 'Please enter a name',
    made: 'Your edit-together link', madeS: 'Friends just enter a name to start editing. Anyone with the link can join, so send it only to people you travel with.', join: l => `${l}<br>Plan it together?`, joinS: 'Only people editing this plan see your name', enter: 'Join', yourN: 'Name or nickname',
    bar: n => n < 2 ? 'Waiting for friends' : `${n} people planning`, inv: 'Invite', ask: 'Enter a name to edit together', askB: 'Enter name', off: 'Will sync when online', log: 'Changes', undo: 'Undo', undone: 'Undone', same: 'Already undone', old: 'Too old to undo',
    end: 'Stop editing together', endQ: 'Stop now? Everyone keeps the plan', leave: 'Leave', leaveQ: 'Leave now? You keep the plan', ended: 'Editing together has ended. Your plan is still here', gone: 'This link has ended or does not exist', full: 'Up to 12 people can edit together', fail: 'Could not connect. Please try again shortly', who: n => `${n}: `, some: 'Friend',
    now: 'just now', min: n => `${n} min ago`, joined: ' joined',
    op: { add: (p, o) => o.c > 1 ? `added ${p} and ${o.c - 1} more` : `added ${p}`, del: (p, o) => o.c > 1 ? `removed ${p} and ${o.c - 1} more` : `removed ${p}`, mv: (p, o) => `moved ${p} to day ${o.d}`, ord: (p, o) => `reordered day ${o.d}`, date: () => 'changed the dates', ppl: () => 'changed the group size', stay: () => 'changed the stay', fix: () => 'confirmed the plan', unfix: () => 'reopened the plan', new: () => 'rebuilt the plan', etc: () => 'edited the plan', undo: () => 'undid a change', make: () => 'created the plan', join: () => 'joined' } },
  zh: { send: '发给朋友', view: '仅查看', viewS: '显示当前行程', co: '一起编辑', coS: '朋友也可以添加地点、调整顺序', me: '我的名字', go: '发送链接', busy: '正在生成链接…', needN: '请输入名字',
    made: '一起编辑的链接', madeS: '朋友输入名字即可编辑。有链接的人都能加入，请只发给同行的朋友。', join: l => `${l}<br>一起规划吧？`, joinS: '名字仅对一起编辑的人可见', enter: '加入', yourN: '名字或昵称',
    bar: n => n < 2 ? '正在等待朋友' : `${n}人正在一起规划`, inv: '邀请', ask: '输入名字即可一起编辑', askB: '输入名字', off: '联网后自动同步', log: '修改记录', undo: '撤销', undone: '已撤销', same: '已经撤销过了', old: '时间太久，无法撤销',
    end: '结束一起编辑', endQ: '确定结束？行程会保留', leave: '退出', leaveQ: '确定退出？行程会保留', ended: '一起编辑已结束，行程仍保留', gone: '链接已结束或不存在', full: '最多 12 人一起编辑', fail: '连接失败，请稍后再试', who: n => `${n}：`, some: '朋友',
    now: '刚刚', min: n => `${n} 分钟前`, joined: ' 加入了',
    op: { add: (p, o) => o.c > 1 ? `添加了${p}等 ${o.c} 处` : `添加了${p}`, del: (p, o) => o.c > 1 ? `删除了${p}等 ${o.c} 处` : `删除了${p}`, mv: (p, o) => `把${p}移到第 ${o.d} 天`, ord: (p, o) => `调整了第 ${o.d} 天的顺序`, date: () => '修改了日期', ppl: () => '修改了人数', stay: () => '修改了住宿', fix: () => '确定了行程', unfix: () => '取消了确定', new: () => '重新生成了行程', etc: () => '修改了行程', undo: () => '撤销了一处修改', make: () => '创建了行程', join: () => '加入了' } },
  ja: { send: '友だちに送る', view: '見るだけ', viewS: '今の日程をそのまま見せます', co: 'いっしょに編集', coS: '友だちも場所を足したり順番を変えられます', me: '自分の名前', go: 'リンクを送る', busy: 'リンクを作成中…', needN: '名前を入れてください',
    made: 'いっしょに編集するリンクです', madeS: '友だちは名前を入れるだけで編集できます。リンクを知っている人は誰でも入れるので、いっしょに行く友だちだけに送ってください。', join: l => `${l}<br>いっしょに計画しませんか？`, joinS: '名前はいっしょに編集する人にだけ見えます', enter: '参加する', yourN: '名前・ニックネーム',
    bar: n => n < 2 ? '友だちを待っています' : `${n}人で計画中`, inv: '招待', ask: '名前を入れるといっしょに編集できます', askB: '名前を入れる', off: 'つながったら同期します', log: '変更内容', undo: '元に戻す', undone: '元に戻しました', same: 'すでに元に戻っています', old: '古い変更のため戻せません',
    end: 'いっしょに編集を終える', endQ: '終えますか？日程は残ります', leave: '抜ける', leaveQ: '抜けますか？日程は残ります', ended: 'いっしょに編集が終わりました。日程は残っています', gone: '終了したか存在しないリンクです', full: '12人までいっしょに編集できます', fail: '接続できませんでした。少し後でもう一度お試しください', who: n => `${n}さんが`, some: '友だち',
    now: 'たった今', min: n => `${n}分前`, joined: 'さんが参加しました',
    op: { add: (p, o) => o.c > 1 ? `${p}など${o.c}か所を追加しました` : `${p}を追加しました`, del: (p, o) => o.c > 1 ? `${p}など${o.c}か所を外しました` : `${p}を外しました`, mv: (p, o) => `${p}を${o.d}日目に移しました`, ord: (p, o) => `${o.d}日目の順番を変えました`, date: () => '日付を変えました', ppl: () => '人数を変えました', stay: () => '宿を変えました', fix: () => '日程を確定しました', unfix: () => '確定を解除しました', new: () => '日程を作り直しました', etc: () => '日程を編集しました', undo: () => '変更を元に戻しました', make: () => '日程を作りました', join: () => '参加しました' } }
};
const coT = () => CO_T[S.lang] || CO_T.en;
const coUrl = id => shBase() + '?co=' + id;
const coName = v => String(v || '').replace(/[<>"'`&\\{}\[\]\n\r\t]/g, '').replace(/\s+/g, ' ').trim().slice(0, 10);
const J = x => JSON.stringify(x === undefined ? null : x), cp = x => x === undefined ? undefined : JSON.parse(JSON.stringify(x));
/* 이 기기에 기억: 링크마다 내 표시·이름·끝내기 열쇠 (최근 10개) */
const coMem = { all() { try { return JSON.parse(localStorage.getItem('klink-co') || '{}') || {}; } catch (e) { return {}; } },
  put(c) { const m = this.all(); delete m[c.id]; m[c.id] = { u: c.u, n: c.n, key: c.key }; const k = Object.keys(m); while (k.length > 10) delete m[k.shift()]; try { localStorage.setItem('klink-co', JSON.stringify(m)); } catch (e) {} },
  del(id) { const m = this.all(); delete m[id]; try { localStorage.setItem('klink-co', JSON.stringify(m)); } catch (e) {} } };
async function coReq(m, path, b) {
  const r = await fetch(SHARE_API + '/co' + path, { method: m, cache: 'no-store', headers: b ? { 'Content-Type': 'application/json' } : {}, body: b ? JSON.stringify(b) : undefined });
  let j = {}; try { j = await r.json(); } catch (e) {} return { s: r.status, ok: r.ok, j };
}

/* ---------- 일정 한 벌: 꺼내기 · 다듬기 · 견주기 ---------- */
function coSnap() { const s = Share.snapshot(); return coNorm({ trip: s.trip, saved: s.saved, order: s.order, stayOv: S.stayOv, course: s.course, my: s.my, plan: S.plan }); }
/* 남이 보낸 값이므로 글자를 거르고, 모르는 장소·지역은 뺀다 */
function coClean(x, d = 0) {
  if (d > 8) return null; if (typeof x === 'string') return x.replace(/[<>"`]/g, '').slice(0, 200); if (typeof x === 'number') return Number.isFinite(x) ? x : 0; if (typeof x === 'boolean' || x == null) return x == null ? null : x;
  if (Array.isArray(x)) return x.slice(0, 300).map(v => coClean(v, d + 1)); const o = {}; for (const k of Object.keys(x).slice(0, 300)) if (/^[\w가-힣.:-]{1,60}$/.test(k) && k !== '__proto__') o[k] = coClean(x[k], d + 1); return o;
}
function coNorm(sn) {
  const s = cp(sn), out = {}, isD = v => /^\d{4}-\d{2}-\d{2}$/.test(v || ''); const my = {}; for (const [k, v] of Object.entries(s.my || {})) if (/^my_\w{4,20}$/.test(k)) my[k] = v; out.my = my; myReg(my);
  const t = coClean(s.trip || {}), b = DEFAULT().trip; out.trip = Object.assign(b, t); if (!isD(out.trip.start) || !isD(out.trip.end)) { out.trip.start = S.trip.start; out.trip.end = S.trip.end; }
  out.saved = [...new Set((s.saved || []).filter(id => PBY[id]))]; out.order = (s.order || []).filter(r => REGIONS[r]); out.stayOv = coClean(s.stayOv || {}); out.course = s.course ? coClean(s.course) : null; out.plan = null;
  const p = s.plan; if (p && Array.isArray(p.days) && p.days.length && p.days.every(d => d && isD(d.date) && REGIONS[d.r])) {
    const q = coClean(Object.assign({}, p, { sig: null, days: null })); q.stays = q.stays || {}; q.unsched = (q.unsched || []).filter(u => u && PBY[u.id]);
    q.days = p.days.slice(0, 40).map(d => { const o = coClean(Object.assign({}, d, { stops: null })); o.stops = (Array.isArray(d.stops) ? d.stops : []).map(x => coClean(x)).filter(x => x && (x.k === 'place' || x.k === 'meal') && (x.id ? PBY[x.id] : x.k === 'meal')); return o; }); out.plan = q; }
  return out;
}
const coSig = s => J([s.trip, [...s.saved].sort(), s.order, s.stayOv, Object.keys(s.my || {}).sort(), s.plan ? [s.plan.days.map(d => { const o = [d.date, d.r, d.stops.map(x => [x.k, x.id || 0, x.slot || 0, x.at || 0])]; if (d.sp) o.push(d.sp, d.stops.map(x => x.sp || 0)); return o; }), s.plan.stays, !!s.plan.fixed] : 0]);
const coHash = t => { let h = 5381; for (let i = 0; i < t.length; i++) h = (h * 33 ^ t.charCodeAt(i)) >>> 0; return h.toString(36); };
/* 날짜 안의 칸 이름표: 장소는 id, 빈 식사 칸은 '_날짜번호_끼니' */
const coKeys = p => { const m = new Map(); if (p) p.days.forEach((d, i) => { const n = {}; d.stops.forEach((x, j) => { let k = x.id; if (!k) { const b = `_${i}_${x.slot || 'x'}`; n[b] = (n[b] || 0) + 1; k = b + n[b]; } if (!m.has(k)) m.set(k, { d: i, j, x, k }); }); }); return m; };
const coShape = p => p ? J(p.days.map(d => [d.date, d.r])) : '';
/* 셋을 합친다: base 에서 mine 으로 바뀐 것만 뽑아 theirs 위에 얹는다. 되돌리기도 같은 방법(base=바뀐 뒤, mine=바뀌기 전) */
function coMerge(B, M, T) {
  if (coSig(M) === coSig(B)) return cp(T); if (coSig(T) === coSig(B)) return cp(M);
  const R = cp(T), kw = (b, m, t) => { const o = Object.assign({}, t); for (const k of new Set([...Object.keys(b || {}), ...Object.keys(m || {})])) if (J((b || {})[k]) !== J((m || {})[k])) { if ((m || {})[k] === undefined) delete o[k]; else o[k] = m[k]; } return o; };
  R.trip = kw(B.trip, M.trip, T.trip); R.stayOv = kw(B.stayOv, M.stayOv, T.stayOv); R.my = Object.assign({}, T.my, M.my); if (J(B.course) !== J(M.course)) R.course = M.course;
  const bs = new Set(B.saved), ms = new Set(M.saved); R.saved = [...new Set([...T.saved.filter(id => !(bs.has(id) && !ms.has(id))), ...M.saved.filter(id => !bs.has(id))])];
  if (J(B.order) !== J(M.order)) R.order = [...M.order, ...T.order.filter(r => !M.order.includes(r) && !B.order.includes(r))];
  if (!M.plan || !T.plan || !B.plan) { if (!!M.plan !== !!B.plan) R.plan = cp(M.plan); return R; }
  let P = T.plan, from = B.plan, to = M.plan; if (coShape(M.plan) !== coShape(B.plan)) { P = M.plan; from = B.plan; to = T.plan; }   // 날짜 수가 바뀐 쪽을 바탕으로 삼고 다른 쪽이 고친 것을 얹는다
  const res = cp(P), a = coKeys(from), z = coKeys(to), nd = res.days.length, at = () => coKeys(res);
  const rm = k => { const h = at().get(k); if (h) res.days[h.d].stops.splice(h.j, 1); };
  const put = (k, h) => { const d = Math.min(h.d, nd - 1), seq = [...z.values()].filter(v => v.d === h.d).sort((p, q) => p.j - q.j), i = seq.findIndex(v => v.k === k); let pos = 0; const now = at(); for (let j = i - 1; j >= 0; j--) { const p = now.get(seq[j].k); if (p && p.d === d) { pos = p.j + 1; break; } } res.days[d].stops.splice(pos, 0, cp(h.x)); };
  for (const [k, h] of a) if (!z.has(k)) rm(k);
  for (const [k, h] of z) { const o = a.get(k), now = at(); if (!o) { if (!now.has(k)) put(k, h); } else if (o.d !== h.d) { if (now.has(k)) { rm(k); put(k, h); } } else if (J(o.x) !== J(h.x)) { const p = now.get(k); if (p) res.days[p.d].stops[p.j] = cp(h.x); } }
  for (let d = 0; d < nd; d++) { const seq = (m, o) => [...m.values()].filter(v => v.d === d && o.has(v.k) && o.get(v.k).d === d).sort((p, q) => p.j - q.j).map(v => v.k), s1 = seq(a, z), s2 = seq(z, a); if (J(s1) === J(s2)) continue;   // 그날 순서만 바뀐 것
    const now = at(), hit = [...now.values()].filter(v => v.d === d && s2.includes(v.k)).sort((p, q) => p.j - q.j), slots = hit.map(v => v.j), want = s2.filter(k => hit.some(v => v.k === k)), xs = want.map(k => now.get(k).x); slots.forEach((j, i) => { res.days[d].stops[j] = xs[i]; }); }
  for (let d = 0; d < nd; d++) { const f = (from.days[d] || {}).sp, g = (to.days[d] || {}).sp; if (J(f || 0) !== J(g || 0)) { if (g) res.days[d].sp = cp(g); else delete res.days[d].sp; } }   /* K108 따로 다니기 */
  res.stays = kw(from.stays, to.stays, P.stays); if (!!from.fixed !== !!to.fixed) { if (to.fixed) res.fixed = to.fixed; else delete res.fixed; }
  const inn = new Set([...at().keys()]), fu = new Set((from.unsched || []).map(u => u.id)), tu = new Set((to.unsched || []).map(u => u.id));
  res.unsched = [...(P.unsched || []).filter(u => !(fu.has(u.id) && !tu.has(u.id))), ...(to.unsched || []).filter(u => !fu.has(u.id))].filter((u, i, L) => !inn.has(u.id) && R.saved.includes(u.id) && L.findIndex(v => v.id === u.id) === i);
  R.plan = res; return R;
}
/* 무엇이 바뀌었는지: 짧은 기록 (서버에는 종류·장소만 간다) */
function coDiff(B, M) {
  const out = [], nm = id => ((PBY[id] && PBY[id].n.ko) || '').replace(/\s*\([^)]*\)$/, ''), a = coKeys(B.plan), z = coKeys(M.plan), real = m => [...m.values()].filter(h => h.x.id && !h.x.sug);
  const had = new Set([...B.saved, ...real(a).map(h => h.k)]), has = new Set([...M.saved, ...real(z).map(h => h.k)]);
  const add = [...has].filter(id => !had.has(id)), del = [...had].filter(id => !has.has(id)); const one = (k, L) => { if (L.length) out.push({ k, id: L[0], t: nm(L[0]), c: L.length }); };
  one('add', add); one('del', del);
  if (J([B.trip.start, B.trip.end]) !== J([M.trip.start, M.trip.end])) out.push({ k: 'date' }); if (B.trip.people !== M.trip.people) out.push({ k: 'ppl' });
  if (B.plan && M.plan && coShape(B.plan) === coShape(M.plan)) {
    const nw = B.plan.created !== M.plan.created; if (nw && !out.length) out.push({ k: 'new' });
    if (!nw) { const mv = real(z).filter(h => a.has(h.k) && a.get(h.k).d !== h.d); mv.slice(0, 1).forEach(h => out.push({ k: 'mv', id: h.k, t: nm(h.k), d: h.d + 1 }));
      if (!mv.length) for (let d = 0; d < M.plan.days.length; d++) { const q = (m, o) => real(m).filter(h => h.d === d && o.has(h.k) && o.get(h.k).d === d).sort((x, y) => x.j - y.j).map(h => h.k); if (J(q(a, z)) !== J(q(z, a))) { out.push({ k: 'ord', d: d + 1 }); break; } }
      const plain = real(z).filter(h => !a.has(h.k) && had.has(h.k)), gone = real(a).filter(h => !z.has(h.k) && has.has(h.k)); if (plain.length && !add.length) one('add', plain.map(h => h.k)); if (gone.length && !del.length) one('del', gone.map(h => h.k)); }
    if (J(B.plan.stays) !== J(M.plan.stays)) out.push({ k: 'stay' }); if (!!B.plan.fixed !== !!M.plan.fixed) out.push({ k: M.plan.fixed ? 'fix' : 'unfix' });
  } else if (!!B.plan !== !!M.plan && !out.length) out.push({ k: M.plan ? 'new' : 'etc' });
  return out.length ? out.slice(0, 4) : [{ k: 'etc' }];
}
const coOpT = ops => { const t = coT(), one = o => (t.op[o.k] || t.op.etc)(o.id && PBY[o.id] && (S.lang !== 'ko' || !o.t) ? pn(o.id) : o.t || t.some, o); return (ops || []).slice(0, 2).map(one).join(' · '); };

/* ---------- 맞추기 ---------- */
const coLive = () => !!(S.co && S.co.id && S.co.u);
const coBlocked = () => !!document.querySelector('.scrim,.menu,.k-dragging') || (() => { const a = document.activeElement; return !!(a && pin && pin.contains(a) && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)); })();
const _persistCo = persist;
persist = function () { _persistCo.apply(this, arguments); if (coLive()) { CO.act = Date.now(); clearTimeout(CO.t); CO.t = setTimeout(coSync, 1200); } };
function coApply(n) {
  const ps = n.plan ? cp(n.plan) : null; S.my = Object.assign({}, S.my, n.my); myReg(S.my); S.trip = cp(n.trip); S.saved = n.saved.slice(); S.order = n.order.slice(); S.stayOv = cp(n.stayOv); S.course = cp(n.course); savedRegions();
  S.plan = ps; if (ps) ps.sig = planSig(); S.ui.day = ps ? clamp(S.ui.day || 0, 0, ps.days.length - 1) : 0;
}
function coKeep(doc) { CO.doc = doc; CO.id = S.co.id; S.co.v = doc.v; S.co.rev = doc.rev; S.co.sig = coHash(coSig(CO.base)); _persistCo(); }
function coDraw() { if (S.ui.tab === 'plan' || S.ui.tab === 'mine') { const y = pin.scrollTop; renderAll(true); pin.scrollTop = y; } else renderChrome(); }
/* 서버 내용을 받아 내 화면에 얹는다 */
function coGot(doc, base) {
  const mine = coSnap(), theirs = coNorm(doc.snap), next = coMerge(base || CO.base || theirs, mine, theirs), was = CO.doc ? CO.doc.rev : S.co.rev || doc.rev, ppl = CO.doc ? CO.doc.people.map(p => p.u) : null;
  const news = (doc.log || []).filter(l => l.r > was && l.u !== S.co.u && l.r > 1), chg = coSig(next) !== coSig(mine);
  if (chg) coApply(next); CO.base = theirs; coKeep(doc);
  const nw = ppl ? doc.people.filter(p => !ppl.includes(p.u) && p.u !== S.co.u) : [];
  if (chg || news.length || nw.length || !ppl || (ppl && ppl.length !== doc.people.length)) coDraw();
  if (news.length) { CO.act = Date.now(); const l = news[news.length - 1]; coToast(coWho(l.u) + coOpT(l.ops), l.r); } else if (nw.length) coToast(nw[0].n + coT().joined);
}
function coWho(u) { const p = CO.doc && CO.doc.people.find(q => q.u === u); return coT().who(p ? p.n : coT().some); }
async function coSync() {
  clearTimeout(CO.t); if (!coLive()) return; if (CO.busy) { CO.again = 1; return; } if (coBlocked()) { CO.t = setTimeout(coSync, 1500); return; }
  CO.busy = 1; const me = S.co, id = me.id, still = () => S.co === me || (S.co && S.co.id === id && S.co.u);
  try {
    if (CO.id !== id || !CO.base) {   // 이 여행을 처음 열었거나 다른 여행에서 돌아옴
      const r = await coReq('GET', '/' + id); if (!still()) return; if (r.s === 404) { coGone(); return; } if (!r.ok) throw 0;
      const mine = coSnap(); let base = null;
      if (S.co.sig && coHash(coSig(mine)) !== S.co.sig) { base = coNorm(r.j.snap); if (S.co.rev && S.co.rev !== r.j.rev) { const h = await coReq('GET', `/${id}/at/${S.co.rev}`); if (!still()) return; base = h.ok ? coNorm(h.j.snap) : mine; } }
      if (!r.j.people.some(p => p.u === S.co.u)) { const q = await coReq('POST', `/${id}/join`, { n: S.co.n || coT().some }); if (!still()) return; if (q.ok) { S.co.u = q.j.u; coMem.put(S.co); Object.assign(r.j, q.j); } }
      CO.doc = null; coGot(r.j, base || mine); CO.off = 0;
    }
    const mine = coSnap(), sig = coSig(mine);
    if (sig !== coSig(CO.base)) {
      const ops = CO.ops || coDiff(CO.base, mine), by = Object.assign({}, CO.doc.by), had = new Set([...CO.base.saved, ...coKeys(CO.base.plan).keys()]), has = new Set([...mine.saved, ...coKeys(mine.plan).keys()]);
      for (const k of has) if (!had.has(k) && k[0] !== '_') by[k] = S.co.u; for (const k of Object.keys(by)) if (!has.has(k)) delete by[k]; CO.ops = null;
      const r = await coReq('PUT', '/' + id, { rev: CO.doc.rev, u: S.co.u, snap: mine, ops, by }); if (!still()) return;
      if (r.ok) { const old = CO.doc; CO.base = mine; coKeep({ v: r.j.v, rev: r.j.rev, snap: mine, people: r.j.people, by: r.j.by, log: r.j.log }); if (J(old.by) !== J(r.j.by) || old.people.length !== r.j.people.length) { if (!coBlocked()) coDraw(); } if (!CO.said) { CO.said = 1; track('klink_co_edit', { people: r.j.people.length }); } }
      else if (r.s === 409 && r.j.snap) { CO.ops = ops[0].k === 'undo' ? ops : null; if (coBlocked()) CO.again = 1; else coGot(r.j); CO.again = 1; }
      else if (r.s === 404) { coGone(); return; } else if (r.s === 403) CO.id = null; else throw 0;
    } else {
      const r = await coReq('GET', `/${id}?v=${CO.doc.v}`); if (!still()) return; if (r.s === 404) { coGone(); return; } if (!r.ok) throw 0; if (r.j.snap && !coBlocked()) coGot(r.j);
    }
    if (CO.off) { CO.off = 0; coDraw(); }
  } catch (e) { if (e) console.error(e); if (!CO.off && coLive()) { CO.off = 1; if (!coBlocked()) coDraw(); } }
  finally { CO.busy = 0; CO.last = Date.now(); if (CO.again) { CO.again = 0; clearTimeout(CO.t); CO.t = setTimeout(coSync, 250 + Math.random() * 400); } }
}
const coReset = () => { CO.id = null; CO.base = null; CO.doc = null; };   // 계정 기록으로 바뀌었을 때(core.js cloudPull)
setInterval(() => { if (!coLive() || document.hidden || CO.busy) return; const idle = Date.now() - CO.act; if (idle > 9e5) return; if (Date.now() - CO.last >= (idle < 18e4 ? 4500 : 14000)) coSync(); }, 1000);
['pointerdown', 'keydown'].forEach(k => document.addEventListener(k, () => { CO.act = Date.now(); }, { passive: true, capture: true }));
document.addEventListener('visibilitychange', () => { if (!document.hidden && coLive()) { CO.act = Date.now(); coSync(); } });
function coDrop() { const c = S.co; S.co = undefined; coReset(); CO.off = 0; if (c) coMem.del(c.id); _persistCo(); }
function coGone() { coDrop(); coDraw(); toast(coT().ended); }

/* ---------- 화면 ---------- */
const coIni = n => [...String(n || '·')][0].toUpperCase();
const coCol = u => CO_COL[Math.max(0, CO.doc ? CO.doc.people.findIndex(p => p.u === u) : 0) % CO_COL.length];
const coAv = (u, n) => `<i class="co-av" style="background:${coCol(u)}">${esc(coIni(n))}</i>`;
function coBar() {
  if (!S.co) return ''; const t = coT();
  if (!S.co.u) return `<div class="co-bar"><b>${esc(t.ask)}</b><button type="button" class="inv" data-act="coName">${esc(t.askB)}</button></div>`;
  const P = CO.doc && CO.id === S.co.id ? CO.doc.people : [{ u: S.co.u, n: S.co.n }];
  return `<div class="co-bar"><button type="button" class="who" data-act="coLog" aria-label="${esc(t.bar(P.length))} · ${esc(t.log)}"><span class="avs">${P.slice(0, 4).map(p => coAv(p.u, p.n)).join('')}</span><b>${esc(CO.off ? t.off : t.bar(P.length))}</b><em aria-hidden="true">›</em></button><button type="button" class="inv" data-act="coInvite">${esc(t.inv)}</button></div>`;
}
function coTag(id) { if (!coLive() || !CO.doc || CO.id !== S.co.id || CO.doc.people.length < 2) return ''; const p = CO.doc.people.find(q => q.u === CO.doc.by[id]); return p ? `<span class="co-by" style="--k:${coCol(p.u)}">${coAv(p.u, p.n)}${esc(p.n)}</span>` : ''; }
function coToast(msg, r) {
  $$('.co-toast,.toast').forEach(x => x.remove()); const el = document.createElement('div'); el.className = 'co-toast'; el.setAttribute('role', 'status'); el.innerHTML = `<span></span>${r ? `<button type="button">${esc(coT().undo)}</button>` : ''}`; el.querySelector('span').textContent = msg;
  const b = el.querySelector('button'); if (b) b.onclick = () => { el.remove(); coUndo(r); }; document.body.appendChild(el); setTimeout(() => el.remove(), 7000);
}
async function coUndo(r) {
  const t = coT(), id = S.co && S.co.id; if (!coLive() || CO.id !== id) return;
  try { const [a, b] = await Promise.all([coReq('GET', `/${id}/at/${r}`), coReq('GET', `/${id}/at/${r - 1}`)]); if (!coLive() || S.co.id !== id) return; if (!a.ok || !b.ok) { toast(a.s === 410 || b.s === 410 ? t.old : t.fail); return; }
    const mine = coSnap(), next = coMerge(coNorm(a.j.snap), coNorm(b.j.snap), mine); if (coSig(next) === coSig(mine)) { toast(t.same); return; }
    coApply(next); CO.ops = [{ k: 'undo' }]; _persistCo(); coDraw(); toast(t.undone); track('klink_co_undo'); coSync();
  } catch (e) { toast(t.fail); }
}
function coWhen(at) { const t = coT(), m = Math.floor((Date.now() - at) / 6e4), d = new Date(at); if (m < 1) return t.now; if (m < 60) return t.min(m); const h = d.toLocaleTimeString(HTML_LANG[S.lang], { hour: 'numeric', minute: '2-digit' }); return ymd(d) === ymd(new Date()) ? h : `${F.date(ymd(d))} ${h}`; }
ACT.coLog = () => {
  if (!CO.doc) { coSync(); return; } $$('.co-toast').forEach(x => x.remove()); const t = coT(), D = CO.doc, own = !!S.co.key, L = [...D.log].reverse().slice(0, 20);
  openModal(`<h2 class="co-h">${esc(t.log)}</h2><div class="co-log">${L.map(l => { const p = D.people.find(q => q.u === l.u), n = p ? p.n : t.some, can = l.r > 1 && l.r > D.rev - 11; return `<div class="r">${coAv(l.u, n)}<span><b>${esc(coOpT(l.ops))}</b><small>${esc(n)} · ${esc(coWhen(l.at))}</small></span>${can ? `<button type="button" data-r="${l.r}">${esc(t.undo)}</button>` : ''}</div>`; }).join('')}</div>
    <button type="button" class="btn block co-end" id="co-end">${esc(own ? t.end : t.leave)}</button>`, m => {
    $$('[data-r]', m).forEach(b => b.onclick = () => { closeModal(); coUndo(+b.dataset.r); });
    const e = $('#co-end', m); e.onclick = async () => { if (!e.classList.contains('sure')) { e.classList.add('sure'); e.textContent = own ? t.endQ : t.leaveQ; return; } e.disabled = true; const c = S.co;
      try { const r = own ? await coReq('DELETE', '/' + c.id, { key: c.key }) : await coReq('POST', `/${c.id}/leave`, { u: c.u }); if (!r.ok) throw 0; closeModal(); track(own ? 'klink_co_end' : 'klink_co_leave'); coDrop(); coDraw(); toast(t.ended); } catch (x) { e.disabled = false; toast(t.fail); } };
  });
};
/* 링크 보내기 창: 휴대폰은 공유창을 바로 연다 */
function coShow(id) {
  const t = coT(), s = shT(), u = coUrl(id), can = !!navigator.share;
  openModal(`<h2 class="co-h">${esc(t.made)}</h2><p class="co-p">${esc(t.madeS)}</p><input class="txtin" id="sh-url" readonly value="${esc(u)}" onclick="this.select()">
    <div class="co-2">${can ? `<button type="button" class="btn" id="sh-share">${esc(s.share)}</button>` : ''}<button type="button" class="btn ${can ? 'soft' : ''}" id="sh-copy">${esc(s.copy)}</button></div><button type="button" class="btn block ghost" data-close>${esc(T.close)}</button>`, m => {
    $('#sh-copy', m).onclick = async () => { try { await navigator.clipboard.writeText(u); toast(s.copied); } catch (e) { $('#sh-url', m).select(); } track('klink_co_copy'); };
    const go = () => navigator.share({ title: coLabel(), url: u }).then(() => track('klink_co_share')).catch(() => {}), b = $('#sh-share', m); if (b) b.onclick = go; if (b && !isDesk()) setTimeout(go, 60);
  });
}
const coLabel = () => { const ds = S.plan ? S.plan.days : null, R = ds ? [...new Set(ds.map(d => d.r))] : [...new Set(S.saved.map(id => PBY[id].r))]; return `${R.slice(0, 3).map(rn).join(' · ')} ${F.nights(ds ? ds.length : tripDates().length)}`.trim(); };
const coLastName = () => { let n = ''; try { n = localStorage.getItem('klink-co-name') || ''; } catch (e) {} if (!n && MEMBER) { const me = myMe(); n = (me && me.name) || ''; } return coName(n); };
const coSetName = n => { try { localStorage.setItem('klink-co-name', n); } catch (e) {} };
ACT.coInvite = () => { if (coLive()) coShow(S.co.id); };
function coSheet(el) {
  const t = coT(); let mode = 'co'; const o = (k, ic, a, b) => `<button type="button" class="co-op" role="radio" data-k="${k}" aria-checked="${k === mode}"><em aria-hidden="true">${ic}</em><span><b>${esc(a)}</b><small>${esc(b)}</small></span></button>`;
  const eye = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>', pen = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg>';
  openModal(`<h2 class="co-h">${esc(t.send)}</h2><div role="radiogroup" aria-label="${esc(t.send)}">${o('view', eye, t.view, t.viewS)}${o('co', pen, t.co, t.coS)}</div><label class="co-nm" id="co-nm"><span>${esc(t.me)}</span><input class="txtin" id="co-n" maxlength="10" autocomplete="nickname" placeholder="${esc(t.yourN)}" value="${esc(coLastName())}"></label><button type="button" class="btn block co-go" id="co-go">${esc(t.go)}</button>`, m => {
    const inp = $('#co-n', m), go = $('#co-go', m); $$('.co-op', m).forEach(b => b.onclick = () => { mode = b.dataset.k; $$('.co-op', m).forEach(x => x.setAttribute('aria-checked', x === b)); $('#co-nm', m).hidden = mode !== 'co'; });
    inp.onkeydown = e => { if (e.key === 'Enter' && !e.isComposing) go.click(); };
    go.onclick = async () => { if (mode === 'view') { await Share.create(go); return; } const n = coName(inp.value); if (!n) { toast(t.needN); inp.focus(); return; } coSetName(n); go.disabled = true; go.textContent = t.busy;
      try { const snap = coSnap(), r = await coReq('POST', '', { snap, n }); if (r.s === 429) { toast(shT().many); throw 0; } if (!r.ok || !r.j.id) throw 1;
        S.co = { id: r.j.id, u: r.j.u, n, key: r.j.key }; coMem.put(S.co); CO.base = snap; coKeep({ v: r.j.v, rev: r.j.rev, snap, people: r.j.people, by: r.j.by, log: r.j.log }); CO.act = Date.now(); track('klink_co_new', { places: S.saved.length }); coDraw(); coShow(r.j.id);
      } catch (e) { if (e) { console.error(e); toast(t.fail); } go.disabled = false; go.textContent = t.go; } };
  });
}
{ const _st = ACT.shareTrip; ACT.shareTrip = (v, el) => { if (coLive()) { coShow(S.co.id); return; } if (!coOn() || !S.plan) return _st(v, el); coSheet(el); }; }
{ const _d = ACT.v3Del; ACT.v3Del = function (id) { const c = S.ui.delAsk === id ? (id === tripId() ? S.co : (tripList().find(x => x.id === id) || {}).co) : null; const r = _d.apply(this, arguments); if (c && c.u) { coReq('POST', `/${c.id}/leave`, { u: c.u }).catch(() => {}); coMem.del(c.id); } return r; }; }

/* ---------- 친구가 링크로 들어옴 ---------- */
ACT.coName = () => {
  const t = coT(), id = S.co && S.co.id; if (!id) return;
  openModal(`<h2 class="co-h">${t.join(esc(coLabel()))}</h2><input class="txtin co-in" id="co-n" maxlength="10" autocomplete="nickname" aria-label="${esc(t.yourN)}" placeholder="${esc(t.yourN)}" value="${esc(coLastName())}"><button type="button" class="btn block co-go" id="co-go">${esc(t.enter)}</button><p class="co-note">${esc(t.joinS)}</p>`, m => {
    const inp = $('#co-n', m), go = $('#co-go', m); inp.onkeydown = e => { if (e.key === 'Enter' && !e.isComposing) go.click(); };
    go.onclick = async () => { const n = coName(inp.value); if (!n) { toast(t.needN); inp.focus(); return; } coSetName(n); go.disabled = true;
      try { const r = await coReq('POST', `/${id}/join`, { n }); if (r.s === 404) { closeModal(); coGone(); return; } if (r.j.error === 'full') { toast(t.full); go.disabled = false; return; } if (!r.ok) throw 1; if (!S.co || S.co.id !== id) return;
        S.co.u = r.j.u; S.co.n = n; coMem.put(S.co); closeModal(); CO.base = CO.base || coNorm(r.j.snap); CO.doc = null; coGot(r.j, CO.base); track('klink_co_join', { people: r.j.people.length }); coDraw();
      } catch (e) { console.error(e); toast(t.fail); go.disabled = false; } };
    if (isDesk()) inp.focus();
  });
};
async function coBoot() {
  const m = /[?&]co=([A-Za-z0-9]{8})(?:&|$|#)/.exec(location.search); if (!m) { if (coLive()) setTimeout(coSync, 800); return; } const id = m[1], t = coT();
  if (MEMBER) await Promise.race([pullOnce(), new Promise(r => setTimeout(r, 5000))]);
  $$('.intro, .k-intro').forEach(x => x.remove());
  const had = tripList().find(x => x.co && x.co.id === id && x.id !== tripId());
  if ((S.co && S.co.id === id) || had) { if (had) ACT.tripOpen(had.id); S.ui.planSeg = 'route'; go(S.plan ? 'plan' : 'saved'); if (S.co.u) coSync(); else ACT.coName(); return; }
  try {
    const r = await coReq('GET', '/' + id); if (!r.ok) { coToast(r.s === 404 ? t.gone : t.fail); coMem.del(id); track('klink_co_missing'); return; }
    if ((S.saved.length || S.plan) && !tripStash()) { toast(TT().max); return; }   // 짜던 여행은 마이 여행에 남긴다
    const base = DEFAULT(); TRIP_KEYS.forEach(k => { S[k] = base[k] !== undefined ? base[k] : (k === 'orderManual' ? false : undefined); }); S.check = undefined; S.tripId = null; tripId(); S.ui.day = 0; S.ui.sel = null; S.seenIntro = true;
    const n = coNorm(r.j.snap); coApply(n); if (!S.plan && S.saved.length) S.plan = generatePlan(); S.co = { id };
    const rs = S.saved.map(x => PBY[x].r); if (rs.length) { S.ui.r = rs[0]; S.ui.lvl = 'region'; S.ui.scope = isOv(rs[0]) ? 'ov' : 'kr'; }
    const me = coMem.all()[id]; if (me && r.j.people.some(p => p.u === me.u)) { Object.assign(S.co, me); CO.base = n; coKeep(r.j); } else { CO.base = n; CO.id = id; }
    S.ui.planSeg = 'route'; _persistCo(); go(S.plan ? 'plan' : 'saved'); track('klink_co_open', { people: r.j.people.length }); if (!S.co.u) ACT.coName();
  } catch (e) { console.error(e); toast(t.fail); }
}
