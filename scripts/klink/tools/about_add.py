# -*- coding: utf-8 -*-
"""장소 한 줄 소개 넣기 (2026-12-29 C19). 줄마다 '장소id|한국어|영어|중국어|일본어'.
  python3 scripts/klink/tools/about_add.py 줄.txt …
결과는 scripts/klink/build/about.json → tools/ways.py 가 klink/way/<지역>.json 의 a 칸에 넣는다. 꿀팁이 없는 곳에만 보인다.
네 언어의 숫자가 다르거나 한국어가 34자를 넘으면 넣지 않는다. 확인한 사실만 쓴다(위치·세운 때·지정 번호·크기). 요금·시간은 쓰지 않는다."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'build', 'about.json')
K = {p['id'] for p in json.load(open(os.path.join(R, 'build', 'places.json'), encoding='utf-8'))}
D = json.load(open(F, encoding='utf-8')) if os.path.exists(F) else {}; E = []; n = 0
num = lambda s: sorted(set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'(?<=\d),(?=\d{3})', '', s))))
for f in sys.argv[1:]:
    for l in open(f, encoding='utf-8'):
        p = [x.strip() for x in l.rstrip('\n').split('|')]
        if not l.strip(): continue
        if len(p) != 5 or not all(p): E.append('칸 수: ' + l.strip()); continue
        if p[0] not in K: E.append('모르는 장소: ' + p[0]); continue
        if len(p[1]) > 34: E.append(f'{p[0]} 길이 {len(p[1])}: {p[1]}')
        if any('…' in x for x in p): E.append(p[0] + ' 줄임표')
        if re.search(r'최고|완벽|꼭 가|\d원|₩|무료', p[1]): E.append(f'{p[0]} 쓰지 않는 말: {p[1]}')
        a = num(p[1])
        for k, x in zip(('en', 'zh', 'ja'), p[2:]):
            if [z for z in a if z not in num(x)] or [z for z in num(x) if z not in a]: E.append(f'{p[0]} {k} 숫자: {a} / {num(x)}')
        D[p[0]] = p[1:]; n += 1
if E: raise SystemExit('넣지 않았습니다\n- ' + '\n- '.join(E))
json.dump(dict(sorted(D.items())), open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('넣은 곳', n, '모두', len(D))
