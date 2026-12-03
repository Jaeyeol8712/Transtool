"""2026-12-04: 시군구 경계 GeoJSON(npm korea-sigungu-geocoding 의 geoData, MIT)에서 새 국내 지역을 geo.json에 더합니다.
npm 패키지의 dist/geoData.js 안 객체를 JSON으로 저장해 넘깁니다(코드를 실행하지 않고 읽기만 함). 바다가 없는 내륙 지역용(add_region_from_neigh.py 와 같은 그리기 방식).
usage: python3 add_region_from_sigungu.py <sigungu.json> <sig_cd> <region> <kostat_code> <ko> <zh> <en> <ja>"""
import ast, json, math, os, re, sys
from shapely.geometry import Point, Polygon, box, shape
from shapely.ops import unary_union, transform
from shapely.geometry.polygon import orient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIG, sigcd, rid, code, *names = sys.argv[1:]
G = os.path.join(ROOT, 'build', 'geo.json')
geo = json.load(open(G, encoding='utf-8'))
places = {p['id']: p for p in json.load(open(os.path.join(ROOT, 'build', 'places.json'), encoding='utf-8')) if p['r'] == rid}
src = open(os.path.join(ROOT, 'tools', 'build_geo.py'), encoding='utf-8').read()
i = src.index('ZONES = {') + len('ZONES = ')
ZONES = ast.literal_eval(src[i:src.index('\n}\n', i) + 2])


def rings_of(g, nd):
    out = []
    for p in ([g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))):
        if p.is_empty or p.geom_type != 'Polygon':
            continue
        p = orient(p, sign=-1.0)  # 화면은 바깥 고리가 시계 방향이어야 땅으로 그림
        out.append([[[round(x, nd), round(y, nd)] for x, y in r.coords] for r in [p.exterior] + list(p.interiors)])
    return out


def proj(lat0, lng0):
    kx = math.cos(math.radians(lat0)) * 111320.0; ky = 110574.0
    return (lambda x, y, z=None: ((x - lng0) * kx, (y - lat0) * ky)), (lambda x, y, z=None: (x / kx + lng0, y / ky + lat0))


feats = json.load(open(SIG, encoding='utf-8'))['features']
pool = [shape(f['geometry']).buffer(0).simplify(0.001) for f in feats if f['properties']['sig_cd'] != sigcd]
land = next(shape(f['geometry']).buffer(0) for f in feats if f['properties']['sig_cd'] == sigcd)
miss = [i for i, p in places.items() if land.distance(Point(p['lng'], p['lat'])) > 0.005]
print(rid, 'area deg2', round(land.area, 4), 'bounds', [round(x, 3) for x in land.bounds], 'outside', miss)
minx, miny, maxx, maxy = land.bounds
ex = max(maxx - minx, maxy - miny) * 0.35
ctx = box(minx - ex, miny - ex, maxx + ex, maxy + ex)
around = unary_union([g for g in pool if g.intersects(ctx)]).intersection(ctx).difference(land.buffer(0.002))
def neigh_rings():
    """바탕 땅(내륙 전용) + 이웃 경계. 화면이 구멍 있는 도형·반시계 방향을 바다로 뒤집어 그리므로
    격자로 잘라 구멍을 없애고 시계 방향으로 맞춥니다."""
    out = []
    x0, y0, x1, y1 = ctx.bounds
    n = 6
    cells = [box(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (j + 1) / n)
             for i in range(n) for j in range(n)]
    fill = ctx.difference(unary_union([land.buffer(0.002), around.simplify(0.003)]))  # 겹치면 색이 뒤집혀 빈 곳만
    for src, tol in ([(fill.intersection(c), 0.0) for c in cells] + [(around.simplify(0.003), 0.0)]):
        for g in ([src] if src.geom_type == 'Polygon' else list(getattr(src, 'geoms', []))):
            if g.is_empty or g.geom_type != 'Polygon' or g.area < 1e-6:
                continue
            ring = list(orient(Polygon(g.exterior), sign=-1.0).exterior.coords)
            out.append([[[round(x, 3), round(y, 3)] for x, y in ring]])
    return out


reg = {'munis': [{'code': code, 'n': names, 'g': rings_of(land.simplify(0.0012), 4)}],
       'neigh': neigh_rings(), 'districts': [], 'water': []}
for zid, ids, zn in ZONES[rid]:
    ids = [i for i in ids if i in places]
    ps = [places[i] for i in ids]
    lat0 = sum(p['lat'] for p in ps) / len(ps); lng0 = sum(p['lng'] for p in ps) / len(ps)
    f, inv = proj(lat0, lng0)
    blob = unary_union([Point(f(p['lng'], p['lat'])).buffer(850) for p in ps]).convex_hull.buffer(250)
    bll = transform(inv, blob).intersection(land.buffer(0.0005))
    if bll.is_empty:
        bll = transform(inv, blob)
    reg['districts'].append({'id': zid, 'n': zn, 'ids': ids, 'g': rings_of(bll.simplify(0.0006), 4), 'kind': 'zone'})
    for i in ids:
        geo['pd'][i] = zid
    la = [p['lat'] for p in ps]; lo = [p['lng'] for p in ps]
    lat0 = (min(la) + max(la)) / 2; lng0 = (min(lo) + max(lo)) / 2
    f, inv = proj(lat0, lng0)
    xy = [f(p['lng'], p['lat']) for p in ps]
    w = max(x for x, _ in xy) - min(x for x, _ in xy); h = max(y for _, y in xy) - min(y for _, y in xy)
    side = min(max(max(w, h) + 2200, 2400), 9000)
    sq = box(-side / 2, -side / 2, side / 2, side / 2)
    all_land = unary_union([land, ctx])  # 내륙 지역 전용: 빈 곳이 바다로 보이지 않게
    land_m = transform(f, all_land.intersection(transform(inv, sq).buffer(0.01))).intersection(sq)
    focus = unary_union([Point(x, y).buffer(700) for x, y in xy]).convex_hull.buffer(300).intersection(sq).intersection(land_m.buffer(1))
    ints = lambda g: [[[[int(x), int(y)] for x, y in r] for r in poly] for poly in rings_of(g.simplify(side / 900), 0)]
    geo['diorama'][zid] = {'c': [round(lat0, 5), round(lng0, 5)], 's': round(side), 'land': ints(land_m), 'focus': ints(focus), 'water': []}
left = [i for i in places if i not in geo['pd']]
if left:
    raise SystemExit(f'구역에 없는 장소: {left}')
geo['regions'][rid] = reg
open(G, 'w', encoding='utf-8').write(json.dumps(geo, ensure_ascii=False, separators=(',', ':')))
