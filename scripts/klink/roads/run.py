# -*- coding: utf-8 -*-
"""2026-12-29 K130~K133·C24·C20: 오픈스트리트맵 길 자료로 장소 사이 시간·길 모양·높낮이와 둘레 시설, 이름이 같은 곳을 찾는다.
깃허브 작업(klink-roads.yml)에서만 돈다: python3 run.py <묶음> <단계>
  pbf   지역 둘레만 잘라 합친다(한국은 전체도 남긴다)
  poi   역·화장실·주차장·이름 있는 곳
  way   OSRM(car 5001, foot 5002, 한국 도시 사이 car 5003)이 떠 있을 때 시간표와 길 모양
자료: © OpenStreetMap 기여자(ODbL), 높이: SRTM(공개 자료)"""
import difflib, gzip, json, math, os, re, struct, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('WORK', '/mnt/w'); OUT = os.path.join(W, 'out'); os.makedirs(OUT, exist_ok=True)
G = sys.argv[1]; Q = json.load(open(os.path.join(H, f'nodes-{G}.json'), encoding='utf-8'))
SRC = {'kr': ['asia/south-korea'], 'jp': ['asia/japan/' + x for x in ('hokkaido', 'tohoku', 'kanto', 'chubu', 'kansai', 'chugoku', 'shikoku', 'kyushu')], 'tw': ['asia/taiwan'], 'c2': ['asia/china/' + x for x in ('sichuan', 'liaoning', 'guangxi', 'zhejiang', 'heilongjiang', 'yunnan', 'fujian', 'shaanxi')], 'cn': ['asia/china/' + x for x in ('beijing', 'shanghai', 'shandong', 'hunan', 'hong-kong', 'macau')],
       'sea': ['asia/vietnam', 'asia/cambodia', 'asia/laos'], 'th': ['asia/thailand'], 'ph': ['asia/philippines'], 'my': ['asia/malaysia-singapore-brunei', 'asia/indonesia/nusa-tenggara'], 'gm': ['australia-oceania/american-oceania']}
SRC.update({k + 'x': v for k, v in list(SRC.items())}); SRC['jpx'] = ['asia/japan/chubu']; SRC['cnx'] = ['asia/china/' + x for x in ('beijing', 'shandong', 'hunan')]; SRC['c2x'] = ['asia/china/' + x for x in ('zhejiang', 'guangxi', 'heilongjiang')]   # 자리 옮긴 지역만 다시
sh = lambda c: subprocess.run(c, shell=True, check=True)


def hav(a, b, c, d):
    r = math.radians; x = math.sin(r(c - a) / 2) ** 2 + math.cos(r(a)) * math.cos(r(c)) * math.sin(r(d - b) / 2) ** 2; return 12742 * math.asin(math.sqrt(x))


def boxes():
    L = []
    for r, v in Q['reg'].items():
        la = [x[1] for x in v['n']] + [v['c'][0]]; ln = [x[2] for x in v['n']] + [v['c'][1]]; m = .06
        L.append([round(min(ln) - m, 4), round(min(la) - m, 4), round(max(ln) + m, 4), round(max(la) + m, 4)])
    return L


def pbf():
    os.chdir(W); parts = []
    for u in SRC[G]:
        n = u.split('/')[-1]; sh(f'curl -fsSL --retry 5 -o {n}.osm.pbf https://download.geofabrik.de/{u}-latest.osm.pbf && ls -la {n}.osm.pbf')
        from shapely.geometry import box, mapping   # 상자가 겹치면 하나로 합쳐 한 번에 자른다(상자마다 따로 자르면 메모리가 모자람)
        from shapely.ops import unary_union
        u_ = unary_union([box(*b) for b in boxes()]); g_ = mapping(u_ if u_.geom_type == 'MultiPolygon' else __import__('shapely.geometry', fromlist=['MultiPolygon']).MultiPolygon([u_]))
        json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {}, 'geometry': g_}]}, open('area.geojson', 'w')); sh(f'osmium extract -p area.geojson -s complete_ways --overwrite -o {n}-a.osm.pbf {n}.osm.pbf && ls -la {n}-a.osm.pbf'); parts.append(n + '-a.osm.pbf')
        if G != 'kr': os.remove(n + '.osm.pbf')
    sh('osmium merge --overwrite -o area.osm.pbf ' + ' '.join(parts)); sh('rm -f ' + ' '.join(parts) + '; ls -la')


