import json, sys, os
root = sys.argv[1]; out = sys.argv[2]
src = lambda f: open(os.path.join(root, 'src', f), encoding='utf-8').read()
import json as _jm, hashlib
# 2026-12-23 글자 표준(크기 5·굵기 3)을 어기면 묶지 않는다: 고치는 법은 type_std.py --fix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import type_std as _ts
_bad = _ts.main(False)
if _bad: sys.exit('글자 표준을 어긴 곳 %d (tools/type_std.py): %s' % (len(_bad), ' / '.join(_bad[:5])))
# 2026-12-13 대표 '사이트가 무거워지지 않게': 데이터는 빈칸 없이 압축해 싣는다
# 2026-12-13 언어 나눠 받기: 본문에는 한국어(+영어 이름, 해외는 현지어 이름)만 싣고, 영어·중국어·일본어 설명/이름은 klink/i18n/<언어>.js 로 나눠
#   그 언어로 볼 때만 받는다(main 앞의 작은 스크립트가 미리 붙이고, 도중에 언어를 바꾸면 core.js plLoad 가 받아 다시 그린다).
_P = _jm.load(open(os.path.join(root, 'build', 'places.json'), encoding='utf-8'))
# 2026-12-24 대표 "맛집들도 K링크에 들어가게": 맛집 글의 가게(build/shops.json, tools/shops.py)는 장소 뒤에 붙인다. '_' 칸은 사이트 빌드(명소 안내)만 쓴다
_shp = os.path.join(root, 'build', 'shops.json'); _SH = _jm.load(open(_shp, encoding='utf-8')) if os.path.exists(_shp) else []
_dup = {p['id'] for p in _P} & {p['id'] for p in _SH}
if _dup: raise SystemExit('맛집과 장소의 id 가 같습니다: ' + ', '.join(sorted(_dup)))
for _p in _SH: _p.pop('_', None)
_P += _SH
# 2026-12-14 해외 장소 중국어·일본어 설명: build_overseas.py 가 places.json 을 다시 만들어도 남도록 따로 두고 여기서 채운다
_DI = os.path.join(root, 'build', 'desc_i18n.json')
if os.path.exists(_DI):
    _DIJ = _jm.load(open(_DI, encoding='utf-8'))
    for _p in _P:
        _t = _DIJ.get(_p['id'])
        if _t:
            _p.setdefault('d', {})
            if not _p['d'].get('zh'): _p['d']['zh'] = _t[0]
            if not _p['d'].get('ja'): _p['d']['ja'] = _t[1]
_ovr = (_jm.load(open(os.path.join(root, 'build', 'overseas.json'), encoding='utf-8')) or {}).get('regions', {}) if os.path.exists(os.path.join(root, 'build', 'overseas.json')) else {}
_LOCAL = {'jp': 'ja', 'tw': 'zh', 'hk': 'zh', 'mo': 'zh', 'cn': 'zh'}
_packs = {'en': {}, 'zh': {}, 'ja': {}}
for _p in _P:
    _n, _d = _p.get('n', {}), _p.get('d', {})
    _loc = _LOCAL.get((_ovr.get(_p['r']) or {}).get('cc'))
    _keepn = {'ko', 'en'} | ({_loc} if _loc else set())
    for _l in _packs:
        _nn = _n.get(_l) if _l not in _keepn else None
        _dd = _d.get(_l) or (_d.get('en') if _l != 'en' else None)
        if _nn or _dd: _packs[_l][_p['id']] = [_nn or 0, _dd or 0]
    _p['n'] = {k: v for k, v in _n.items() if k in _keepn}
    _p['d'] = {k: v for k, v in _d.items() if k == 'ko'} or {k: v for k, v in _d.items() if k == 'en'}
