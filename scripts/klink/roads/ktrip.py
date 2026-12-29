# -*- coding: utf-8 -*-
"""2026-12-29 C17·C20·C21: 국내 장소의 이용시간·휴일·요금·공식 누리집 주소를 한국관광공사 자료(K-TRIP TIPS)에서 찾는다. 깃허브 작업에서만 돈다. 1초에 한 번만 연다(robots.txt 는 모두 허용).
queue: [{i, n, r(시군 이름들), u(이미 아는 쪽)}]"""
import difflib, html, json, os, re, sys, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ['WORK'] + '/out'; os.makedirs(OUT, exist_ok=True); B = 'https://www.ktriptips.com'; R = {}; t0 = time.time()
def g(u):
    for k in range(3):
        try:
            time.sleep(1)
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; AroundtoolBot/1.0; +https://www.aroundtool.com/)', 'Accept-Language': 'ko'}), timeout=40) as f: return f.read().decode('utf-8', 'replace')
        except Exception as e:
            if getattr(e, 'code', 0) == 404 or k == 2: return ''
            time.sleep(8 * (k + 1))
nm = lambda s: re.sub(r'[^0-9a-z가-힣]', '', re.sub(r'\(.*?\)|\[.*?\]', '', (s or '').lower()))
tx = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
def page(p):
    h = g(B + p); h = re.sub(r'(?is)<(script|style).*?</\1>', ' ', h); o = {'u': p}
    if not h: return None
    m = re.search(r'<title>(.*?)</title>', h, re.S); o['t'] = tx(m[1]).split(' :: ')[0] if m else ''
    a = re.sub(r'\s*\n\s*', '\n', html.unescape(re.sub(r'<br[^>]*>', ' / ', h))); T = [x.strip() for x in re.split(r'<[^>]+>', a)]; T = [re.sub(r'\s+', ' ', x) for x in T if x.strip()]
    K = {'이용시간': 'h', '관람시간': 'h', '영업시간': 'h', '이용시기': 's', '개장시간': 'h', '이용요금': 'f', '휴일': 'c', '쉬는날': 'c', '쉬는 날': 'c', '휴무일': 'c', '문의및안내': 'q', '홈페이지': 'w', '주소': 'a', '주차시설': 'p', '장서는날': 'd', '최종수정일': 'e'}
    for i, x in enumerate(T[:-1]):
        k = K.get(x.replace(' ', '')) or K.get(x)
        if k and k not in o and T[i + 1].replace(' ', '') not in K: o[k] = T[i + 1][:300]
    i = next((i for i, x in enumerate(T) if x == '소개정보'), None)
    if i: o['x'] = max(T[max(0, i - 12):i], key=len)[:700]
    return o
def find(q):
    h = g(B + '/kor/search?s_K=' + urllib.parse.quote(q['k'])); best = None
    for m in re.finditer(r'<a[^>]+href="(?:https://www\.ktriptips\.com)?(/kor/(?:tourspot|culture|leisure|shopping|food|festival)/\d+)[^"]*"[^>]*>(.*?)</a>(.{0,1500})', h, re.S):
        a = nm(tx(m[2])); b = nm(q['n']); 
        if not a: continue
        s = 1 if a == b else .9 if (a in b or b in a) and min(len(a), len(b)) >= 3 else difflib.SequenceMatcher(None, a, b).ratio() * .9; near = any(x in tx(m[3])[:260] for x in q['r'])
        s += .1 if near else -.25
        if s > .8 and (best is None or s > best[0]): best = (round(s, 2), m[1], tx(m[2])[:60])
    return best
Q = json.load(open(os.path.join(H, 'ktrip-queue.json'), encoding='utf-8'))
for n, q in enumerate(Q):
    if time.time() - t0 > 95 * 60: break
    try:
        p = q.get('u'); b = None
        if not p:
            b = find(q)
            if not b: R[q['i']] = None; continue
            p = b[1]
        o = page(p)
        if o: o['m'] = b and b[0]; R[q['i']] = o
    except Exception as e: R[q['i']] = {'err': type(e).__name__}
    if n % 100 == 0: print(n, len([1 for x in R.values() if x]), flush=True)
json.dump(R, open(OUT + '/ktrip.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('찾은 곳', len([1 for x in R.values() if x]), '/', len(Q))
