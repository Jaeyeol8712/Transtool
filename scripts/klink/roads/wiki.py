# -*- coding: utf-8 -*-
"""2026-12-29 C18·C19·C20·C24: 장소마다 위키백과 소개·위키데이터(공식 누리집·쉬는 날·좌표)·위키미디어 공용 사진 후보를 모은다. 깃허브 작업에서만 돈다: python3 wiki.py <몇 번째> <모두 몇>
소개는 사실만 뽑아 사람이 다시 쓴다(베끼지 않는다). 사진은 상업 이용이 되는 것만 후보로 두고 눈으로 보고 고른다."""
import html, io, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'enrich'))
import fetch as F
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('WORK', '/tmp/w') + '/out'; os.makedirs(OUT, exist_ok=True); K, N = int(sys.argv[1]), int(sys.argv[2])
Q = json.load(open(os.path.join(H, 'wiki-queue.json'), encoding='utf-8'))[K::N]; api, like = F.api, F.like
PROPS = dict(F.PROPS); PROPS['prop'] = 'extracts|pageimages|info|pageprops|coordinates'
OKL = re.compile(r'^(CC0|Public domain|PD|CC BY( |-SA|$)|No restrictions|KOGL Type 1)', re.I)


def wiki(lang, name, la, ln):
    host = lang + '.wikipedia.org'; pg = []; best = None
    for g in ({'generator': 'geosearch', 'ggscoord': f'{la}|{ln}', 'ggsradius': '3000', 'ggslimit': '30'}, {'generator': 'search', 'gsrsearch': name, 'gsrlimit': '4'}):
        try: pg += api(host, action='query', **g, **PROPS).get('query', {}).get('pages', [])
        except Exception: pass
    for p in pg:
        s = like(p.get('title'), name); c = (p.get('coordinates') or [{}])[0]; d = None
        if c.get('lat') is not None:
            d = ((c['lat'] - la) ** 2 + ((c['lon'] - ln) * .8) ** 2) ** .5 * 111
            if d > 15: continue
            s += .12 if d < 1.5 else 0
        elif s < .95: continue
        if s >= .74 and (best is None or s > best[0]): best = (s, p, d, c)
    if not best: return None
    s, p, d, c = best
    return {'t': p['title'], 'u': p.get('fullurl'), 's': round(s, 2), 'x': (p.get('extract') or '')[:1500], 'img': (p.get('original') or {}).get('source'), 'q': (p.get('pageprops') or {}).get('wikibase_item'), 'll': [round(c['lat'], 5), round(c['lon'], 5)] if c.get('lat') is not None else None, 'd': None if d is None else round(d, 2)}


def wd(q):
    if not q: return {}
    c = next(iter(json.loads(F.get(f'https://www.wikidata.org/wiki/Special:EntityData/{q}.json'))['entities'].values()))['claims']; o = {'q': q}
    def vs(p): return [x['mainsnak']['datavalue']['value'] for x in c.get(p, []) if x.get('rank') != 'deprecated' and x.get('mainsnak', {}).get('datavalue')]
    for p, k in (('P856', 'site'), ('P18', 'img'), ('P1329', 'tel'), ('P373', 'cat')):
        v = vs(p)
        if v: o[k] = v[0] if k != 'site' else v[:3]
    v = vs('P625')
    if v: o['ll'] = [round(v[0]['latitude'], 5), round(v[0]['longitude'], 5)]
    v = vs('P3026')
    if v: o['closed'] = [x.get('id') for x in v]
    v = vs('P571')
    if v: o['since'] = v[0]['time'][1:5]
    v = vs('P31')
    if v: o['is'] = [x.get('id') for x in v][:4]
    return o