# 2026-12-28 C12 화면에 보이는 운영 시간·쉬는 날을 일정 계산에도 그대로 쓴다 + 배·물때·산·예약 표시(build/flags.json)
import hours_sync as _hs
_apf = sys.argv[3] if len(sys.argv) > 3 else ''
_hsn = _hs.apply(_P, (_jm.load(open(_apf, encoding='utf-8')).get('spots') or {}) if _apf and os.path.exists(_apf) else {}, _jm.load(open(os.path.join(root, 'build', 'flags.json'), encoding='utf-8')))
print('여는 시간 맞춤', _hsn)
import access_sync as _as   # 2026-12-28 C15 주차·유모차·휠체어 · K109 시장 쉬는 날·장날
print('주차·다니기·장날·쉬는 날', _as.apply(_P, (_jm.load(open(_apf, encoding='utf-8')).get('spots') or {}) if _apf and os.path.exists(_apf) else {}, _jm.load(open(os.path.join(root, 'build', 'access.json'), encoding='utf-8')))[:4])
_DEF = {'rsv': False, 'prem': False, 'closed': [], 'cost': None, 'meal': None, 'st': '', 'est': None}   # 2026-12-13 가볍게: 기본값은 빼고 core.js 가 채운다
_P = [{k: v for k, v in p.items() if not (k in _DEF and v == _DEF[k])} for p in _P]
# 2026-12-14 가볍게: 해외 장소는 페이지에 싣지 않고 klink/places-ov.json 으로 나눠, 시작 직후(또는 해외가 필요할 때) 받는다
_POV = [p for p in _P if p['r'] in _ovr]
places_all = _jm.dumps(_P, ensure_ascii=False, separators=(',', ':'))   # 명소 안내 파일·검색용 정적 목록은 해외까지 모두
_evp = os.path.join(root, 'build', 'events.json'); _EV = _jm.load(open(_evp, encoding='utf-8')) if os.path.exists(_evp) else []   # 2026-12-24 지역 행사(tools/events_data.py)
_evo = {p['id'] for p in _EV if p.pop('old', 0)}; _POV = [p for p in _POV if p['id'] not in _evo]; _P = [p for p in _P if p['id'] not in _evo]
events = _jm.dumps(_EV, ensure_ascii=False, separators=(',', ':'))
_P = [p for p in _P if p['r'] not in _ovr]
places = _jm.dumps(_P, ensure_ascii=False, separators=(',', ':'))
_ovtxt = _jm.dumps(_POV, ensure_ascii=False, separators=(',', ':'))
open(os.path.join(os.path.dirname(os.path.abspath(out)), 'places-ov.json'), 'w', encoding='utf-8').write(_ovtxt)
plov = hashlib.md5(_ovtxt.encode()).hexdigest()[:8]
_idir = os.path.join(os.path.dirname(os.path.abspath(out)), 'i18n'); os.makedirs(_idir, exist_ok=True)
_iv = {}
_tp = os.path.join(root, 'tips_tr.json')   # 2026-12-23 대표 컨펌 K15: 인기 장소 꿀팁의 영어·중국어·일본어. 없는 장소는 외국어 화면에서 꿀팁을 숨긴다
_tips = _jm.load(open(_tp, encoding='utf-8')) if os.path.exists(_tp) else {}
for _l, _pk in _packs.items():
    _js = 'window.__TIPS__=' + _jm.dumps({k: v[_l] for k, v in _tips.items() if v.get(_l)}, ensure_ascii=False, separators=(',', ':')) + ';' if _tips else ''
    _js += 'window.__PL_I18N__=window.__PL_I18N__||{};window.__PL_I18N__.' + _l + '=' + _jm.dumps(_pk, ensure_ascii=False, separators=(',', ':')) + ';'
    open(os.path.join(_idir, _l + '.js'), 'w', encoding='utf-8').write(_js)
    _iv[_l] = hashlib.md5(_js.encode()).hexdigest()[:8] if 'hashlib' in dir() else ''

_g = json.loads(open(os.path.join(root, 'build', 'geo.json'), encoding='utf-8').read()); _g.pop('diorama', None)   # 3D 거리 모형은 더 쓰지 않는다
def _dist_of(p):
    from shapely.geometry import Point as _Pt, Polygon as _P3
    pt = _Pt(p['lng'], p['lat']); best = (0.02, None)   # 구역 밖이면 2km 안에서 가장 가까운 구역, 그보다 멀면 구역 없음
    for d in _g['regions'].get(p['r'], {}).get('districts', []):
        for poly in d.get('g', []):
            dd = _P3(poly[0]).buffer(0).distance(pt)
            if dd < best[0]: best = (dd, d['id'])
    return best[1]
