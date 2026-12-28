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
        elif fs.get(k): v = fs[k]; o['m'] = '서울에서 약 ' + (f'{v // 60}시간' if v >= 60 else '') + (f' {v % 60}분' if v % 60 else '')
        o['t'] = '·'.join(TAG[x] for x in f.split() if x in TAG)
        if k in R:
            o['k'] = k; o['p'] = cnt.get(k, 0)
            if (ar.get(k) or {}).get('courses'): o['k2'] = 1
        out[k] = {x: y for x, y in o.items() if y}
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
        L.append({k: v for k, v in dict(n=p['n']['ko'], d=(p.get('d') or {}).get('ko'), a=area[hit][0], g=area[hit][1], u='/' + hit, y=p['lat'], x=p['lng'], w=1 if p.get('ax') else 0, h=z.get('hours') or '', o=p.get('closed') or []).items() if v not in ('', 0, None)})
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
    return len(out), len(L)
