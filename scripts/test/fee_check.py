# -*- coding: utf-8 -*-
"""C13 같은 곳의 요금이 K링크 경비 값(places.json cost)과 화면 안내(명소 안내 fee)에서 어긋나지 않는지 본다. 올리기 전 시험(check_all.sh)에서 돌린다.
어른 요금이 안내에 숫자로 적혀 있는데 그 가운데 경비 값이 없으면 알린다. 표 종류가 여럿이라 다른 것이 맞는 곳은 OK 에 까닭과 함께 적는다."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OK = {'다누리아쿠아리움': '어른 요금은 방문 전 확인', '창덕궁 후원': '전각 3,000 + 후원 5,000', '남산서울타워 야경': '안내는 케이블카 요금', '수원 화령전': '요금표가 두 가지'}
P = {p['id']: p for p in json.load(open(os.path.join(R, 'scripts/klink/build/places.json'), encoding='utf-8'))}
bad, n = [], 0; d = os.path.join(R, 'klink/spots')
for f in os.listdir(d):
    for k, v in json.load(open(os.path.join(d, f), encoding='utf-8')).items():
        p = P.get(k); fee = (((v or {}).get('s') or {}).get('facts') or {}).get('fee') or ''
        x = [int(a.replace(',', '')) for a in re.findall(r'(\d[\d,]{2,})원', fee)]
        if not p or not p.get('cost') or not x: continue
        n += 1
        if p['cost'] not in x and p['n']['ko'] not in OK: bad.append(f"{p['n']['ko']}: 경비 {p['cost']:,}원 · 안내 {fee[:50]}")
print(f'요금 견주기 {n}곳 · 다름 {len(bad)}'); [print('  ✗', b) for b in bad]; sys.exit(1 if bad else 0)