def feats(expr, name):
    f = f'{W}/{name}.osm.pbf'; o = f'{W}/{name}.geojsonseq'
    sh(f'osmium tags-filter --overwrite -o {f} {W}/area.osm.pbf {expr} && osmium export --overwrite -f geojsonseq -x print_record_separator=false --add-unique-id=type_id -o {o} {f}')
    for l in open(o, encoding='utf-8'):
        try: d = json.loads(l)
        except Exception: continue
        g = d['geometry']; c = []
        def walk(x):
            if isinstance(x[0], (int, float)): c.append(x)
            else: [walk(y) for y in x]
        walk(g['coordinates'])
        if not c: continue
        yield d['properties'], sum(x[1] for x in c) / len(c), sum(x[0] for x in c) / len(c), str(d.get('id', '')), len(c)


class Grid:
    def __init__(s, st=.02): s.g = {}; s.st = st
    def add(s, la, ln, v): s.g.setdefault((int(la / s.st), int(ln / s.st)), []).append((la, ln, v))
    def near(s, la, ln, km):
        n = int(km / 111 / s.st) + 1; m = int(km / 111 / max(.2, math.cos(math.radians(la))) / s.st) + 1; a, b = int(la / s.st), int(ln / s.st)
        for i in range(a - n, a + n + 1):
            for j in range(b - m, b + m + 1):
                for x in s.g.get((i, j), ()):
                    d = hav(la, ln, x[0], x[1])
                    if d <= km: yield d, x[2], x[0], x[1]


nm = lambda s: re.sub(r'[^0-9a-z가-힣ぁ-んァ-ヶー一-龥à-ỹ]', '', re.sub(r'\(.*?\)|（.*?）', '', (s or '').lower()))
def like(a, b):
    a, b = nm(a), nm(b)
    if len(a) < 2 or len(b) < 2: return 0
    if a == b: return 1
    if a in b or b in a: return .8 + .15 * min(len(a), len(b)) / max(len(a), len(b))
    return difflib.SequenceMatcher(None, a, b).ratio() * .95


