// 어라운드툴 API — K링크 일정 저장·공유 (2026-12-04)
// POST /trips  {일정 JSON} → {id}     GET /trips/:id → {data}     GET /health
// 비밀값(SUPABASE_URL, SUPABASE_SECRET_KEY)은 GitHub Secrets → 배포 때 Workers secret으로만 들어간다.
import { stories, me } from './stories.js';
import { co } from './co.js';
import { moim } from './moim.js';
import { jb, LIM } from './size.js';
const ORIGINS = ['https://www.aroundtool.com', 'https://aroundtool.com'];
const MAX_BYTES = 18000, DAY_LIMIT = 50;
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';

function cors(req) {
  const o = req.headers.get('Origin') || '';
  const ok = ORIGINS.includes(o) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o);
  return { 'Access-Control-Allow-Origin': ok ? o : ORIGINS[0], 'Access-Control-Allow-Methods': 'GET,POST,PUT,PATCH,DELETE,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
}
const json = (req, body, status = 200, extra = {}) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', ...cors(req), ...extra } });
function newId() { const b = crypto.getRandomValues(new Uint8Array(8)); return [...b].map(x => ABC[x % ABC.length]).join(''); }
async function sha(s) { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(d)].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 32); }
function sb(env, path, init = {}) {
  const k = env.SUPABASE_SECRET_KEY;
  return fetch(env.SUPABASE_URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '') + '/rest/v1/' + path, { ...init, headers: { apikey: k, Authorization: 'Bearer ' + k, 'Content-Type': 'application/json', ...(init.headers || {}) } });
}
function validTrip(d) {
  if (!d || typeof d !== 'object' || Array.isArray(d)) return false;
  if (!Array.isArray(d.saved) || d.saved.length > 200 || !d.saved.every(x => typeof x === 'string' && x.length < 60)) return false;
  if (d.trip && typeof d.trip !== 'object') return false;
  return true;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), p = url.pathname.replace(/\/+$/, '');
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(req) });
    if (p === '' || p === '/health') return json(req, { ok: true, service: 'aroundtool-api' });


    if (p === '/trips' && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      const raw = await req.text();
      if (raw.length > MAX_BYTES) return json(req, { error: 'too_large' }, 413);
      let data; try { data = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      if (!validTrip(data)) return json(req, { error: 'bad_trip' }, 400);
      if (jb(data) + 4 > LIM) return json(req, { error: 'too_large' }, 413);   // 한글이 많으면 글자 수보다 크다
      delete data.co;   // co 는 서버만 붙이는 표시(co.js 1, moim.js 'moim'). 밖에서 넣어 가짜 모임방을 만들지 못하게
      const ip = req.headers.get('CF-Connecting-IP') || 'none';
      const ipHash = await sha(ip + '|' + new Date().toISOString().slice(0, 10) + '|aroundtool');
      const since = new Date(Date.now() - 864e5).toISOString();
      const c = await sb(env, `trips?select=id&ip_hash=eq.${ipHash}&created_at=gte.${encodeURIComponent(since)}`, { method: 'HEAD', headers: { Prefer: 'count=exact' } });
      const n = +((c.headers.get('content-range') || '*/0').split('/')[1] || 0);
      if (n >= DAY_LIMIT) return json(req, { error: 'rate_limited' }, 429);
      for (let i = 0; i < 4; i++) {
        const id = newId();
        const r = await sb(env, 'trips', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ id, data, ip_hash: ipHash }) });
        if (r.ok) return json(req, { id }, 201);
        if (r.status !== 409) return json(req, { error: 'db', status: r.status }, 502);
      }
      return json(req, { error: 'id_collision' }, 503);
    }

    if (p === '/requests' && req.method === 'POST') {   // 장소 제보 (2026-12-05)
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      const raw = await req.text(); if (raw.length > 2000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      const cut = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : null) || null;
      const row = { q: cut(b.q, 80), region: cut(b.region, 40), note: cut(b.note, 300), lang: cut(b.lang, 5) };
      if (!row.q) return json(req, { error: 'empty' }, 400);
      const ip = req.headers.get('CF-Connecting-IP') || 'none';
      const ipHash = await sha(ip + '|' + new Date().toISOString().slice(0, 10) + '|aroundtool');
      const since = new Date(Date.now() - 864e5).toISOString();
      const c = await sb(env, `place_requests?select=id&ip_hash=eq.${ipHash}&created_at=gte.${encodeURIComponent(since)}`, { method: 'HEAD', headers: { Prefer: 'count=exact' } });
      if (+((c.headers.get('content-range') || '*/0').split('/')[1] || 0) >= 20) return json(req, { error: 'rate_limited' }, 429);
      const r = await sb(env, 'place_requests', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ ...row, ip_hash: ipHash }) });
      return r.ok ? json(req, { ok: true }, 201) : json(req, { error: 'db', status: r.status }, 502);
    }

    // 2026-12-18 MBTI 여행 성향 테스트: AI 떠몽이 한마디. 받은 장소 목록만 쓰게 하고, 금액·시간 숫자가 나오면 버린다(화면 숫자는 규칙 계산 값만).
    if (p === '/ai/mong' && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      if (!env.AI) return json(req, { error: 'no_ai' }, 503);
      const raw = await req.text(); if (raw.length > 3000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      const s1 = (v, n) => (typeof v === 'string' ? v.replace(/[<>{}\n\r]/g, ' ').trim().slice(0, n) : '');
      const mbti = String(b.mbti || '').toUpperCase(), duo = String(b.duo || '').toUpperCase();
      if (!/^[EI][SN][TF][JP]$/.test(mbti) || (duo && !/^[EI][SN][TF][JP]$/.test(duo))) return json(req, { error: 'bad_mbti' }, 400);
      const name = s1(b.name, 30), region = s1(b.region, 20);
      const days = Array.isArray(b.days) ? b.days.slice(0, 3).map(d => (Array.isArray(d) ? d : []).slice(0, 8).map(x => s1(x, 30)).filter(Boolean)).filter(d => d.length) : [];
      if (!name || !region || !days.length) return json(req, { error: 'bad_input' }, 400);
      const key = new Request('https://ai-cache.aroundtool/mong/' + await sha(JSON.stringify(['v2', mbti, duo, name, region, days])));
      const cache = caches.default, hit = await cache.match(key);
      if (hit) { const j = await hit.json(); return json(req, j); }
      const who = duo ? `${mbti}와 친구 ${duo}가 함께` : `MBTI ${mbti} '${name}' 성향의 여행자가`;
      const plan = days.map((d, i) => `DAY ${i + 1}: ${d.join(' → ')}`).join('\n');
      const messages = [
        { role: 'system', content: "너는 여행 사이트 어라운드툴의 구름 캐릭터 '떠몽이'야. 한국어 존댓말(~해요)로 3문장, 180자 안으로 말해. 아래 일정에 나온 장소 이름만 쓰고, 새 장소·가격·운영 시간·거리·날씨 같은 사실은 절대 지어내지 마. 숫자는 쓰지 마. 첫 문장은 이 성향의 여행 스타일과 이 일정이 잘 맞는 까닭, 둘째 문장은 일정 속 장소 하나를 골라 이 성향답게 즐기는 방법, 셋째 문장은 짧은 응원이야. 장소를 나열만 하지 마." },
        { role: 'user', content: `${who} ${region} 여행을 가요.\n${plan}` }
      ];
      let text = '', model = '';
      for (const m of ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/meta/llama-4-scout-17b-16e-instruct']) {
        try { const r = await env.AI.run(m, { messages, max_tokens: 220, temperature: 0.6 }); text = String((r && (r.response || r.result || '')) || '').trim(); model = m; if (text) break; } catch (e) { text = ''; }
      }
      text = text.replace(/\s+/g, ' ').trim();
      if (!text || /[0-9０-９]/.test(text) || !/[가-힣]/.test(text) || text.length > 400) return json(req, { error: 'ai_unavailable' }, 503);
      const out = { text, model };
      await cache.put(key, new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=604800' } }));
      return json(req, out);
    }
    // 2026-12-18 AI K링크 홈 '가고 싶은 여행지를 AI에게 물어보기': 질문을 읽고 K링크 지역 목록 안에서 한 곳을 고르고, 질문에 있는 날짜·기간·인원·동행을 뽑는다.
    if (p === '/ai/ask' && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      if (!env.AI) return json(req, { error: 'no_ai' }, 503);
      const raw = await req.text(); if (raw.length > 12000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      const s1 = (v, n) => (typeof v === 'string' ? v.replace(/[<>{}\[\]"\n\r|]/g, ' ').trim().slice(0, n) : '');
      const q = s1(b.q, 120), today = /^\d{4}-\d{2}-\d{2}$/.test(b.today || '') ? b.today : new Date().toISOString().slice(0, 10);
      const mbti = /^[EI][SN][TF][JP]$/.test(String(b.mbti || '')) ? b.mbti : '';
      const regs = (Array.isArray(b.regions) ? b.regions : []).slice(0, 260).map(x => Array.isArray(x) ? [s1(x[0], 30), s1(x[1], 20), s1(x[2], 20)] : null).filter(x => x && /^\w+$/.test(x[0]) && x[1]);
      if (q.length < 2 || regs.length < 3) return json(req, { error: 'bad_input' }, 400);
      const rid = new Set(regs.map(x => x[0]));
      const key = new Request('https://ai-cache.aroundtool/ask/' + await sha(JSON.stringify(['v1', q, mbti, today, regs.length])));
      const hit = await caches.default.match(key); if (hit) return json(req, await hit.json());
      const T = mbti ? { E: '활기찬 곳', I: '한적한 곳', S: '검증된 대표 명소', N: '이색적인 곳', T: '효율적인 동선', F: '분위기·사진', J: '계획적인 일정', P: '여유 있는 일정' } : null;
      const pref = T ? `여행 성향(MBTI ${mbti}): ${[...mbti].map(c => T[c]).join(', ')}를 좋아함` : '여행 성향 정보 없음';
      const messages = [
        { role: 'system', content: "너는 여행 사이트 어라운드툴 K링크의 여행 캐릭터 '떠몽이'야. 이용자의 질문을 읽고 후보 지역 목록에서 가장 잘 맞는 지역 하나를 고른다. 질문에 지역이 나오면 그 지역을 고른다. 후보에 없는 지역은 절대 고르지 않는다. 질문에 날짜·기간·인원·동행이 있으면 뽑고, 없으면 null. 날짜는 오늘을 기준으로 YYYY-MM-DD 로 바꾼다. wish 는 질문 속 하고 싶은 것을 30자 안으로 요약. why 는 이 지역을 추천하는 까닭을 떠몽이 말투(~해요) 한 문장 40자 안으로, 숫자 없이. JSON 하나만 출력: {\"region\":\"id\",\"start\":\"YYYY-MM-DD 또는 null\",\"nights\":숫자 또는 null,\"people\":숫자 또는 null,\"comp\":\"solo|friend|couple|family|kids 또는 null\",\"wish\":\"...\",\"why\":\"...\"}" },
        { role: 'user', content: `오늘: ${today}\n${pref}\n질문: ${q}\n[후보 지역: id / 이름 / 나라]\n${regs.map(x => x.join(' / ')).join('\n')}` }
      ];
      let out = null;
      for (const m of ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/meta/llama-4-scout-17b-16e-instruct']) {
        try {
          const r = await env.AI.run(m, { messages, max_tokens: 300, temperature: 0.3 });
          let t = r && (r.response ?? r.result), j;
          if (t && typeof t === 'object') j = t; else { t = String(t || ''); j = JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1)); }
          if (!j || !rid.has(j.region)) continue;
          const d = /^\d{4}-\d{2}-\d{2}$/.test(j.start || '') && j.start >= today && j.start <= new Date(Date.parse(today) + 400 * 864e5).toISOString().slice(0, 10) ? j.start : null;
          const n = Number.isInteger(+j.nights) && +j.nights >= 0 && +j.nights <= 6 ? +j.nights : null;
          const pp = Number.isInteger(+j.people) && +j.people >= 1 && +j.people <= 10 ? +j.people : null;
          const ok = v => typeof v === 'string' && /[가-힣]/.test(v) && !/[0-9]/.test(v);
          out = { region: j.region, start: d, nights: n, people: pp, comp: ['solo', 'friend', 'couple', 'family', 'kids'].includes(j.comp) ? j.comp : null, wish: typeof j.wish === 'string' ? s1(j.wish, 40) : '', why: ok(j.why) ? String(j.why).slice(0, 80) : '', model: m };
          break;
        } catch (e) {}
      }
      if (!out) return json(req, { error: 'ai_unavailable' }, 503);
      await caches.default.put(key, new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=86400' } }));
      return json(req, out);
    }
    // 2026-12-18 AI K링크: K링크가 보낸 후보 장소(어라운드툴 정보) 안에서만 AI가 날짜별 코스를 고른다.
    // MBTI 4글자를 그대로 넘기지 않고 지표별 '여행 규칙'으로 바꿔 넣는다(대표 참고 자료 12-18). 성향은 기본값일 뿐, 이용자가 고른 밀도·분위기·동행·요청이 우선.
    // 후보 밖 id·숫자 섞인 이유는 버리고, 못 고르면 503 → K링크가 규칙 코스로 대신한다.
    if (p === '/ai/course' && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      if (!env.AI) return json(req, { error: 'no_ai' }, 503);
      const raw = await req.text(); if (raw.length > 9000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      const s1 = (v, n) => (typeof v === 'string' ? v.replace(/[<>{}\[\]"\n\r|]/g, ' ').trim().slice(0, n) : '');
      const region = s1(b.region, 20), wish = s1(b.wish, 80), mbti = /^[EI][SN][TF][JP]$/.test(String(b.mbti || '')) ? b.mbti : '';
      const nd = Math.max(1, Math.min(3, +b.days || 2)), night = b.night === 1 || b.night === 0 ? b.night : null;   // 2026-12-23 MBTI 테스트 답에서 온 밤 일정 취향
      const pace = ['relax', 'normal', 'full'].includes(b.pace) ? b.pace : 'normal', crowd = ['quiet', 'mix', 'hot'].includes(b.crowd) ? b.crowd : 'mix';
      const comp = { solo: '혼자', friend: '친구', couple: '연인', family: '가족', kids: '아이와 함께' }[b.comp] || '';
      const mon = Math.max(1, Math.min(12, +b.month || (new Date().getUTCMonth() + 1)));
      const season = [12, 1, 2].includes(mon) ? '겨울: 실내·따뜻한 곳 비중을 조금 높이고 야외는 낮 시간에' : [6, 7, 8].includes(mon) ? '여름: 한낮엔 그늘·실내, 바다·물가는 아침저녁' : '봄·가을: 야외 걷기 좋은 곳 비중 높게';
      const per = { relax: 3, normal: 4, full: 5 }[pace];
      const caps = Array.from({ length: nd }, (_, i) => Math.max(1, Math.min(per, Math.round(+((Array.isArray(b.caps) ? b.caps : [])[i]) || per))));   // K링크가 도착·출발·이동 시간으로 계산한 날별 장소 수
      const cand = (Array.isArray(b.places) ? b.places : []).slice(0, 45).map(x => Array.isArray(x) ? [s1(x[0], 40), s1(x[1], 30), s1(x[2], 10), s1(x[3], 90), s1(x[4], 20)] : null).filter(x => x && /^\w+$/.test(x[0]) && x[1]);
      if (!region || cand.length < 3) return json(req, { error: 'bad_input' }, 400);
      const ids = new Set(cand.map(x => x[0]));
      const key = new Request('https://ai-cache.aroundtool/course/' + await sha(JSON.stringify(['v7', night, !!b.ov, region, wish, mbti, nd, caps.join(''), pace, crowd, comp, mon, cand.map(x => x[0])])));
      if (!b.debug) { const hit = await caches.default.match(key); if (hit) return json(req, await hit.json()); }
      const R = mbti ? [
        mbti[0] === 'E' ? '공간: 시장·야시장·체험·활기찬 거리 같은 곳 비중을 높인다' : '공간: 한적한 카페·숲길·공원·작은 전시처럼 붐비지 않는 곳을 우선한다',
        mbti[1] === 'S' ? '콘텐츠: 검증된 대표 명소 위주. 이유는 무엇을 보고 하는지 구체적으로' : '콘텐츠: 이색 공간·숨은 골목·이야기가 있는 곳 위주. 이유는 분위기 중심으로',
        mbti[2] === 'T' ? '판단: 이동을 짧게, 같은 구역끼리 묶고 효율을 챙긴다. 이유는 담백하게' : '판단: 사진 잘 나오는 곳·분위기·추억 포인트를 챙긴다. 이유는 따뜻한 말투로',
        mbti[3] === 'J' ? '일정: 날마다 정해진 순서로 빈틈없이' : '일정: 날마다 핵심 장소 위주로 여유 있게, 즉흥으로 들를 틈을 남긴다'
      ] : [];
      const rules = [...R,
        `밀도: ${{ relax: '여유롭게', normal: '보통', full: '빡빡하게' }[pace]} · 날짜별 장소 수를 꼭 지킨다: ${caps.map((c, i) => `${i + 1}일차 ${c}곳`).join(', ')} (맛집 제외, 맛집은 하루 하나 더 넣어도 된다)`,
        `분위기: ${{ quiet: '한적한 곳 위주', mix: '한적한 곳과 활기찬 곳을 섞어', hot: '활기찬 핫플 위주' }[crowd]} (성향보다 이 선택을 우선)`,
        night === 1 ? '밤: 하루 한 번은 야경이나 야시장을 그날 마지막에 넣는다' : night === 0 ? '밤: 야경·야시장은 넣지 않고 저녁 전에 하루를 마친다' : '',
        comp ? `동행: ${comp}` : '', b.ov ? '' : `계절: ${season}`, wish ? `요청(가장 우선): ${wish}` : ''].filter(Boolean);
      const CAT = { nature: '자연', palace: '역사·문화', food: '맛집', fun: '놀거리', shop: '쇼핑·거리', night: '야경', cafe: '카페' };
      const list = cand.map(x => `${x[0]} / ${x[1]} / ${CAT[x[2]] || x[2]}${x[4] ? ' / ' + x[4] : ''}${x[3] ? ' / ' + x[3] : ''}`).join('\n');
      const messages = [
        { role: 'system', content: "너는 여행 사이트 어라운드툴 K링크의 여행 캐릭터 '떠몽이'야. 이용자의 여행 규칙에 맞춰 후보 장소 목록에서만 골라 날짜별 코스를 만든다. 지킬 것: 후보에 없는 장소를 만들지 않는다. 같은 장소를 두 번 쓰지 않는다. 같은 구역끼리 같은 날에 묶는다. 맛집은 하루 하나 이하. why는 그 장소의 특징(후보 설명)과 맞춘 규칙·요청을 함께 담은 한국어 존댓말 완성 문장(20~35자, ~해요로 끝남). 좋은 예: '바다 보며 쉬고 싶다는 요청에 맞춰 노을 드라이브 길을 골랐어요', 후보 설명에 있는 내용만 근거로, 숫자·가격·시간 없이. note는 코스 전체를 떠몽이 말투(~해요)로 요약한 짧은 한 문장(40자 안팎). JSON 하나만 출력한다. 형식 예: {\"days\":[[{\"id\":\"후보id\",\"why\":\"...\"}]],\"note\":\"...\"}" },
        { role: 'user', content: `${region} ${nd}일 여행.\n[여행 규칙]\n- ${rules.join('\n- ')}\n[후보 장소: id / 이름 / 종류 / 구역 / 어라운드툴 설명]\n${list}` }
      ];
      let out = null, dbg = [];
      for (const m of ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/meta/llama-4-scout-17b-16e-instruct']) {
        try {
          const r = await env.AI.run(m, { messages, max_tokens: 1200, temperature: 0.4 });
          let t = r && (r.response ?? r.result), j;
          if (b.debug) dbg.push(String(typeof t === 'string' ? t : JSON.stringify(t)).slice(0, 600));
          if (t && typeof t === 'object') j = t; else { t = String(t || ''); const a0 = t.indexOf('{'), a1 = t.lastIndexOf('}'); j = JSON.parse(t.slice(a0, a1 + 1)); }
          const asObj = x => { if (typeof x !== 'string') return x; try { const y = JSON.parse(x); return typeof y === 'object' ? y : { id: x }; } catch (e) { return { id: x }; } };
          const used = new Set(), ok = s => typeof s === 'string' && !/[0-9０-９]/.test(s) && /[가-힣]/.test(s);
          const FOOD = new Set(cand.filter(x => x[2] === 'food').map(x => x[0]));
          const days = (Array.isArray(j.days) ? j.days : []).slice(0, nd).map((d, di) => { let n = 0, f = 0; return (Array.isArray(d) ? d : []).map(asObj).filter(x => x && ids.has(x.id) && !used.has(x.id)).filter(x => FOOD.has(x.id) ? (f++ < 1) : (n++ < caps[di])).filter(x => used.add(x.id)); }).map(d => d.map(x => ({ id: x.id, why: ok(x.why) ? String(x.why).slice(0, 60) : '' }))).filter(d => d.length);
          if (days.length && days.flat().length >= Math.min(3, cand.length)) { out = { days, note: ok(j.note) && j.note.length <= 90 ? String(j.note) : '', model: m }; break; }
        } catch (e) { if (b.debug) dbg.push('ERR ' + String(e && e.message || e).slice(0, 200)); }
      }
      if (!out) return json(req, b.debug ? { error: 'ai_unavailable', dbg } : { error: 'ai_unavailable' }, 503);
      await caches.default.put(key, new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=86400' } }));
      return json(req, out);
    }
    // 2026-12-23 대표: '장소 추가'에서 우리 목록에 없는 곳 찾기. 카카오 로컬(KAKAO_REST_KEY) → 네이버 지역(NAVER_HUB_ID·NAVER_HUB_KEY, 국내) → OpenStreetMap(Nominatim) 순. 결과는 저장하지 않고 캐시만 7일.
    if (p === '/places/search' && req.method === 'GET') {
      const s1 = (v, n) => String(v || '').replace(/[<>{}\[\]"\n\r|]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
      const q = s1(url.searchParams.get('q'), 50), area = s1(url.searchParams.get('area'), 30), ov = url.searchParams.get('ov') === '1';
      const lat = +url.searchParams.get('lat'), lng = +url.searchParams.get('lng');
      if (q.length < 2 || !(Math.abs(lat) <= 90) || !(Math.abs(lng) <= 180) || (!lat && !lng)) return json(req, { error: 'bad_input' }, 400);
      const via = !ov && env.KAKAO_REST_KEY ? 'kakao' : !ov && env.NAVER_HUB_KEY ? 'naver' : 'osm';
      const key = new Request('https://ai-cache.aroundtool/places/' + await sha(JSON.stringify(['v2', via, q, area, lat.toFixed(1), lng.toFixed(1)])));
      const hit = await caches.default.match(key); if (hit) return json(req, await hit.json());
      const ck = new Request('https://ai-cache.aroundtool/pl-n/' + await sha((req.headers.get('CF-Connecting-IP') || 'none') + '|' + new Date().toISOString().slice(0, 10)));   // 하루 80번. 횟수만 캐시에 둔다
      const ch = await caches.default.match(ck), n = ch ? +(await ch.text()) || 0 : 0;
      if (n >= 80) return json(req, { error: 'rate_limited' }, 429);
      await caches.default.put(ck, new Response(String(n + 1), { headers: { 'Cache-Control': 'max-age=86400' } }));
      const km = (a, b) => Math.hypot((a - lat) * 111, (b - lng) * 111 * Math.cos(lat * Math.PI / 180));
      const FOOD = /음식|식당|맛집|카페|베이커리|주점|restaurant|cafe|fast_food|bar|pub|food_court|bakery/i;
      let items = [], used = via;
      try {
        if (via === 'kakao') {
          const r = await fetch('https://dapi.kakao.com/v2/local/search/keyword.json?size=10&query=' + encodeURIComponent(q) + `&x=${lng}&y=${lat}`, { headers: { Authorization: 'KakaoAK ' + env.KAKAO_REST_KEY } });
          items = ((await r.json()).documents || []).map(d => ({ n: s1(d.place_name, 40), a: s1(d.road_address_name || d.address_name, 60), lat: +d.y, lng: +d.x, c: FOOD.test(d.category_name || '') ? 'food' : '' }));
        } else if (via === 'naver') {
          const r = await fetch('https://naverapihub.apigw.ntruss.com/search/v1/local?display=5&query=' + encodeURIComponent(area + ' ' + q), { headers: { 'X-NCP-APIGW-API-KEY-ID': env.NAVER_HUB_ID, 'X-NCP-APIGW-API-KEY': env.NAVER_HUB_KEY } });
          items = ((await r.json()).items || []).map(d => ({ n: s1(String(d.title).replace(/<[^>]+>/g, ''), 40), a: s1(d.roadAddress || d.address, 60), lat: +d.mapy / 1e7, lng: +d.mapx / 1e7, c: FOOD.test(d.category || '') ? 'food' : '' }));
        }
      } catch (e) { items = []; }
      items = items.filter(x => x.n && km(x.lat, x.lng) < 120);
      if (!items.length) {
        used = 'osm';
        const d = 0.9, box = `${lng - d},${lat + d},${lng + d},${lat - d}`;
        for (const [qq, bound] of [[q, 1], [area ? area + ' ' + q : q, 0]]) {
          try {
            const r = await fetch(`https://nominatim.openstreetmap.org/search?format=jsonv2&limit=8&accept-language=ko&viewbox=${box}&bounded=${bound}&q=${encodeURIComponent(qq)}`, { headers: { 'User-Agent': 'aroundtool-klink/1.0 (https://www.aroundtool.com/contact.html)' } });
            if (!r.ok) continue;
            items = (await r.json()).map(x => ({ n: s1(x.name || String(x.display_name).split(',')[0], 40), a: s1(String(x.display_name).split(',').slice(1, 5).map(t => t.trim()).filter(t => !/^\d+$/.test(t)).reverse().join(' '), 60), lat: +x.lat, lng: +x.lon, c: FOOD.test(x.type || '') ? 'food' : '' })).filter(x => x.n && km(x.lat, x.lng) < 120);
          } catch (e) {}
          if (items.length) break;
        }
      }
      items.forEach(x => { x.a = String(x.a || '').replace(/^대한민국 /, ''); }); items.sort((x, y) => km(x.lat, x.lng) - km(y.lat, y.lng));   // 이날 코스에서 가까운 순
      const seen = new Set();
      items = items.filter(x => { const k = x.n + Math.round(x.lat * 300) + Math.round(x.lng * 300); return !seen.has(k) && seen.add(k); }).slice(0, 5).map(x => ({ ...x, lat: Math.round(x.lat * 1e5) / 1e5, lng: Math.round(x.lng * 1e5) / 1e5 }));
      const out = { items, via: used };
      await caches.default.put(key, new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=' + (items.length ? 604800 : 3600) } }));
      return json(req, out);
    }
    // 2026-12-23 대표: 떠몽이에게 물은 말과 보여 준 코스를 쌓는다. 이름·계정·IP·MBTI 는 저장하지 않고, 전화번호·메일은 지우고 넣는다. 표: sql/ai_searches.sql
    if ((p === '/ai/log' || p === '/ai/log/take') && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (!ORIGINS.includes(o)) return json(req, { error: 'origin' }, 403);
      const raw = await req.text(); if (raw.length > 4000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      if (!b || typeof b !== 'object') return json(req, { error: 'bad_json' }, 400);
      // 개인정보처리방침이 '중요한 변경은 7일 전 공지'라서 2026-12-30 0시(한국)부터 저장한다. 그 전에는 배포 시험 줄만 받는다
      if (p === '/ai/log' && Date.now() < Date.parse('2026-12-30T00:00:00+09:00') && !String(b.q || '').startsWith('__test__')) return json(req, { ok: false, from: '2026-12-30' }, 202);
      if (p === '/ai/log/take') {
        if (!/^[A-Za-z0-9]{8}$/.test(String(b.id || ''))) return json(req, { error: 'bad_id' }, 400);
        const r = await sb(env, `ai_searches?id=eq.${b.id}`, { method: 'PATCH', headers: { Prefer: 'return=minimal' }, body: '{"taken":true}' });
        return r.ok ? json(req, { ok: true }) : json(req, { error: 'db', status: r.status }, 502);
      }
      // 남용 막기: 하루 60번. 횟수는 캐시에만 두고 DB 에는 남기지 않는다
      const ck = new Request('https://ai-cache.aroundtool/log/' + await sha((req.headers.get('CF-Connecting-IP') || 'none') + '|' + new Date().toISOString().slice(0, 10)));
      const hit = await caches.default.match(ck), n = hit ? +(await hit.text()) || 0 : 0;
      if (n >= 60) return json(req, { error: 'rate_limited' }, 429);
      await caches.default.put(ck, new Response(String(n + 1), { headers: { 'Cache-Control': 'max-age=86400' } }));
      const clean = (v, k) => (typeof v === 'string' ? v.replace(/[^\s@]+@[^\s@]+/g, '(메일)').replace(/\d[\d\s().-]{6,}\d/g, '(번호)').replace(/[<>\n\r]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, k) : '');
      const int = (v, a, z) => (Number.isInteger(v) && v >= a && v <= z ? v : null);
      const q = clean(b.q, 120); if (q.length < 2) return json(req, { error: 'empty' }, 400);
      const days = (Array.isArray(b.days) ? b.days : []).slice(0, 7).map(d => (Array.isArray(d) ? d : []).filter(x => typeof x === 'string' && /^\w{1,40}$/.test(x)).slice(0, 10));
      const row = { id: newId(), q, region: /^\w{1,30}$/.test(b.region || '') ? b.region : null, nights: int(b.nights, 0, 10), people: int(b.people, 1, 20), comp: ['solo', 'friend', 'couple', 'family', 'kids'].includes(b.comp) ? b.comp : null, wish: clean(b.wish, 60) || null, days, src: ['ai', 'rule', 'fail'].includes(b.src) ? b.src : 'ai', taken: b.taken === true };
      const r = await sb(env, 'ai_searches', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify(row) });
      return r.ok ? json(req, { id: row.id }, 201) : json(req, { error: 'db', status: r.status }, 502);
    }
    if (p === '/co' || p.startsWith('/co/')) {   // 2026-12-23 K16: 친구와 같이 고치기 (co.js). 쓰기는 우리 사이트에서만
      const o = req.headers.get('Origin') || '';
      if (req.method !== 'GET' && o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      const r = await co(req, env, p, { json, sb, sha }); if (r) return r;
    }
    const m = /^\/trips\/([A-Za-z0-9]{8})$/.exec(p);
    if (m && req.method === 'GET') {
      const r = await sb(env, 'rpc/trip_view', { method: 'POST', body: JSON.stringify({ p_id: m[1] }) });
      if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
      const data = await r.json();
      if (!data || data.co) return json(req, { error: 'not_found' }, 404);   // co = 같이 고치는 일정(co.js)
      return json(req, { data }, 200, { 'Cache-Control': 'no-store' });
    }
    // 회원 여행 이야기 (stories.js). 쓰기 요청은 우리 사이트에서만.
    if (req.method !== 'GET') { const o = req.headers.get('Origin') || ''; if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403); }
    if ((p === '/moim' || p.startsWith('/moim/') || p === '/admin/host') && env.MOIM_ON !== 'on') return json(req, { error: 'moved', url: 'https://moim.aroundtool.com/' }, 410);   // 2026-12-30 모임은 별도 사이트(moim 저장소)로 옮겼다
    if (p === '/moim' || p.startsWith('/moim/') || p === '/admin/host') { const r = await moim(req, env, url, p, { json, sb, sha, me }); if (r) return r; }   // 2026-12-29 여행 이야기 모임 (moim.js)
    const st = await stories(req, env, url, p, { json, sb, newId, cors });
    if (st) return st;
    return json(req, { error: 'not_found' }, 404);
  }
};