def info(titles):
    o = {}
    for k in range(0, len(titles), 20):
        try: pg = api('commons.wikimedia.org', action='query', titles='|'.join('File:' + t for t in titles[k:k + 20]), prop='imageinfo', iiprop='url|size|extmetadata|mime', iiurlwidth='360')['query']['pages']
        except Exception: continue
        for p in pg:
            i = (p.get('imageinfo') or [None])[0]
            if not i: continue
            m = {a: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', str(b.get('value', ''))))).strip() for a, b in i.get('extmetadata', {}).items()}
            if not OKL.match(m.get('LicenseShortName', '')) or 'NC' in m.get('LicenseShortName', '') or 'ND' in m.get('LicenseShortName', '') or i['mime'] != 'image/jpeg' or i['width'] < 900 or i['height'] < 560 or i['width'] / i['height'] > 2.6 or i['width'] / i['height'] < .7: continue
            o[p['title'][5:]] = {'f': p['title'][5:], 'url': i['url'], 'page': i['descriptionurl'], 'th': i.get('thumburl'), 'w': i['width'], 'h': i['height'], 'lic': m.get('LicenseShortName'), 'by': m.get('Artist', '')[:120], 'desc': m.get('ImageDescription', '')[:200], 'dt': m.get('DateTimeOriginal', '')[:10]}
    return o


BAD = re.compile(r'map|logo|plan|sign|menu|ticket|plaque|diagram|panorama_of_|flag|coat|station|stn|train|bus_|1[89]\d\d|195\d|196\d|197\d|198\d|지도|안내|간판|地図|路線|駅|車站', re.I)
def cand(p, r):
    L = []
    def add(n, w):
        n = urllib.parse.unquote(n.split('/')[-2] if '/thumb/' in n else n.split('/')[-1]).replace('_', ' ')
        if n not in [x[0] for x in L]: L.append((n, w))
    if r['wd'].get('img'): add(r['wd']['img'], 0)
    for l in ('ko', 'en', 'ja', 'zh'):
        if r.get(l) and r[l].get('img'): add(r[l]['img'], 1)
    try:
        if r['wd'].get('cat'):
            for x in api('commons.wikimedia.org', action='query', list='categorymembers', cmtitle='Category:' + r['wd']['cat'], cmtype='file', cmlimit='40')['query']['categorymembers']:
                if not BAD.search(x['title'][5:]): add(x['title'][5:], 2)
    except Exception: pass
    if len(L) < 8:
        for nm in [p['n'].get('en') if p['cc'] != 'kr' else p['n']['ko'], p['n'].get('ja') if p['cc'] == 'jp' else p['n'].get('zh') if p['cc'] in ('tw', 'cn', 'hk', 'mo') else p['n'].get('en')]:
            if not nm: continue
            try:
                for x in api('commons.wikimedia.org', action='query', list='search', srsearch=nm, srnamespace='6', srlimit='10')['query']['search']:
                    if not BAD.search(x['title'][5:]): add(x['title'][5:], 3)
            except Exception: pass
    if len(L) < 8:
        try:
            for x in api('commons.wikimedia.org', action='query', list='geosearch', gscoord=f"{p['la']}|{p['ln']}", gsradius='250', gsnamespace='6', gslimit='25')['query']['geosearch']:
                if not BAD.search(x['title'][5:]): add(x['title'][5:], 4)
        except Exception: pass
    I = info([x[0] for x in L[:40]]); o = []
    for n, w in L:
        if n in I: o.append({**I[n], 'k': w})
    o.sort(key=lambda x: (x['k'] > 1, x['k'], -(x['w'] > x['h']), x['dt'] < '2008')); return o[:5]


def one(p):
    r = {'id': p['id']}
    for l in ['ko'] + (['ja'] if p['cc'] == 'jp' else ['zh'] if p['cc'] in ('cn', 'tw', 'hk', 'mo') else []) + ['en']:
        if not p['n'].get(l): continue
        try:
            w = wiki(l, p['n'][l], p['la'], p['ln'])
            if w: r[l] = w
        except Exception as e: r['e'] = str(e)[:60]
    try: r['wd'] = wd(next((r[l]['q'] for l in ('ko', 'ja', 'zh', 'en') if r.get(l) and r[l].get('q')), None))
    except Exception: r['wd'] = {}
    if p.get('ph'):
        try: r['ph'] = cand(p, r)
        except Exception as e: r['e2'] = str(e)[:60]
    return r


def sheets(R):
    from PIL import Image, ImageDraw, ImageFont
    ft = next((ImageFont.truetype(f, 15) for f in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc') if os.path.exists(f)), None); nm = {p['id']: p for p in Q}; L = [r for r in R if r.get('ph')]
    def cell(r):
        o = []
        for x in r['ph'][:4]:
            try: im = Image.open(io.BytesIO(F.get(x['th']))).convert('RGB'); im.thumbnail((236, 170)); o.append(im)
            except Exception: o.append(None)
        return o
    with ThreadPoolExecutor(3) as ex: C = list(ex.map(cell, L))
    for n in range(0, len(L), 14):
        s = Image.new('RGB', (2 * 966, 7 * 196), 'white'); d = ImageDraw.Draw(s)
        for k, (r, c) in enumerate(zip(L[n:n + 14], C[n:n + 14])):
            x, y = (k % 2) * 966, (k // 2) * 196; p = nm[r['id']]; d.text((x + 4, y + 2), f"{r['id']}  {p['n']['ko']}  ({p['rg']})", fill='black', font=ft)
            for j, im in enumerate(c):
                if im: s.paste(im, (x + 4 + j * 240, y + 22)); d.text((x + 8 + j * 240, y + 24), str(j + 1), fill='red', font=ft, stroke_width=3, stroke_fill='white')
        s.save(f'{OUT}/sheet-{K}-{n // 14 + 1:02d}.jpg', quality=74)
    print('사진 후보', len(L))


t = time.time()
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, Q))
print(K, len(R), '위키', sum(1 for r in R if any(r.get(l) for l in ('ko', 'en', 'ja', 'zh'))), '누리집', sum(1 for r in R if r['wd'].get('site')), '초', round(time.time() - t), flush=True)
json.dump(R, open(f'{OUT}/wiki-{K}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); sheets(R)
