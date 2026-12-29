# -*- coding: utf-8 -*-
"""확인한 여는 시간·쉬는 날·요금을 K링크 장소에 넣는다 (2026-12-24 '그대로 가도 되는 여행 일정').

쓰는 법: python3 scripts/klink/tools/confirm.py facts.json
facts.json = {"장소 id": {
  "hours": "09:00~18:00 (입장 마감 17:00) · 월요일 휴관",      꼭: 숫자나 '상시 개방·가게마다 다름'이 있어야 한다. '확인 필요'만 쓰지 않는다
  "fee": "어른 5,000원",                                     시간만 확인했으면 뺀다(있던 줄은 그대로, 없던 곳은 '확인 필요'): 금액이나 '무료·가게마다 다름'. 해외는 현지 돈 그대로
  "src": [["무주군 — 반디랜드", "https://…"]],                꼭: 직접 연 공식 안내(그곳 누리집·지자체·관광청·관광공사) 1개 이상
  "one": "한두 문장", "stay": "약 1시간", "when": "낮", "access": "주소나 역", "tips": ["한 줄"],   안내가 없던 곳은 one 을 꼭 쓴다. 꿀팁을 넣었으면 사이트를 만든 뒤 tips_short.py 로 짧은 말도 넣는다
  "o": [9, 18], "closed": [1], "cost": 5000}}                 일정 계산용: 여는·닫는 시(겨울 기준), 쉬는 요일(0=일 … 6=토), 국내 요금(원)
- 글(hours·fee…)은 scripts/spots_confirm.json 에 쌓이고 spots_data.py 가 읽는다. 이미 명소 안내가 있으면 그 줄만 바꾸고, 없으면 K링크에서만 보이는 안내를 만든다.
- o·closed·cost 는 set_facts.py 로 장소 자료에 넣는다. '확인한 날'은 오늘(한국 날짜)이다."""
import datetime, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(os.path.dirname(HERE))
OUT, PL = os.path.join(S, 'spots_confirm.json'), os.path.join(HERE, '..', 'build', 'places.json')
F = json.load(open(sys.argv[1], encoding='utf-8')); P = {p['id']: p for p in json.load(open(PL, encoding='utf-8'))}
OV = {l.split()[1] for l in open(os.path.join(HERE, 'overseas_data.py'), encoding='utf-8') if l.startswith('P ')}
sys.path.insert(0, S); from spots_data import SPOTS  # noqa: E402
day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
WHEN = {'am': '오전', 'day': '낮', 'eve': '해 질 무렵', 'night': '밤', 'any': '언제나'}
ok = lambda s: bool(s) and (re.search(r'\d', re.sub(r'\([^)]*\)', '', s)) or re.search(r'상시|24시간|연중|마다|무료', s))
bad = []
for i, f in F.items():
    if i not in P: bad.append(f'{i}: 없는 장소'); continue
    for k in ('hours', 'fee'):
        if k not in f and k == 'fee': continue   # 2026-12-29 시간만 확인했으면 요금 줄은 그대로 둔다. 안내가 없던 곳은 요금이 '확인 필요'로 남는다(확인한 곳으로 세지 않는다)
        if not ok(f.get(k)): bad.append(f'{i}: {k} 에 숫자나 뜻이 없음 → {f.get(k)}')
        elif len(f[k]) > 90: bad.append(f'{i}: {k} 가 너무 김({len(f[k])}자, 90자 안)')
    if not [u for _, u in f.get('src', []) if u.startswith('http') and 'aroundtool.com' not in u]: bad.append(f'{i}: 공식 출처 주소가 없음')
    if i not in SPOTS and not f.get('one'): bad.append(f'{i}: 안내가 없던 곳이라 one 이 필요함')
if bad: raise SystemExit('넣지 않았습니다\n- ' + '\n- '.join(bad))
D = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
facts = {}
for i, f in F.items():
    p, h = P[i], P[i].get('h') or 1
    v = {'facts': {k: f[k] for k in ('hours', 'fee', 'stay', 'when', 'access') if f.get(k)}, 'src': f['src'], 'checked': day}
    if i not in SPOTS or i in D and D[i].get('k'):   # K링크에서만 보이는 새 안내
        m = round(h * 60); st = f"약 {m // 60}시간 {m % 60}분" if m >= 60 and m % 60 else f"약 {m // 60}시간" if m >= 60 else f"약 {m}분"
        v.update(k=1, one=f.get('one') or D[i]['one'], tips=f.get('tips', []))
        if 'fee' not in v['facts']: v['facts']['fee'] = ((D.get(i) or {}).get('facts') or {}).get('fee') or '확인 필요'
        v['facts'] = {'stay': st, 'when': WHEN.get(p.get('best'), '낮'), 'access': p.get('st') or '', **v['facts']}
    else:
        v.update({k: f[k] for k in ('one', 'tips') if f.get(k)})
    D[i] = v
    c = {k: f[k] for k in ('o', 'closed') if k in f}
    if i not in OV and 'cost' in f: c['cost'] = f['cost']
    if c: facts[i] = c
json.dump(dict(sorted(D.items())), open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if facts:
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as t: json.dump(facts, t, ensure_ascii=False)
    subprocess.run([sys.executable, os.path.join(HERE, 'set_facts.py'), t.name], check=True); os.unlink(t.name)
R = json.load(open(PL, encoding='utf-8'))                    # 시간을 확인했으니 '시간 확인 전(hx)' 표시를 지운다
for p in R:
    if p['id'] in F: p.pop('hx', None); p['id'] in OV or p.pop('est', None)
json.dump(R, open(PL, 'w', encoding='utf-8'), ensure_ascii=False)
print('확인', len(F), '곳 ·', day)
