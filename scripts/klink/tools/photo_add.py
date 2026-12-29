# -*- coding: utf-8 -*-
"""고른 장소 사진 넣기 (2026-12-29 C18). python3 scripts/klink/tools/photo_add.py <klink-data 폴더> <고른 목록.txt: '장소id 번호'> [queue 저장할 파일]
사진 후보(wiki/wiki-*.json 의 ph)에서 고른 번호를 scripts/photos.json(출처·지은이·쓰임 조건)과 place_photos.json 에 적는다. 상업 이용이 되는 것만 후보에 들어 있다."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PF, MF = os.path.join(R, '..', 'photos.json'), os.path.join(R, 'place_photos.json')
D, M = json.load(open(PF, encoding='utf-8')), json.load(open(MF, encoding='utf-8')); P = {p['id']: p for f in ('places.json', 'shops.json') for p in json.load(open(os.path.join(R, 'build', f), encoding='utf-8'))}
W = {x['id']: x for f in glob.glob(sys.argv[1] + '/wiki/wiki-*.json') for x in json.load(open(f, encoding='utf-8'))}; Q = []; n = 0


def lic(s):
    s = s.strip(); m = re.match(r'CC BY(-SA)?\s*([\d.]+)?', s, re.I)
    if m: v = m[2] or '4.0'; k = 'by-sa' if m[1] else 'by'; return k, v, f'https://creativecommons.org/licenses/{k}/{v}/'
    if re.match(r'KOGL Type 1', s, re.I): return 'kogl1', '', 'https://www.kogl.or.kr/info/license.do'
    if re.match(r'CC0', s, re.I): return 'cc0', '1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'
    if re.match(r'(Public domain|PD)', s, re.I): return 'pdm', '1.0', 'https://creativecommons.org/publicdomain/mark/1.0/'


for l in open(sys.argv[2], encoding='utf-8'):
    if not l.strip(): continue
    i, k = l.split()[:2]; x = (W.get(i) or {}).get('ph') or []; k = int(k) - 1
    if k >= len(x) or i not in P: print('없음', l.strip()); continue
    f = x[k]; z = lic(f['lic']); name = 'kp-' + i.replace('_', '-')
    if not z: print('조건 모름', i, f['lic']); continue
    nm = P[i]['n']['ko']; u = f['url'].split('?')[0]
    D[name] = {'id': 'commons:' + f['f'], 'title': f['f'], 'url': u, 'creator': re.sub(r'\s+', ' ', f.get('by') or '')[:80] or None, 'creator_url': None, 'license': z[0], 'license_version': z[1], 'license_url': z[2], 'foreign_landing_url': f['page'].split('?')[0], 'source': 'wikimedia', 'width': f['w'], 'height': f['h'], 'alt': nm, 'caption': nm}
    M[i] = name; n += 1; Q.append([name, u])
json.dump(D, open(PF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(M, open(MF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('사진', n)
if len(sys.argv) > 3:
    old = json.load(open(sys.argv[3], encoding='utf-8')) if os.path.exists(sys.argv[3]) else []; new = {a: b for a, b in old + Q}; json.dump([[a, b] for a, b in new.items()], open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