for _p in _SH + [p for p in _EV if p.get('lat')]:
    _z = _dist_of(_p)
    if _z: _g['pd'][_p['id']] = _z
# 2026-12-05 속도 개선 2단계: 지역 경계선(munis·neigh·water·구역 g)은 klink/geo/<지역>.json 으로 나누고, 목록 카드용 작은 윤곽(thumbs)만 미리 만들어 넣는다
import math, hashlib
import re as _re
_regs = {m.group(1): {'lat': float(m.group(2))} for m in _re.finditer(r"^\s*'?([a-z0-9_]+)'?\s*:\s*\{\s*lat:\s*([0-9.]+)", src('core.js'), _re.M)}
_gdir = os.path.join(os.path.dirname(os.path.abspath(out)), 'geo'); os.makedirs(_gdir, exist_ok=True)
for _f in os.listdir(_gdir):
    if _f.endswith('.json'): os.remove(os.path.join(_gdir, _f))
# 2026-12-14 가볍게: 주변 땅(neigh)은 배경일 뿐이라 약 250m 단위로 단순화하고 아주 작은 섬은 뺀다 (섬 지역 파일이 크게 줄어듦)
def _slim_neigh(neigh, tol=0.0025):
    from shapely.geometry import Polygon as _P2
    out = []
    for poly in neigh:
        try:
            g = _P2(poly[0], [h for h in poly[1:] if len(h) > 3]).buffer(0)
        except Exception:
            out.append(poly); continue
        if g.is_empty or g.area < (tol * 2) ** 2: continue
        g = g.simplify(tol, preserve_topology=True)
        for q in getattr(g, 'geoms', [g]):
            if q.is_empty or q.geom_type != 'Polygon' or q.area < (tol * 2) ** 2: continue
            out.append([[[round(x, 3), round(y, 3)] for x, y in r.coords] for r in [q.exterior] + list(q.interiors) if len(r.coords) > 3])
    return out