def poi():
    st, wc, pk, al = Grid(), Grid(), Grid(), Grid()
    for p, la, ln, i, n in feats('n/railway=station,halt nwr/public_transport=station nwr/station=subway', 'st'):
        if any(p.get(k) for k in ('disused', 'abandoned')) or p.get('usage') == 'tourism' or not p.get('name') or p.get('bus') == 'yes' or p.get('amenity') == 'bus_station': continue
        if p.get('railway') not in ('station', 'halt') and p.get('station') != 'subway' and not any(p.get(k) == 'yes' for k in ('subway', 'train', 'light_rail', 'monorail')): continue
        t = 's' if (p.get('station') == 'subway' or p.get('subway') == 'yes') else 'm' if (p.get('station') in ('light_rail', 'monorail') or p.get('light_rail') == 'yes' or p.get('monorail') == 'yes') else 't'
        st.add(la, ln, {'t': t, **{k: p[k] for k in ('name', 'name:ko', 'name:en', 'name:zh', 'name:ja', 'name:zh-Hans', 'ref') if p.get(k)}})
    for p, la, ln, i, n in feats('nwr/amenity=toilets', 'wc'):
        if p.get('access') in ('private', 'no', 'customers'): continue
        wc.add(la, ln, {k: p[k] for k in ('fee', 'wheelchair', 'changing_table', 'opening_hours') if p.get(k)})
    for p, la, ln, i, n in feats('nwr/amenity=parking', 'pk'):
        if p.get('access') in ('private', 'no', 'residents', 'permit', 'employees'): continue
        pk.add(la, ln, {**{k: p[k] for k in ('fee', 'capacity', 'name', 'access') if p.get(k)}, 'w': n})
    for p, la, ln, i, n in feats('nwr/tourism nwr/historic nwr/leisure nwr/amenity nwr/shop nwr/natural nwr/man_made nwr/building nwr/place nwr/aerialway nwr/waterway nwr/landuse nwr/highway=pedestrian nwr/heritage nwr/attraction nwr/theatre', 'al'):
        if p.get('name'): al.add(la, ln, (p, i, n))
    print('역', sum(map(len, st.g.values())), '화장실', sum(map(len, wc.g.values())), '주차', sum(map(len, pk.g.values())), '이름', sum(map(len, al.g.values())), flush=True)
    R = {}
    for r, v in Q['reg'].items():
        for i, la, ln, n, c in v['n']:
            o = {}
            S = sorted(st.near(la, ln, 2.0), key=lambda x: x[0])[:3]
            if S: o['st'] = [[round(d * 1000), s, round(a, 5), round(b, 5)] for d, s, a, b in S]
            S = sorted(wc.near(la, ln, .6), key=lambda x: x[0])[:2]
            if S: o['wc'] = [[round(d * 1000), s, round(a, 5), round(b, 5)] for d, s, a, b in S]
            S = sorted(pk.near(la, ln, .7), key=lambda x: x[0])[:3]
            if S: o['pk'] = [[round(d * 1000), s, round(a, 5), round(b, 5)] for d, s, a, b in S]
            if n:
                B = []
                for d, (p, oid, cnt), a, b in al.near(la, ln, 6 if c != 'food' else 2):
                    s = 0
                    for k, l in (('name:ko', 'ko'), ('name', 'ko'), ('name:en', 'en'), ('name', 'en'), ('name:ja', 'ja'), ('name', 'ja'), ('name:zh', 'zh'), ('name', 'zh'), ('alt_name', 'ko'), ('alt_name:ko', 'ko'), ('official_name', 'ko'), ('int_name', 'en')):
                        if p.get(k) and n.get(l): s = max(s, like(p[k], n[l]))
                    if s >= .78: B.append((s - d * .03 + (.05 if any(p.get(k) for k in ('tourism', 'historic', 'leisure', 'natural')) else 0) + (.02 if cnt > 1 else 0) - (.12 if p.get('highway') or p.get('amenity') in ('parking', 'toilets', 'bus_station') or p.get('public_transport') else 0), s, d, p, oid, a, b))
                B.sort(key=lambda x: -x[0])
                if B: o['m'] = [[round(s, 2), round(d * 1000), oid, round(a, 5), round(b, 5), {k: p[k] for k in ('name', 'name:ko', 'name:en', 'opening_hours', 'website', 'contact:website', 'url', 'phone', 'contact:phone', 'fee', 'charge', 'wheelchair', 'tourism', 'historic', 'leisure', 'natural', 'amenity', 'shop', 'wikidata', 'wikipedia', 'start_date', 'ele') if p.get(k)}] for _, s, d, p, oid, a, b in B[:3]]
            if o: R[i] = o
    json.dump(R, open(f'{OUT}/poi-{G}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('장소', len(R), '이름 맞음', sum(1 for x in R.values() if x.get('m')), flush=True)


def get(u):
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(u, timeout=120).read())
        except Exception as e:
            c = getattr(e, 'code', 0)
            if c == 400:
                try: return json.loads(e.read())
                except Exception: return {}
            if k == 3: print('못 받음', u[:120], e, flush=True); return {}
            time.sleep(1 + k)


TILE = {}
def ele(la, ln):
    k = (math.floor(la), math.floor(ln))
    if k not in TILE:
        n = f'{"N" if k[0] >= 0 else "S"}{abs(k[0]):02d}{"E" if k[1] >= 0 else "W"}{abs(k[1]):03d}'
        try: TILE[k] = gzip.decompress(urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/skadi/{n[:3]}/{n}.hgt.gz', timeout=120).read())
        except Exception as e: print('높이 없음', n, e, flush=True); TILE[k] = b''
    b = TILE[k]
    if not b: return None
    s = int(math.sqrt(len(b) / 2)); y = (k[0] + 1 - la) * (s - 1); x = (ln - k[1]) * (s - 1); i, j = min(int(y), s - 2), min(int(x), s - 2); f, g = y - i, x - j
    v = [struct.unpack_from('>h', b, 2 * ((i + di) * s + j + dj))[0] for di, dj in ((0, 0), (0, 1), (1, 0), (1, 1))]
    if min(v) < -500: return None
    return v[0] * (1 - f) * (1 - g) + v[1] * (1 - f) * g + v[2] * f * (1 - g) + v[3] * f * g


def dec(s):
    L = []; i = la = ln = 0
    while i < len(s):
        for w in (0, 1):
            r = sh_ = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh_; sh_ += 5
                if b < 32: break
            d = ~(r >> 1) if r & 1 else r >> 1
            if w: ln += d
            else: la += d
        L.append((la / 1e5, ln / 1e5))
    return L


def enc(L):
    o = []; pa = pn = 0
    for la, ln in L:
        a, n = round(la * 1e5), round(ln * 1e5)
        for d in (a - pa, n - pn):
            v = ~(d << 1) if d < 0 else d << 1
            while v >= 32: o.append(chr((32 | (v & 31)) + 63)); v >>= 5
            o.append(chr(v + 63))
        pa, pn = a, n
    return ''.join(o)


def simp(L, m):
    if len(L) < 3: return L
    k = math.cos(math.radians(L[0][0])); P = [(a * 111320, b * 111320 * k) for a, b in L]; keep = [False] * len(L); keep[0] = keep[-1] = True; S = [(0, len(L) - 1)]
    while S:
        a, b = S.pop(); best = 0; bi = 0; ax, ay = P[a]; dx, dy = P[b][0] - ax, P[b][1] - ay; q = dx * dx + dy * dy or 1e-9
        for i in range(a + 1, b):
            t = max(0, min(1, ((P[i][0] - ax) * dx + (P[i][1] - ay) * dy) / q)); d = math.hypot(P[i][0] - ax - t * dx, P[i][1] - ay - t * dy)
            if d > best: best, bi = d, i
        if best > m: keep[bi] = True; S += [(a, bi), (bi, b)]
    return [x for x, y in zip(L, keep) if y]


def climb(L):
    P = []; tot = 0
    for (a, b), (c, d) in zip(L, L[1:]):
        km = hav(a, b, c, d) * 1000; n = max(1, int(km / 25))
        for i in range(n): P.append((tot + km * i / n, a + (c - a) * i / n, b + (d - b) * i / n))
        tot += km
    P.append((tot, *L[-1])); E = [ele(x[1], x[2]) for x in P]
    if any(e is None for e in E) or len(E) < 5: return None
    S = [sum(E[max(0, i - 3):i + 4]) / len(E[max(0, i - 3):i + 4]) for i in range(len(E))]; up = dn = 0; last = S[0]
    for e in S:
        if e - last > 3: up += e - last; last = e
        elif last - e > 3: dn += last - e; last = e
    g = 0
    for i in range(len(P)):
        j = i
        while j < len(P) - 1 and P[j][0] - P[i][0] < 150: j += 1
        if P[j][0] - P[i][0] >= 120: g = max(g, abs(S[j] - S[i]) / (P[j][0] - P[i][0]))
    return [round(up), round(dn), round(g * 100)]


def table(port, prof, A):
    n = len(A); co = ';'.join(f'{b:.5f},{a:.5f}' for a, b in A); d = get(f'http://127.0.0.1:{port}/table/v1/{prof}/{co}?annotations=duration,distance')
    return (d.get('durations'), d.get('distances'), [x['distance'] if x else None for x in d.get('sources') or []]) if d.get('code') == 'Ok' else (None, None, None)


def way():
    LEG = {tuple(x) for x in Q['legs']} | {tuple(x[::-1]) for x in Q['legs']}; tot = [0, 0]
    for r, v in Q['reg'].items():
        N = [['@' + r, *v['c']]] + [x[:3] for x in v['n']]; A = [(x[1], x[2]) for x in N]; n = len(N)
        cd, cm, cs = table(5001, 'driving', A); fd, fm, fs = table(5002, 'foot', A)
        o = {'r': r, 'id': [x[0] for x in N], 'snap': [[None if not cs or cs[i] is None else round(cs[i]), None if not fs or fs[i] is None else round(fs[i])] for i in range(n)], 'car': [], 'foot': [], 'geo': {}}
        for i in range(n):
            o['car'].append([None if not cd or cd[i][j] is None else [round(cd[i][j]), round(cm[i][j])] for j in range(n)]); o['foot'].append([None if not fm or fm[i][j] is None or hav(*A[i], *A[j]) > 6 else round(fm[i][j]) for j in range(n)])
        job = []
        for i in range(1, n):
            for j in range(i + 1, n):
                k = hav(*A[i], *A[j]); leg = (N[i][0], N[j][0]) in LEG
                if k < .03: continue
                f = o['foot'][i][j]
                if f and f <= 2600: job.append((i, j, 'f'))
                if o['car'][i][j] and (k <= 45 or leg) and not (f and f < 500): job.append((i, j, 'c'))
        def one(t):
            i, j, m = t; d = get(f'http://127.0.0.1:{5001 if m == "c" else 5002}/route/v1/{"driving" if m == "c" else "foot"}/{A[i][1]:.5f},{A[i][0]:.5f};{A[j][1]:.5f},{A[j][0]:.5f}?overview=full&geometries=polyline')
            if d.get('code') != 'Ok': return None
            L = dec(d['routes'][0]['geometry']); return t, enc(simp(L, 5 if m == 'f' else 14 if hav(*A[i], *A[j]) <= 9 else 45)), (climb(L) if m == 'f' and len(L) > 1 else None)
        with ThreadPoolExecutor(8) as ex:
            for x in ex.map(one, job):
                if x: o['geo'].setdefault(f'{N[x[0][0]][0]}~{N[x[0][1]][0]}', {})[x[0][2]] = [x[1], x[2]] if x[2] else [x[1]]
        json.dump(o, open(f'{OUT}/way-{r}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); tot[0] += 1; tot[1] += len(job); print(r, n, len(job), flush=True)
    print('지역', *tot)
    if G == 'kr':
        R = list(Q['reg']); H_ = Q['home']; A = [(x[1], x[2]) for x in H_] + [tuple(Q['reg'][r]['c']) for r in R]; co = ';'.join(f'{b:.5f},{a:.5f}' for a, b in A)
        d = get(f'http://127.0.0.1:5003/table/v1/driving/{co}?annotations=duration,distance'); s = d.get('durations'); m = d.get('distances')
        json.dump({'ids': [x[0] for x in H_] + ['@' + r for r in R], 'dur': [[None if y is None else round(y) for y in x] for x in s] if s else None, 'dist': [[None if y is None else round(y) for y in x] for x in m] if m else None}, open(f'{OUT}/inter-kr.json', 'w'), separators=(',', ':')); print('도시 사이', bool(s))


{'pbf': pbf, 'poi': poi, 'way': way}[sys.argv[2]]()
