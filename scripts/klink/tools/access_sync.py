# -*- coding: utf-8 -*-
"""2026-12-28 대표 컨펌 C15 유모차·휠체어·주차, K109 시장·밥집 쉬는 날과 장날.
- 주차: 명소 안내(klink/spots)에 이미 있는 문장에서 뽑는다. 무료·유료·없음·있음이 분명한 것만. 요금 글귀는 그대로 둔다.
- 유모차·휠체어, 장날·쉬는 날: build/access.json (근거 주소와 함께 사람이 적는다. 모르면 적지 않는다).
장소 값: ac = {p:[코드, 한국어 글], w:[코드…]} · mk = [[끝자리…], 상설이면 1] · 쉬는 날은 cn·closed·cx 로 합친다."""
import json, os, re

FREE = re.compile(r'(?:주차(?:는|가|장은|장이)? ?(?:와 입장이 )?(?:모두 )?무료(?!\s*로 안내돼 있지)|무료 주차|주차가 무료|주차는 무료|무료로 안내)')
PART = re.compile(r'(?:최초|처음|첫|\d+시간|\d+분)[^,.]{0,8}(?:까지 )?무료|무료 (?:뒤|후|·)|무료인|제\d주차장|무료이고')
NONE = re.compile(r'(?:전용 |일반 |신사 |역 앞에 |공원 전용 일반 )?주차장이 없|주차가 어려|주차가 안 된|주차는 할 수 없|전용 주차장이 없')
PAID = re.compile(r'\d[\d,]*원|RM ?\d|유료')
HAVE = re.compile(r'주차 가능|주차장이 있|주차장 있음|주차장·화장실|대형 주차장|주차가 편')


def leaves(x):
    if isinstance(x, str): yield x
    elif isinstance(x, list):
        for y in x: yield from leaves(y)
    elif isinstance(x, dict):
        for k, y in x.items():
            if k not in ('src', 'photo', 'url'): yield from leaves(y)


def park_of(s):
    """→ [f 무료 · p 유료 · n 없음 · y 있음, 화면에 보일 글] 또는 None"""
    L = []
    for t in leaves(s):
        if '주차' not in t: continue
        L += [re.sub(r'\s+', ' ', z).strip(' .()') for z in re.split(r'(?<=[요다])\.?\s|(?<=\D), | · |[()]| / ', t) if '주차' in z]
    if not L: return None
    L = [z for z in dict.fromkeys(L) if not re.search(r'축제 때|기간엔|단풍철|성수기에는', z)]; short = lambda z: re.sub(r'^주차(?:는|비는|비가|요금은|장은)?:? ?', '', z).strip()
    end = lambda z: re.sub(r'(?:이에요|예요)$', '', short(z))
    for z in L:   # 요금이 적힌 짧은 말이 가장 쓸모 있다
        if re.match(r'^주차(?:는|:)? .*\d[\d,]*원', z) and len(z) <= 34: return ['p', end(z)]
    for z in L:
        if PART.search(z) and not NONE.search(z) and len(z) <= 34: return ['p', end(z)]
    for z in L:
        if NONE.search(z): return ['n', '']
    for z in L:
        if FREE.search(z) and not PART.search(z): return ['f', '']
    for z in L:
        if '유료' in z or PAID.search(z): return ['p', '']
    for z in L:
        if HAVE.search(z): return ['y', '']
    return None


def apply(P, spots, A):
    np = nw = nm = nc = 0; T = {}
    for p in P:
        if p.get('ev') or p.get('shop'): continue
        a = A.get(p['id']) or {}; s = (spots.get(p['id']) or {}).get('s') or {}; ac = {}
        k = park_of(s) or a.get('p')
        if k and k[0] == 'p' and len(k) > 1 and k[1] and re.search(r'할인|못|모르', k[1]): k = ['p', '']
        if k: ac['p'] = k if len(k) > 1 and k[1] else [k[0]]; np += 1; T[p['id']] = (p['n']['ko'], k)
        if a.get('w'): ac['w'] = a['w']; nw += 1
        if ac: p['ac'] = ac
        if a.get('mk'): p['mk'] = a['mk']; nm += 1
        for f in ('cn', 'closed', 'cx'):
            if a.get(f):
                if f == 'cx': p['cx'] = [x for x in p.get('cx') or [] if x not in a['cx']] + a['cx']
                else: p[f] = a[f]
                nc += 1
    return np, nw, nm, nc, T


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')); J = lambda f: json.load(open(os.path.join(root, f), encoding='utf-8'))
    S = {}
    for f in os.listdir(os.path.join(root, 'klink/spots')): S.update(J('klink/spots/' + f))
    r = apply(J('scripts/klink/build/places.json'), S, J('scripts/klink/build/access.json')); print('주차', r[0], '유모차·휠체어', r[1], '장날', r[2], '쉬는 날', r[3])
    for v in r[4].values(): print(*v)