_thumbs, _gh = {}, hashlib.md5()
for _r, _reg in _g.get('regions', {}).items():
    _part = {'munis': _reg.get('munis', []), 'neigh': _slim_neigh(_reg.get('neigh', [])), 'water': _reg.get('water', []), 'dg': {d['id']: d.get('g', []) for d in _reg.get('districts', [])}}
    _txt = json.dumps(_part, ensure_ascii=False, separators=(',', ':')); _gh.update(_txt.encode())
    open(os.path.join(_gdir, _r + '.json'), 'w', encoding='utf-8').write(_txt)
    _lat = (_regs.get(_r) or {}).get('lat')
    if _lat is not None and _reg.get('munis'):   # map2d.js thumb() 와 같은 계산
        _k = math.cos(_lat * math.pi / 180); _rings = [[(x * _k, -y) for x, y in poly[0]] for m in _reg['munis'] for poly in m['g']]
        _xs = [q[0] for rg in _rings for q in rg]; _ys = [q[1] for rg in _rings for q in rg]
        if _xs:
            _x0, _x1, _y0, _y1 = min(_xs), max(_xs), min(_ys), max(_ys); _sc = 40 / max(_x1 - _x0, _y1 - _y0)
            _ox, _oy = (48 - (_x1 - _x0) * _sc) / 2, (48 - (_y1 - _y0) * _sc) / 2
            # 2026-12-13 가볍게: 읍면 경계를 합쳐 바깥 윤곽만, 44px 그림에 맞게 단순화(정수 좌표)
            from shapely.geometry import Polygon as _Pg
            from shapely.ops import unary_union as _uu
            _sh = _uu([_Pg([((x - _x0) * _sc + _ox, (y - _y0) * _sc + _oy) for x, y in rg]).buffer(0) for rg in _rings if len(rg) > 2]).buffer(0.3).buffer(-0.3).simplify(0.45)
            _parts = [g for g in getattr(_sh, 'geoms', [_sh]) if g.area > 0.8]
            _thumbs[_r] = ''.join('M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in list(g.exterior.coords)[:-1]) + 'Z' for g in _parts)
    _reg['munis'], _reg['neigh'], _reg['water'], _reg['_lazy'] = [], [], [], 1
    for d in _reg.get('districts', []): d.pop('g', None); d.pop('ids', None)   # 2026-12-13: ids 는 pd 로 페이지에서 다시 만든다(가볍게)
_g['thumbs'] = _thumbs
geov = _gh.hexdigest()[:8]
# 2026-12-05 디자인: 명소 사진이 없는 지역의 커버 사진 — scripts/photos.json 에서 지역 이름이 들어간 무료 사진(로컬 파일 있는 것)
_covers = {}
_pj = os.path.join(root, '..', 'photos.json')
if os.path.exists(_pj):
    _ph = json.load(open(_pj, encoding='utf-8'))
    _site = os.path.dirname(os.path.dirname(os.path.abspath(out)))
    for _r in _g.get('regions', {}).keys():
        for _k in sorted(_ph, key=lambda k: (not k.startswith(_r + '-'), not k.startswith('c-' + _r + '-'), k)):
            if not (_k.startswith(_r + '-') or _k.startswith('c-' + _r + '-') or _k.startswith('d-' + _r + '-')): continue
            _f = f'assets/photos/{_k}.jpg'
            if not os.path.exists(os.path.join(_site, _f)) or _k.endswith('airport'): continue
            _v = _ph[_k]
            _covers[_r] = {'src': '/' + _f, 'alt': _v.get('alt') or _v.get('caption') or '', 'by': _v.get('creator') or '', 'lic': ((lambda L: L if L.startswith(('CC', 'PD')) else 'CC ' + L)(str(_v.get('license', '')).upper()) + ' ' + str(_v.get('license_version') or '')).strip(), 'link': _v.get('foreign_landing_url')}
            break
_g['covers'] = _covers
# 2026-12-27 R29 카톡 등 공유 미리보기: 지역마다 이름·사진이 보이는 여는 쪽(klink/s/<지역>.html, 검색 제외). 여행 글에 사진이 있는 지역만
import re as _re, html as _hh
_top = os.path.dirname(os.path.dirname(os.path.abspath(out))); _sd = os.path.join(_top, 'klink', 's'); os.makedirs(_sd, exist_ok=True); _shr = []
for _x in json.load(open(os.path.join(root, 'build', 'regions.json'), encoding='utf-8')):
    _tf = os.path.join(_top, f"travel-{_x['id']}.html")
    if not os.path.exists(_tf): continue
    _m = _re.search(r'property="og:image" content="(https://www\.aroundtool\.com/assets/photos/[^"]+)"', open(_tf, encoding='utf-8').read())
    if not _m: continue
    _shr.append(_x['id']); _nm = _hh.escape(_x['name'])
    open(os.path.join(_sd, _x['id'] + '.html'), 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_nm} 여행 일정 | K링크</title><meta name="robots" content="noindex">
<meta name="description" content="날짜별 장소와 이동 순서를 지도로 열어 보세요.">
<meta property="og:type" content="website"><meta property="og:site_name" content="어라운드툴 K링크"><meta property="og:title" content="{_nm} 여행 일정"><meta property="og:description" content="날짜별 장소와 이동 순서를 지도로 열어 보세요."><meta property="og:image" content="{_m.group(1)}"><meta name="twitter:card" content="summary_large_image">
<script>location.replace('/klink/'+location.search+location.hash)</script></head>
<body style="font-family:sans-serif;padding:24px"><p><a href="/klink/">K링크에서 일정 열기</a></p></body></html>
''')
_g['sh'] = _shr
_bt = json.dumps({k: _g.pop(k) for k in ('korea', 'world') if k in _g}, ensure_ascii=False, separators=(',', ':'))   # 2026-12-28 K80: 나라 윤곽은 그림 지도를 열 때만 받는다
open(os.path.join(os.path.dirname(os.path.abspath(out)), 'geo', '_base.json'), 'w', encoding='utf-8').write(_bt); _g['bv'] = __import__('hashlib').md5(_bt.encode()).hexdigest()[:8]
geo = json.dumps(_g, ensure_ascii=False, separators=(',', ':'))
ovp = os.path.join(root, 'build', 'overseas.json')
ov = _jm.dumps(_jm.load(open(ovp, encoding='utf-8')), ensure_ascii=False, separators=(',', ':')) if os.path.exists(ovp) else 'null'
ap = sys.argv[3] if len(sys.argv) > 3 else ''
around = open(ap, encoding='utf-8').read() if ap and os.path.exists(ap) else 'null'
# 2026-12-05 속도 개선: 명소 안내(spots, 약 1.1MB)는 지역별 파일(klink/spots/<지역>.json)로 나누고, 페이지에는 첫 화면 사진만 남긴다
spotreg, spotv = [], '0'
if around != 'null':
    import hashlib
    _A = json.loads(around); _sp = _A.get('spots') or {}
    # 2026-12-28 꿀팁의 짧은 말(build/tips_short.json, tools/tips_short.py). 원문이 바뀌면 저절로 빠지고 원문이 그대로 나온다
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tips_short as _tsm
    for _id, _m in _tsm.load().items():
        _s = (_sp.get(_id) or {}).get('s') or {}; _k = [_m.get(_tsm.mark(x), '') for x in _s.get('tips') or []]
        if any(_k): _s['k'] = _k
    _reg = {p['id']: p['r'] for p in json.loads(places_all)}
    _by = {}
    for _id, _v in _sp.items(): _by.setdefault(_reg.get(_id, '_etc'), {})[_id] = _v
    _dir = os.path.join(os.path.dirname(os.path.abspath(out)), 'spots'); os.makedirs(_dir, exist_ok=True)
    for _f in os.listdir(_dir):
        if _f.endswith('.json'): os.remove(os.path.join(_dir, _f))
    for _r, _d in _by.items():
        open(os.path.join(_dir, _r + '.json'), 'w', encoding='utf-8').write(json.dumps(_d, ensure_ascii=False, separators=(',', ':')))
    # 2026-12-23 대표 컨펌 K12: 장소 목록의 작은 사진(정사각 156px). 없는 것만 만든다
    try:
        from PIL import Image as _Im, ImageOps as _Io
        _ast = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(out))), 'assets', 'photos'); os.makedirs(os.path.join(_ast, 's'), exist_ok=True)
        for _src in sorted({((_v.get('s') or {}).get('photo') or {}).get('src') or '' for _v in _sp.values()}):
            _n = os.path.basename(_src); _a, _b = os.path.join(_ast, _n), os.path.join(_ast, 's', _n)
            if not _src.startswith('/assets/photos/') or not os.path.exists(_a) or os.path.exists(_b): continue
            with _Im.open(_a) as _i: _Io.fit(_i.convert('RGB'), (156, 156), _Im.LANCZOS, centering=(.5, .45)).save(_b, quality=72, optimize=True)
    except ImportError: pass
    spotreg = sorted(_by)
    spotv = hashlib.md5(json.dumps(_sp, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8]
    _A['spots'] = {_id: {'s': {'photo': _v['s']['photo']}} for _id, _v in _sp.items() if (_v.get('s') or {}).get('photo')}
    around = json.dumps(_A, ensure_ascii=False, separators=(',', ':'))
# 2026-12-27 K72 확인 끝난 코스 — 모든 곳의 시간·요금을 아는 코스만(facts.js factOk 와 같은 기준, 바꿀 때 함께) klink/checked.json 으로
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import checked as _ck
open(os.path.join(os.path.dirname(os.path.abspath(out)), 'checked.json'), 'w', encoding='utf-8').write(json.dumps({'items': _ck.items(os.path.abspath(os.path.join(root, '..', '..')), root)}, ensure_ascii=False, separators=(',', ':')))
# 2026-12-25 K59 지역 추천 특산물 — tools/specialty.py 의 목록을 klink/specialty.json 으로(준비물 화면을 열 때만 받는다)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import specialty as _spcm
_spc = json.dumps(_spcm.parse(os.path.abspath(os.path.join(root, '..', '..')))[0], ensure_ascii=False, separators=(',', ':')); spcv = hashlib.md5(_spc.encode()).hexdigest()[:8]
open(os.path.join(os.path.dirname(os.path.abspath(out)), 'specialty.json'), 'w', encoding='utf-8').write(_spc)
# 2026-12-29 K130 실제 길로 잰 시간(klink/way). tools/ways.py 가 만들어 둔 파일이 있는 지역만 알린다
import hashlib as _hl
_wd = os.path.join(os.path.dirname(os.path.abspath(sys.argv[2])), 'way'); _wf = sorted(f for f in (os.listdir(_wd) if os.path.isdir(_wd) else []) if f.endswith('.json'))
_wayr = [f[:-5] for f in _wf if not f.endswith('-g.json') and f != 'inter.json']; _wayi = 'inter.json' in _wf; _wayv = _hl.md5(b''.join(open(os.path.join(_wd, f), 'rb').read() for f in _wf)).hexdigest()[:8] if _wf else '0'
js = ['watch.js', 'icons.js', 'i18n.js', 'i18n_ov.js', 'core.js', 'planner.js', 'map2d.js', 'mapgl.js', 'geo_lazy.js', 'ui_shell.js', 'facts.js', 'ui_views.js', 'ux.js', 'share.js', 'extras.js', 'prepctx.js', 'mobile.js', 'nav.js', 'v2.js', 'mbti.js', 'v3.js', 'triplog.js', 'co.js', 'events.js', 'check.js', 'trip2.js', 'trip3.js', 'trip4.js', 'ask.js', 'split.js', 'lite.js', 'trip5.js', 'trip6.js', 'trip7.js', 'way.js', 'mapview.js', 'look.js', 'simple.js', 'main.js']   # look.js(일정)·simple.js(나머지 화면, 2026-12-29)는 화면을 마지막으로 다듬으므로 main 바로 앞. 2026-11-12: 3D 거리(three.js) 대신 실제 지도(MapLibre)의 3D 건물
# 2026-12-23: 파일이 달라도 같은 이름을 두 번 만들면 화면이 통째로 안 뜬다 → 그 자리에서 멈춘다
_seen = {}
for _f in js:
    for _k, _ns in _re.findall(r'^(const|let|class|function) (\{?[\w$]+)', src(_f), _re.M):
        if _ns in _seen and not (_k == 'function' and _seen[_ns][0] == 'function'): raise SystemExit(f'같은 이름이 두 번: {_ns} ({_seen[_ns][1]}, {_f})')
        _seen.setdefault(_ns, (_k, _f))
# 2026-12-23 대표 "개편하는 동안 되돌아가지 않게": '나만의 여행'과 '서비스 중·준비 중' 표시(triplog.js·trip.js)가 붙어 있는 자리가 없어지면, 화면에서 조용히 사라지기 전에 여기서 멈춘다. 이름을 바꿨으면 두 파일과 이 목록을 같이 고친다
_HOOK = {'v3.js': ['class="v3-tw', 'class="v3-trip"', 'class="v3-tac"', 'class="v3-row" data-act="v3Open"', '<h2 class="v3-h2">다가오는 여행', '<button type="button" class="v3-cont"', '<div class="v2-reset">', 'S.ui.fixTop', "</h3></div>${cut('.k-stays')}"],
         'extras.js': ["'exp', 'log'"], 'mapgl.js': ['return { STYLE, restyle,'], 'triplog.js': ['tlSvc()', 'tl-soon', "location.hash === '#trip-demo'"]}
_gone = [f'{_f}의 {_t}' for _f, _L in _HOOK.items() for _t in _L if _t not in src(_f)]
if _gone: raise SystemExit("'나만의 여행'이 붙는 자리가 없어졌습니다(scripts/klink/README.md '나만의 여행' 참고): " + ' / '.join(_gone))
import json as _j
_P = _j.loads(places_all); _R = {}
for _p in _P: _R.setdefault(_p['r'], []).append(_p['n']['ko'])
_ov = _j.loads(open(os.path.join(root, 'build', 'regions.json'), encoding='utf-8').read()) if os.path.exists(os.path.join(root, 'build', 'regions.json')) else []
_li = ''.join(f"<li><a href=\"#{r['id']}\">{r['name']}</a> — {' · '.join(_R.get(r['id'], [])[:6])}</li>" for r in _ov)
static = (f'<main id="seo"><h1>K링크 — 여행 일정 플래너</h1><p>지도에서 가고 싶은 관광지·맛집을 저장하면 거리와 운영 시간을 따져 날짜별 동선과 숙소 위치를 추천합니다. '
          f'국내 {sum(1 for r in _ov if not r.get("ov"))}곳과 해외 {sum(1 for r in _ov if r.get("ov"))}개 도시를 실제 지도(OpenStreetMap)에서 고르고, 국내 여행·해외 여행·한국 방문에 맞춰 일정을 짭니다. 정보는 어라운드툴 여행 가이드·맛집 기록·명소 안내에서 옵니다.</p>'
          f'<h2>여행지</h2><ul>{_li}</ul><p><a href="/travel.html">어라운드툴 여행 가이드 전체</a></p></main>')
_ivj = _jm.dumps(_iv)
# 2026-12-23 '나만의 여행' 화면(src/trip.js)은 여행 중·다녀온 회원만 쓰므로 페이지에 싣지 않고 klink/trip.js 로 따로 둔다
_tj = src('trip.js'); open(os.path.join(os.path.dirname(os.path.abspath(out)), 'trip.js'), 'w', encoding='utf-8').write(_tj); tripv = hashlib.md5(_tj.encode()).hexdigest()[:8]
html = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>K링크 — 여행 일정 플래너 (국내·해외 지도로 동선·숙소 추천) | 어라운드툴</title>
<meta name="description" content="K링크 — 국내·해외 지도에서 가고 싶은 곳을 저장하면 날짜별 동선과 숙소 위치를 추천하는 여행 일정 플래너. 어라운드툴의 여행 가이드·맛집 기록·계산기와 연결됩니다.">
<link rel="canonical" href="https://www.aroundtool.com/klink/">
<meta property="og:title" content="K링크 — 여행 일정 플래너 | 어라운드툴">
<meta property="og:description" content="가고 싶은 곳만 저장하면 날짜별 동선과 숙소 위치를 짜 드려요. 국내 {sum(1 for r in _ov if not r.get("ov"))}곳·해외 {sum(1 for r in _ov if r.get("ov"))}개 도시 지도, 일정 링크 공유.">
<meta property="og:url" content="https://www.aroundtool.com/klink/">
<meta property="og:image" content="https://www.aroundtool.com/assets/og/og-klink.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:type" content="website"><meta property="og:site_name" content="어라운드툴"><meta name="twitter:card" content="summary_large_image">
<link rel="manifest" href="/klink/manifest.webmanifest"><meta name="theme-color" content="#2443E8" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#171C27" media="(prefers-color-scheme: dark)"><link rel="apple-touch-icon" href="/klink/icon-192.png"><meta name="apple-mobile-web-app-title" content="K링크"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style>
{src('style.css')}
{src('v2.css')}
</style>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-2LK65NYW74"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-2LK65NYW74');</script><script>(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window,document,"clarity","script","zj3h69kfyh");</script>
<!-- 2026-12-16 대표 지시: 구글 태그 관리자 GTM-P78J66BB -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P78J66BB"></script>
<script>window.dataLayer=window.dataLayer||[];dataLayer.push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});</script>
<!-- 2026-12-23 K5: 지도 도구(d3·maplibre)는 지도가 필요할 때 받는다(src/mapgl.js klLibs). 우리 서버에서 바로 -->
<link rel="preload" href="around-lite.json" as="fetch" crossorigin fetchpriority="low">
<script>document.documentElement.className+=' js'</script><style>.js #seo{{display:none}}#k3boot{{display:none}}.js #k3boot{{position:fixed;inset:0;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#F5F6F1}}#k3boot i{{width:22px;height:22px;border:3px solid #D5DAF3;border-top-color:#2443E8;border-radius:50%;animation:k3b .8s linear infinite}}@keyframes k3b{{to{{transform:rotate(1turn)}}}}</style>
</head>
<body>
<div id="k3boot" aria-hidden="true"><img src="/assets/brand/aroundtool-logo.webp" alt="어라운드툴" width="124" height="39"><i></i></div>
{static}
<script>(function(){{try{{var l=null;try{{l=(JSON.parse(localStorage.getItem('klink-v3')||'{{}}')||{{}}).lang}}catch(e){{}}if(!l&&!/^#course-/.test(location.hash)){{var n=(navigator.language||'en').toLowerCase();l=n.indexOf('zh')==0?'zh':n.indexOf('ja')==0?'ja':n.indexOf('ko')==0?'ko':'en'}}if(l&&l!=='ko'&&{_ivj}[l])document.write('<script src="/klink/i18n/'+l+'.js?v='+{_ivj}[l]+'"><\\/script>')}}catch(e){{}}}})();window.__PL_IV__={_ivj};</script>
<script>window.__PLACES__={places};window.__EVENTS__={events};window.__GEO__={geo};window.__OV__={ov};window.__AROUND__=null;window.__SPOTREG__={json.dumps(spotreg)};window.__WAYR__={json.dumps(_wayr)};window.__WAYV__='{_wayv}';window.__WAYI__={1 if _wayi else 0};window.__SPOTV__='{spotv}';window.__GEOV__='{geov}';window.__PLOV__='{plov}';window.__TRIPV__='{tripv}';window.__SPCV__='{spcv}';</script>
''' + '\n'.join(f'<script>\n{src(f)}\n</script>' for f in js) + '\n</body>\n</html>\n'
# 2026-12-28 대표 컨펌 K80: 한 파일 2MB이던 것을 화면 글(첫 화면·검색에 보이는 부분)과 app/ 파일로 나눈다. 내용·순서는 그대로다.
# 주소 뒤 ?v= 는 내용으로 만든 값이라, 바뀐 파일만 다시 받는다(sw.js).
_ad = os.path.join(os.path.dirname(os.path.abspath(out)), 'app'); os.makedirs(_ad, exist_ok=True); _keep = set()
def _ext(name, txt):
    _keep.add(name); open(os.path.join(_ad, name), 'w', encoding='utf-8').write(txt); return f'/klink/app/{name}?v=' + hashlib.md5(txt.encode()).hexdigest()[:8]
_css = f"\n{src('style.css')}\n{src('v2.css')}\n"; page = html
assert page.count('<style>' + _css + '</style>') == 1
_cu = _ext('app.css', _css); page = page.replace('<style>' + _css + '</style>', f'<link rel="stylesheet" id="kcss" href="{_cu}" media="print">')   # 화면을 그릴 때 ui_shell.js 가 켠다(몸통을 비우면 아래 것이 사라지므로)
_bd = '<i></i></div>\n'; assert page.count('<div id="k3boot"') == 1; _i = page.index(_bd, page.index('<div id="k3boot"')) + len(_bd)
page = page[:_i] + f'<link rel="stylesheet" href="{_cu}">\n' + page[_i:]   # 여는 화면(#k3boot)은 모양 파일을 기다리지 않고 바로 뜬다
_a = page.index('<script>window.__PLACES__='); _b = page.index('</script>', _a)
page = page[:_a] + f'<script src="{_ext("data.js", page[_a + 8:_b])}">' + page[_b:]
for f in js:
    _t = f'<script>\n{src(f)}\n</script>'; assert page.count(_t) == 1, f
    page = page.replace(_t, f'<script src="{_ext(os.path.basename(f), src(f))}"></script>')
for _o in os.listdir(_ad):
    if _o not in _keep: os.remove(os.path.join(_ad, _o))   # 소스에서 이름이 바뀐 옛 묶음
open(out, 'w', encoding='utf-8').write(page)
print('bytes', len(page.encode('utf-8')), 'app', sum(os.path.getsize(os.path.join(_ad, x)) for x in _keep))
# 마이페이지·글쓰기의 장소 이름표도 함께 갱신 (장소를 넣고 build_story.py를 잊어 어제 것이 남던 문제, 2026-12-23)
import re as _re
_sp = os.path.join(os.path.dirname(os.path.abspath(out)), '..', 'story', 'places.json')
_pm = _re.search(r'__PLACES__\s*=\s*(\[.*?\]);\s*(?:window|</script>)', html, _re.S)
if _pm and os.path.exists(_sp):
    open(_sp, 'w', encoding='utf-8').write(json.dumps({p['id']: [p['n'].get('ko') or p['n'].get('en'), p['r']] for p in json.loads(_pm.group(1))}, ensure_ascii=False, separators=(',', ':')))
