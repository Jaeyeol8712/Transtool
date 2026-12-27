# -*- coding: utf-8 -*-
"""2026-12-27 K72: 모든 장소의 시간·요금을 아는 추천 코스 목록. 기준은 src/facts.js factOk(hoursKnown·feeKnown·factSrc)와 같다 — 바꿀 때 함께."""
import json, os, re


def _vague(s): return '확인' in s and not re.search(r'\d', re.sub(r'\([^)]*\)', '', s))


def judge(site, root):
    """(ok 함수, 장소, 자료) — 여행 글의 확인 표시(build.py F35)도 같은 기준을 쓴다"""
    fx = open(os.path.join(root, 'src', 'facts.js'), encoding='utf-8').read()
    free = re.compile(re.search(r'const FREE_RX = /(.+?)/;', fx).group(1))
    P = {p['id']: p for p in json.load(open(os.path.join(root, 'build', 'places.json'), encoding='utf-8'))}
    ov = {r['id'] for r in json.load(open(os.path.join(root, 'build', 'regions.json'), encoding='utf-8')) if r.get('ov')}
    A = json.load(open(os.path.join(site, 'klink', 'around.json'), encoding='utf-8')); SP = A['spots']

    def ok(i):
        p = P[i]; s = (SP.get(i) or {}).get('s') or {}; f = s.get('facts') or {}; h = str(f.get('hours') or '')
        if p['r'] not in ov and p.get('est'): return False
        if h:
            if _vague(h) or not (re.search(r'\d', h) or re.search('상시|24시간|언제나|연중|자유|제한 없|일출|해 뜨|해 진|저녁|마다|점포별', h)): return False
            if not any(not re.search('위키|wiki', x[0] + x[1], re.I) for x in s.get('src') or []): return False
        elif p.get('est') or p.get('hx'): return False
        if p['c'] in ('food', 'cafe', 'shop'): return True
        fe = f.get('fee'); unk = bool(fe) and not free.search(fe) and bool(re.search('^확인 필요|방문 전 확인|안내 없음|표기 없음', fe)); v = fe if fe and not unk else (p.get('fee') or fe)
        if v:
            if free.search(v): return True
            return (v == p.get('fee') or not unk) and not _vague(v) and bool(re.search(r'\d|무료|마다|별도|없음', v))
        return p.get('cost', 0) > 0 or (p.get('cost') == 0 and not p.get('est'))

    return ok, P, A


def items(site, root):
    ok, P, A = judge(site, root)
    out = []
    for r, g in A['regions'].items():
        cs = [c for c in g.get('courses') or [] if any(i in P for d in c['days'] for i in d['ids'])]
        for k, c in enumerate(cs):
            days = [[i for i in d['ids'] if i in P] for d in c['days']]; ids = [i for d in days for i in d]
            if len(ids) > 1 and all(ok(i) for i in ids): out.append({'r': r, 'k': k, 'd': [d for d in days if d]})
    return out
