# -*- coding: utf-8 -*-
"""places_more.py 를 반영한다(여러 번 돌려도 같은 결과).
  국내: build/places.json 에 없는 id만 붙인다(est=1, 비용 0).  해외: overseas_data.py 의 구역(Z) 끝에 P 줄을 넣는다.
  그다음 build_overseas.py(장소 반영) → 사이트 빌드 → K링크 묶기 순서로 돌린다."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import places_more as M
B = os.path.join(os.path.dirname(HERE), 'build', 'places.json')
P = json.load(open(B, encoding='utf-8')); have = {p['id'] for p in P}
BEST = {'day': 'day', 'am': 'am', 'eve': 'eve', 'night': 'night'}
MEAL = {'food': 'lunch'}
n = 0
for line in M.KR.strip().splitlines():
    f = [x.strip() for x in line.split('|')]
    i, c, r, la, lo, h, best, *meal = f[0].split()
    if i in have: continue
    ko, zh, en, ja, dko, den, st = f[1:8]
    O = {'night': [17.0, 23.0], 'food': [9.0, 20.0], 'cafe': [10.0, 21.0]}.get(c, [9.0, 18.0])
    if c == 'nature' or c == 'night': O = [0.0, 24.0]
    P.append(dict(id=i, c=c, r=r, cost=0, rsv=False, closed=[], prem=False, st=st,
                  n=dict(ko=ko, zh=zh, en=en, ja=ja), d=dict(ko=dko, en=den),
                  lat=float(la), lng=float(lo), o=O, best=BEST.get(best, 'day'), meal=(meal[0] if meal and meal[0] in ('lunch', 'dinner') else ('lunch' if best in ('lunch', 'dinner') and False else MEAL.get(c))), h=float(h), est=1))
    n += 1
json.dump(P, open(B, 'w', encoding='utf-8'), ensure_ascii=False)
print('국내 추가', n)
OVP = os.path.join(HERE, 'overseas_data.py'); s = open(OVP, encoding='utf-8').read()
lines = s.split('\n'); m = 0
for z, (after, label) in M.NEW_ZONES.items():
    if not any(l.startswith('Z ' + z + ' ') for l in lines):
        idx = max(k for k, l in enumerate(lines) if l.startswith('Z ' + after + ' ') or (l.startswith('P ') and k > [j for j, x in enumerate(lines) if x.startswith('Z ' + after + ' ')][0] and not any(lines[t].startswith(('Z ', 'C ')) for t in range([j for j, x in enumerate(lines) if x.startswith('Z ' + after + ' ')][0] + 1, k))))
        lines.insert(idx + 1, f'Z {z} | {label}')
for row in M.OV.strip().splitlines():
    z, rest = row.split(' | ', 1); pline = rest.rsplit(' | ', 1)[0]
    pid = pline.split()[1]
    if any(l.startswith('P ' + pid + ' ') for l in lines): continue
    zi = [k for k, l in enumerate(lines) if l.startswith('Z ' + z + ' ')][0]
    k = zi + 1
    while k < len(lines) and lines[k].startswith('P '): k += 1
    lines.insert(k, pline); m += 1
open(OVP, 'w', encoding='utf-8').write('\n'.join(lines))
print('해외 추가', m)
