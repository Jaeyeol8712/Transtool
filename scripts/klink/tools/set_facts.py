# -*- coding: utf-8 -*-
"""공식 안내로 확인한 시간·쉬는 요일·요금을 K링크 장소에 넣는다 (2026-12-23 대표 컨펌 K8).

쓰는 법: python3 scripts/klink/tools/set_facts.py facts.json   {"장소 id": {"o":[9,17.5], "closed":[1], "cost":9000, "st":"주소", "d":"한 줄", "lat":..,"lng":..}}
- 국내: build/places.json 을 바로 고친다. cost 를 주면 est('현지 확인')를 지워 경비에 더해지게 한다(0 = 무료로 확인).
- 해외: overseas_data.py 의 P 줄에 o=8-17 · x=1 을 넣고 build_overseas.py 를 돌린다. 금액은 K링크가 원화로 계산하지 않으므로 넣지 않는다.
closed 는 0=일 … 6=토."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(os.path.dirname(HERE), 'build', 'places.json')
F = json.load(open(sys.argv[1], encoding='utf-8'))
P = json.load(open(B, encoding='utf-8')); by = {p['id']: p for p in P}
OVP = os.path.join(HERE, 'overseas_data.py'); lines = open(OVP, encoding='utf-8').read().split('\n')
at = {l.split()[1]: k for k, l in enumerate(lines) if l.startswith('P ')}
num = lambda x: f'{x:g}'
kr = ov = 0
for i, f in F.items():
    if i not in by: raise SystemExit('없는 장소: ' + i)
    if i in at:
        k = at[i]; head, *rest = lines[k].split(' | ')
        tok = [t for t in head.split() if not (t.startswith('o=') and 'o' in f) and not (t.startswith('x=') and 'closed' in f)]
        if 'lat' in f: tok[3], tok[4] = f"{f['lat']:.4f}", f"{f['lng']:.4f}"
        if 'o' in f: tok.append('o=' + '-'.join(num(x) for x in f['o']))
        if f.get('closed'): tok.append('x=' + ','.join(str(x) for x in f['closed']))
        lines[k] = ' | '.join([' '.join(tok)] + rest); ov += 1
    else:
        p = by[i]
        for k in ('o', 'closed', 'st', 'lat', 'lng', 'h', 'best'):
            if k in f: p[k] = [float(x) for x in f[k]] if k == 'o' else f[k]
        if 'd' in f: p['d']['ko'] = f['d']
        if 'cost' in f: p['cost'] = f['cost']; p.pop('est', None)
        kr += 1
json.dump(P, open(B, 'w', encoding='utf-8'), ensure_ascii=False)
if ov:
    open(OVP, 'w', encoding='utf-8').write('\n'.join(lines))
    subprocess.run([sys.executable, os.path.join(HERE, 'build_overseas.py')], check=True)
    # build_overseas.py 는 places.json 에만 있는 값(요금 fee·계절 season·고친 이름 n)을 모른다. 이번에 고치지 않은 장소는 앞의 값을 되살린다 (2026-12-25)
    R = json.load(open(B, encoding='utf-8'))
    for p in R:
        q = by.get(p['id'])
        if q and p['id'] not in F: p.update({k: q[k] for k in ('fee', 'season', 'n') if k in q})
    pos = {i: k for k, i in enumerate(by)}; R.sort(key=lambda p: pos.get(p['id'], len(pos)))   # 차례도 앞과 같게
    json.dump(R, open(B, 'w', encoding='utf-8'), ensure_ascii=False)
print('국내', kr, '해외', ov)
