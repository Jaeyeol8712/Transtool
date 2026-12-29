# -*- coding: utf-8 -*-
"""2026-12-28 대표 컨펌 F38·F39: 여행 목록 '견주기'(assets/compare.json)와 맛집 목록 '오늘 여는 곳·지도'(assets/shops.json) 자료.
새로 적는 값은 없다. 여행 글 맨 위 한 줄과 K링크 자료, 맛집 글과 K링크 맛집에 있는 것만 모은다. 없으면 비워 두고 화면에 '확인 필요'로 보인다."""
import json, os, re, html as H

TAG = {'win': '겨울', 'kid': '아이와', 'spa': '온천', 'night': '야경'}


def run(root, write):
    rd = lambda f: open(os.path.join(root, f), encoding='utf-8').read()
    P = json.loads(rd('scripts/klink/build/places.json')); cnt = {}
    for p in P:
        cnt[p['r']] = cnt.get(p['r'], 0) + 1
    R = {x['id']: x for x in json.loads(rd('scripts/klink/build/regions.json'))}
    ar = json.loads(rd('klink/around.json')) if os.path.exists(os.path.join(root, 'klink/around.json')) else {}
    ar = ar.get('regions', ar)
    core = rd('scripts/klink/src/core.js')
    fs = {m[1]: int(m[2]) for m in re.finditer(r"(?m)^\s*'?([a-z_]+)'?:\s*\{[^\n]*?fromSeoul:\s*(\d+)", core)}
    out = {}
    for href, f, nm in re.findall(r'<a href="/(travel-[\w-]+\.html)" class="[^"]*" data-f="([^"]*)">(.*?)</a>', rd('travel.html')):
        if not os.path.exists(os.path.join(root, href)):
            continue
        s = rd(href); k = href[7:-5]; m = re.search(r'<span class="n">(.*?)</span>\s*<h1', s, re.S)
        n = H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m[1]))).strip() if m else ''
        a = [x.strip() for x in n.split('·')]; o = {'n': H.unescape(re.sub('<[^>]+>', '', nm)), 'u': href}
        d = next((x for x in a if re.search(r'당일|\d박', x)), '')
        if d: o['d'] = d
        c = re.search(r'1인 (?:약 )?([\d,.]+만?\s*~\s*[\d,.]+만(?: ?원)?|[\d,.]+만 ?원대?)(\s*\([^)]*\))?', n)
        if c: o['c'] = c[1].strip() + ('' if '원' in c[1] else '원') + (c[2] or '')
        else:
            t = H.unescape(re.sub(r'<[^>]+>', ' ', s)); c = re.search(r'1인 (?:예상 )?경비(?:는|가)? (약 [\d,]+만(?: [\d,]+천)? ?원)', re.sub(r'\s+', ' ', t))
            if c: o['c'] = c[1]
            else:
                c = re.search(r'1인 예상 (?:교통·숙박[^제]{0,20}제외 )?(약 (?:[\d,]+만)?(?: ?[\d,]+천)? ?원)', re.sub(r'\s+', ' ', t))
                if c: o['c'] = c[1] + ' (교통·숙박 제외)'
        b = re.search(r'비행 (?:시간(?:은|이)? )?(약 \d+시간(?: \d+분)?(?:\s*~\s*\d+시간)?)', re.sub(r'<[^>]+>', '', s))
        if b: o['m'] = '비행 ' + b[1]
        else:                                                    # 12-29 F49: '인천에서 직항으로 약 …', '인천 → 세부 … 약 …' 으로 적은 글도 읽는다(다른 도시로 가는 줄은 빼고)
            y = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', '', s))); z = re.search(r'인천에서 (?:비행기로|직항(?:으로)?) (약 \d+시간(?: \d+분)?)', y)
            if not z:
                z = re.search(r'인천 → ([가-힣]+)[^약→]{0,40}(약 \d+시간(?: \d+분)?)', y); nm0 = o['n']
                z = z if z and (z[1] in nm0 or nm0 in z[1]) else None
            if z: o['m'] = '비행 ' + z[z.lastindex]
        if o.get('m'): pass
        elif fs.get(k): v = fs[k]; o['m'] = '서울에서 약 ' + (f'{v // 60}시간' if v >= 60 else '') + (f' {v % 60}분' if v % 60 else '')
        # 12-29 F49 돈·이동 시간으로 고르기: 국내는 코스 상자의 1인 예상(입장료·식사), 이동은 분으로
        w = re.search(r'class="kx-sum" data-one="(\d+)"', s)
        if w and int(w[1]) > 0: o['w'] = int(w[1])
        q = re.search(r'(?:(\d+)시간)?(?: ?(\d+)분)?$', o.get('m', '').split('~')[0].strip())
        if q and (q[1] or q[2]): o['i'] = int(q[1] or 0) * 60 + int(q[2] or 0)
        o['t'] = '·'.join(TAG[x] for x in f.split() if x in TAG)
        if k in R:
            o['k'] = k; o['p'] = cnt.get(k, 0)
            if (ar.get(k) or {}).get('courses'): o['k2'] = 1
        out[k] = {x: y for x, y in o.items() if y}
    for k, v in out.items():                                     # 주제 글(오사카성, 다낭 바나힐)은 그 도시까지 가는 시간을 쓴다
        if 'i' not in v:
            c = out.get(k.split('-')[0], {})
            if c.get('i') and k.split('-')[0] != k: v['i'] = c['i']; v.setdefault('m', c.get('m', ''))
    write('assets/compare.json', json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    fh = rd('food.html'); area = {}; tb = [re.sub(r' \d+$', '', H.unescape(x)) for x in re.findall(r'data-t="g\d+"[^>]*>(.*?)</button>', fh)]
    for i, g in enumerate(re.findall(r'<div class="hub-tiles hub-g" data-k="g\d+"[^>]*>(.*?)</div>', fh, re.S)):
        for u, n in re.findall(r'<a href="/([\w-]+\.html)"[^>]*>(.*?)<', g):
            if os.path.exists(os.path.join(root, u)): area[u] = (tb[i], n)
    body = {u: rd(u) for u in area}; L = []
    for p in json.loads(rd('scripts/klink/build/shops.json')):
        z = p.get('_') or {}; hit = None
        for u, s in body.items():
            x = next((w for w in [p['n']['ko']] + (z.get('names') or []) if H.escape(w, quote=False) in s or w in s), None)
            if x: hit = u; break
        if not hit: continue
        L.append({k: v for k, v in dict(k=p['id'], n=p['n']['ko'], d=(p.get('d') or {}).get('ko'), a=area[hit][0], g=area[hit][1], u='/' + hit, y=p['lat'], x=p['lng'], w=1 if p.get('ax') else 0, h=z.get('hours') or '', o=p.get('closed') or []).items() if v not in ('', 0, None)})
        L[-1].setdefault('o', [])
    # F40 여행 글에서 내 날짜로 코스 확인: 지역마다 추천 코스의 장소 이름·쉬는 요일·여는 계절·시간 확인 여부 (assets/course-check.json)
    BY = {p['id']: p for p in P}; sp = json.loads(rd('klink/around.json')).get('spots', {}); cc = {}
    def known(p):
        h = str((((sp.get(p['id']) or {}).get('s') or {}).get('facts') or {}).get('hours') or '')
        if h: return bool(re.search(r'\d|상시|24시간|언제나|연중|자유', h)) and not re.match(r'^(현지|방문 전|공식)?\s*확인', h)
        return not p.get('est') and not p.get('hx')
    for r, x in ar.items():
        cs = [[[[BY[i]['n']['ko'], BY[i].get('closed') or [], BY[i].get('season') or 0, 1 if known(BY[i]) else 0] for i in d['ids'] if i in BY] for d in c['days']] for c in (x.get('courses') or []) if any(i in BY for d in c['days'] for i in d['ids'])]
        if cs: cc[r] = cs
    write('assets/course-check.json', json.dumps(cc, ensure_ascii=False, separators=(',', ':')))
    write('assets/shops.json', json.dumps(L, ensure_ascii=False, separators=(',', ':')))
    # E14 '하나씩 답하기'가 뜨는 계산기: 자리를 미리 비운다(site.css .at-tool[data-ask])
    for f in json.loads(rd('scripts/ask_pages.json')):
        if os.path.exists(os.path.join(root, f)):
            t = rd(f); u = re.sub(r'(<(?:div|section)[^>]*class="[^"]*\bat-tool\b[^"]*")(?![^>]*data-ask)', r'\1 data-ask="1"', t, count=1)
            if u != t: write(f, u)
    # 2026-12-29 E30 '한 줄로 넣기'가 뜨는 계산기: 자리를 미리 비운다(site.css .at-tool[data-line])
    for f in json.loads(rd('scripts/line_pages.json')):
        if os.path.exists(os.path.join(root, f)):
            t = rd(f); u = re.sub(r'(<(?:div|section)[^>]*class="[^"]*\bat-tool\b[^"]*")(?![^>]*data-(?:line|ask))', r'\1 data-line="1"', t, count=1)
            if u != t: write(f, u)
    return len(out), len(L), travel_map(root, write, P, R, ar)


# F43 여행 글을 지도에서 고르기(2026-12-28 대표 시안 승인): 나라 윤곽·지역 자리·그 지역 글·추천 코스 첫날·대표 사진. 글 목록(travel.html)과 K링크에 있는 것만 모은다. '지도'를 눌렀을 때만 받는다
BIG = 'seoul busan jeju gyeongju gangneung jeonju yeosu sokcho daegu andong danyang tongyeong mokpo ulleungdo osaka tokyo sapporo okinawa taipei hongkong bangkok danang singapore cebu guam bali shanghai beijing hanoi hochiminh fukuoka kualalumpur phuket kagoshima boracay kaohsiung qingdao'.split()


def travel_map(root, write, P, R, ar):
    rd = lambda f: open(os.path.join(root, f), encoding='utf-8').read()
    fr = json.loads(rd('klink/from.json')) if os.path.exists(os.path.join(root, 'klink/from.json')) else {}
    base = json.loads(rd('klink/geo/_base.json')); core = rd('scripts/klink/src/core.js')
    LL = {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r"(?m)^\s*'?([a-z_]+)'?:\s*\{\s*lat:\s*([\d.-]+),\s*lng:\s*([\d.-]+)", core)}
    ov = json.loads(rd('scripts/klink/build/overseas.json')); CC = ov['countries']
    for k, v in ov['regions'].items(): LL.setdefault(k, (v.get('lat'), v.get('lng')))
    W = 358
    def proj(x0, x1, y0, y1, k):
        s = W / ((x1 - x0) * k); return (lambda x, y: (round((x - x0) * k * s, 1), round((y1 - y) * s, 1))), [W, round((y1 - y0) * s)]
    def path(rings, f, box=None, tol=0):
        o = []
        for r in rings:
            if box and not any(box[0] < x < box[1] and box[2] < y < box[3] for x, y in r): continue
            q = []
            for x, y in r:
                z = f(x, y)
                if not q or abs(z[0] - q[-1][0]) + abs(z[1] - q[-1][1]) > tol: q.append(z)
            if len(q) > 2: o.append('M' + 'L'.join(f'{a:g},{b:g}' for a, b in q) + 'z')
        return ''.join(o)
    f0, b0 = proj(125.9, 131.05, 33.05, 38.65, .8); f1, b1 = proj(94, 150, -11, 46, .94)
    M = [{'b': b0, 'd': path(base['korea'], f0, tol=.6)}, {'b': b1, 'd': path(base['world'], f1, (90, 154, -14, 50), .4)}]
    BY = {p['id']: p for p in P}; sp = json.loads(rd('klink/around.json')).get('spots', {}); th = rd('travel.html'); L = {}
    for g in (0, 1):
        m = re.search(r'<div class="hub-list hub-g" data-k="g%d"[^>]*>(.*?)</div>' % g, th, re.S)
        for u, n in re.findall(r'<a href="/([\w-]+)\.html"[^>]*>(.*?)</a>', m[1] if m else ''):
            r = (fr.get(u) or [None])[0]
            if r and LL.get(r) and LL[r][0]: L.setdefault(r, [g, []])[1].append((u, H.unescape(re.sub('<[^>]+>', '', n))))
    strip = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub('<[^>]+>', '', s))).strip(); O = []
    for r, (g, A) in L.items():
        A.sort(key=lambda x: (x[0] != 'travel-' + r, len(x[0]))); x, y = (f0, f1)[g](LL[r][1], LL[r][0]); ph = None
        for u, _ in A[:3]:
            s = rd(u + '.html'); m = re.search(r'class="b-hph[^"]*"><img src="([^"]+)" alt="([^"]*)"[^>]*>\s*<figcaption>(.*?)</figcaption>', s, re.S)
            if m: ph = [m[1], H.unescape(m[2]), strip(m[3])]; break
        cs = ((ar.get(r) or {}).get('courses') or [])[:1]; ids = [i for d in cs[0]['days'] for i in d['ids'] if i in BY] if cs else []
        if not ph:
            for i in ids:
                q = ((sp.get(i) or {}).get('s') or {}).get('photo')
                if q: ph = [q['src'], q.get('alt') or BY[i]['n']['ko'], '사진 ' + ' · '.join(z for z in (q.get('by') or q.get('credit') or '', q.get('lic') or q.get('license') or '') if z)]; break
        if not ph:   # 첫 화면 사진도 코스 사진도 없으면 글 안의 첫 사진(출처 줄이 있는 것만)
            for u, _ in A[:4]:
                m = re.search(r'<img src="(/assets/photos/[\w.-]+\.jpg)" alt="([^"]*)"[^>]*>\s*<figcaption>(.*?)</figcaption>', rd(u + '.html'), re.S)
                if m: ph = [m[1], H.unescape(m[2]), re.sub(r'^.*?(사진 )', r'\1', strip(m[3]))]; break
        o = {'k': r, 'n': (R.get(r) or {}).get('name') or r, 'm': g, 'x': x, 'y': y, 'a': [[u, n] for u, n in A]}
        if g: o['c'] = CC.get((R.get(r) or {}).get('cc') or '', [''])[0]
        if ids: o['d'] = len(cs[0]['days']); o['s'] = [[BY[i]['n']['ko'], (((sp.get(i) or {}).get('s') or {}).get('photo') or {}).get('src', '')] for i in [i for i in cs[0]['days'][0]['ids'] if i in BY][:4]]
        if ph: o['p'] = ph
        if r in BIG: o['b'] = BIG.index(r) + 1
        O.append(o)
    O.sort(key=lambda o: (o['m'], o['n'])); write('assets/travel-map.json', json.dumps({'m': M, 'r': O}, ensure_ascii=False, separators=(',', ':')))
    return len(O)
