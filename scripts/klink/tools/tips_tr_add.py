# -*- coding: utf-8 -*-
"""꿀팁 외국어 넣기 (2026-12-29 C22). 줄마다 '번호|영어|중국어|일본어', 번호는 목록 파일(JSON: [순위,지역,장소id,순번,짧은 말])의 자리.
  python3 scripts/klink/tools/tips_tr_add.py 목록.json 옮긴글.txt …
한 장소의 꿀팁이 모두 있어야 넣는다. 전화·요금·시간 숫자가 원문과 다르면 멈춘다."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'tips_tr.json')
O = json.load(open(sys.argv[1], encoding='utf-8')); T = {}
for f in sys.argv[2:]:
    for l in open(f, encoding='utf-8'):
        p = l.rstrip('\n').split('|')
        if len(p) == 4 and all(p): T[int(p[0])] = p[1:]
        elif l.strip(): raise SystemExit('칸 수가 다름: ' + l)
num = lambda s: sorted(set(re.findall(r'\d{3,}', re.sub(r'(?<=\d),(?=\d{3})', '', s).replace(':', '')))) 
E, by = [], {}
for i, o in enumerate(O):
    by.setdefault(o[2], []).append(i)
    if i not in T: continue
    a = {x.lstrip('0') for x in num(o[4])}
    for k, t in zip(('en', 'zh', 'ja'), T[i]):
        b = {x.lstrip('0') for x in num(t)}
        if '…' in t: E.append(f'{i} {k} 줄임표')
        for x in b - a:
            if x == '1000' and '천' in o[4]: continue
            if not any(x in (y + '000', y + '00', y + '0000', y + '30') for y in re.findall(r'\d+', o[4])): E.append(f'{i} {k} 없는 숫자 {x}: {o[4]} → {t}')
        for x in a - b:
            if not re.search(x[:-2] or x, t) : E.append(f'{i} {k} 빠진 숫자 {x}: {o[4]} → {t}')
if E: raise SystemExit('넣지 않았습니다\n- ' + '\n- '.join(E))
D = json.load(open(F, encoding='utf-8')); n = 0
for pid, L in by.items():
    if all(i in T for i in L): D[pid] = {k: [T[i][j] for i in L] for j, k in enumerate(('en', 'zh', 'ja'))}; n += 1
json.dump(D, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('넣은 장소', n, '모두', len(D))
