# -*- coding: utf-8 -*-
"""2026-12-29 대표 컨펌 R33 장소 사이 이동 시간표 · R34 요일별 쉬는 곳 · R35 맛집에서 걸어서 갈 볼거리.
값은 K링크와 같은 자료(klink/way/<지역>.json, 오픈스트리트맵 길)와 같은 셈법이다. 네이버에서 들어오는 글 20쪽씩 먼저 넣고 2주 뒤 결과를 보고 넓힌다.
제목·주소·h1·있던 소제목은 건드리지 않는다. 글을 더하려면 TRAVEL·FOOD 만 고친다. 자료가 없는 지역은 저절로 빠진다."""
import html as H, json, os, re

TRAVEL = 'okinawa yeosu nhatrang singapore tokyo asan chiangmai danang gyeongju bangkok cebu hongkong muju fukuoka taebaek gangneung sapporo tongyeong pyeongchang hanoi'.split()
FOOD = ('yeonsu-sul-anju yeonsu-bapjip yongsan-sul-anju jeju-seogwipo-galchi gangnam-gogi haeundae-michelin daejeon-yuseong-bongmyeong gwangju-gwangsan-songjeong mapo yeongdeungpo-michelin '
        'gangnam-nopo jeju-seogwipo-bapjip seocho gangnam-sul-anju haeundae-gukmul-myeon jeju-jejusi-hyangto jeonnam-jungbu-namdo yeonsu-cafe yongsan-bapjip yongsan-iguk yongsan-usadan yeonsu-gogi jeju-seogwipo').split()
BLK = re.compile(r'<!-- at:way -->.*?<!-- /at:way -->\n?', re.S); WLK = re.compile(r'<!-- at:walk -->.*?<!-- /at:walk -->', re.S)
WD = ['일', '월', '화', '수', '목', '금', '토']; ORD = [1, 2, 3, 4, 5, 6, 0]
e = lambda s: H.escape(str(s), True)


def big_cities(root):
    """대중교통이 촘촘한 큰 도시(신호가 많아 1.8배). K링크 core.js 와 overseas.json 의 sub 와 같다"""
    s = open(os.path.join(root, 'scripts/klink/src/core.js'), encoding='utf-8').read(); B = set(re.findall(r"\b([a-z]+): *\{[^{}]*(?:\{[^{}]*\}[^{}]*)*?sub: *(?:1|true)", s))
    try:
        o = json.load(open(os.path.join(root, 'scripts/klink/build/overseas.json'), encoding='utf-8')); L = o.get('regions') if isinstance(o, dict) else o
        for x in (L.values() if isinstance(L, dict) else L or []):
            if isinstance(x, dict) and x.get('sub') and x.get('id'): B.add(x['id'])
        if isinstance(L, dict): B |= {k for k, v in L.items() if isinstance(v, dict) and v.get('sub')}
    except FileNotFoundError: pass
    return B


class Way:
    def __init__(s, root, r, big):
        s.j = json.load(open(os.path.join(root, f'klink/way/{r}.json'), encoding='utf-8')); s.k = {x: i for i, x in enumerate(s.j['i'])}; s.big = big
    def of(s, a, b):
        x, y = s.k.get(a), s.k.get(b)
        if x is None or y is None or x == y: return None
        n = len(s.j['i']); p, q = min(x, y), max(x, y); k = p * (2 * n - p - 1) // 2 + (q - p - 1); u = s.j['u'].get(str(k), 0) if isinstance(s.j.get('u'), dict) else 0
        return s.j['f'][k] * 10, s.j['c'][k], s.j['d'][k] * 10, (u if x < y else -u)
    def cell(s, a, b):
        """('w', 분) 걷기 · ('c', 분) 차 · None 모름"""
        w = s.of(a, b)
        if not w: return None
        f, c, d, u = w
        if f and f <= 1250: return 'w', max(2, round(f / 70 + max(0, u) / 10))
        if not c: return None
        k = 1.8 if s.big else 1.35; v = d / max(1, c) * 3.6; z = k - min(1, max(0, (v - 45) / 35)) * (k - 1.15); return 'c', max(3, round(c * z / 60 + 3))


def hm(m): return f'{m}분' if m < 60 else f'{m // 60}시간' + (f' {m % 60}분' if m % 60 else '')


def hb(m): return f'<b>{m}분</b>' if m < 60 else f'<b>{m // 60}시간</b>' + (f'<b>{m % 60}분</b>' if m % 60 else '')


def short(n): return re.sub(r'\s*[·(].*$', '', n)


def run(root, write):
    rd = lambda p: open(os.path.join(root, p), encoding='utf-8').read()
    A = json.loads(rd('klink/around.json')); SP = A.get('spots', {}); NM = {r['id']: r['name'] for r in json.loads(rd('scripts/klink/build/regions.json'))}
    P = {p['id']: p for f in ('places.json', 'shops.json') for p in json.loads(rd('scripts/klink/build/' + f))}; big = big_cities(root); W = {}
    def way(r):
        if r not in W: W[r] = Way(root, r, r in big) if os.path.exists(os.path.join(root, f'klink/way/{r}.json')) else None
        return W[r]
    n = m = w = 0
    for r in TRAVEL:
        f = f'travel-{r}.html'
        if not os.path.exists(os.path.join(root, f)): continue
        s = rd(f); t = BLK.sub('', s); g = way(r); ids = []
        for c in ((A['regions'].get(r) or {}).get('courses') or []):
            for d in c['days']:
                for x in d['ids']:
                    if x in P and x not in ids and g and x in g.k and P[x]['r'] == r: ids.append(x)
        ids = sorted(ids[:9], key=lambda x: (P[x]['c'] in ('food', 'cafe', 'shop'), ids.index(x)))[:6] if g else []
        for x in sorted((x for x in SP if P.get(x, {}).get('r') == r and P[x]['c'] not in ('food', 'cafe', 'shop') and SP[x].get('s')), key=lambda x: -len(((SP[x].get('s') or {}).get('tips')) or [])):
            if g and len(ids) < 5 and x not in ids and x in g.k: ids.append(x)
        while len(ids) > 3 and any(sum(1 for y in ids if y != x and not g.cell(x, y)) > 1 for x in ids): ids.remove(max(ids, key=lambda x: sum(1 for y in ids if y != x and not g.cell(x, y))))
        b = ''
        if len(ids) >= 4:
            hd = ''.join(f'<th scope="col"><span class="wt-n">{i + 1}</span><span class="wt-hide">{e(P[x]["n"]["ko"])}</span></th>' for i, x in enumerate(ids[:-1])); rows = ''
            for i, x in enumerate(ids):
                c = ''
                for j, y in enumerate(ids[:-1]):
                    v = g.cell(x, y) if j < i else None
                    c += '<td class="wt-0"></td>' if j >= i else '<td class="wt-q">확인 필요</td>' if not v else f'<td class="wt-{v[0]}">{("걷기" if v[0] == "w" else "")}{hb(v[1])}</td>'
                rows += f'<tr><th scope="row"><span class="wt-r"><span class="wt-n">{i + 1}</span><span>{e(short(P[x]["n"]["ko"]).replace(NM[r] + " ", ""))}</span></span></th>{c}</tr>'
            b += f'<table class="wt-m"><caption>세로와 가로가 만나는 칸이 두 곳 사이 시간이에요</caption><thead><tr><td></td>{hd}</tr></thead><tbody>{rows}</tbody></table><p class="wt-k"><span class="wt-w">걷기</span><span class="wt-c">차</span><small>지도의 길로 계산한 예상값이라 막히면 더 걸려요 · 길 자료 <a href="https://www.openstreetmap.org/copyright" rel="nofollow noopener" target="_blank">© OpenStreetMap</a></small></p>'
        C = [(x, p['closed']) for x, p in P.items() if p['r'] == r and p['closed'] and len(p['closed']) < 5 and p['c'] not in ('food', 'cafe') and not x.startswith('eat_') and x in SP]
        T = b and f'{NM[r]} 장소 사이 이동 시간'
        if len(C) >= 2:
            T = f'{NM[r]} 이동 시간·쉬는 요일' if b else f'{NM[r]} 요일별 쉬는 곳'
            C.sort(key=lambda x: (ORD.index(x[1][0]), P[x[0]]['n']['ko']))
            b += '<table class="wt-d"><caption>요일별 쉬는 곳</caption><thead><tr><td></td>' + ''.join(f'<th scope="col">{WD[d]}</th>' for d in ORD) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{e(short(P[x]["n"]["ko"]))}</th>' + ''.join('<td class="wt-x">쉼</td>' if d in L else '<td></td>' for d in ORD) + '</tr>' for x, L in C[:8]) + '</tbody></table><p class="wt-k"><small>공휴일과 겹치면 바뀔 수 있어요. 가기 전에 공식 안내를 확인하세요</small></p>'
        if b:
            sec = f'<!-- at:way --><section class="b-card wt" id="wt"><h2 class="sec"><span class="b-ht">{e(T)}</span></h2>{b}</section><!-- /at:way -->\n'
            k = t.find('<!-- /at:kprev -->'); k = k + len('<!-- /at:kprev -->') if k > 0 else t.find('<!-- at:spots -->')
            if 'b-card lk-co kx' in t:      # 2026-12-29 새 모양 글: 코스 → 먼저 알아둘 것 → 이동 시간표
                q = t.find('<section', t.find('b-sum', k)); k = q if q > 0 else k
            if k < 0: k = max(0, t.find('<section class="b-card')) or -1
            if k > 0:
                t = t[:k] + sec + t[k:]; n += 1; q = t.find('class="b-chips"')
                t = re.sub(r'<a href="#wt">[^<]*</a>', '', t)
                if q > 0: z = t.find('<a href="#', t.find('class="b-chips"')); z2 = t.find('</a>', z) + 4; t = t[:z2] + f'<a href="#wt">{e(T)}</a>' + t[z2:]
            else: print('  자리 없음', f)
        if t != s: write(f, t)
    for slug in FOOD:
        f = slug + '.html'
        if not os.path.exists(os.path.join(root, f)): continue
        s = rd(f); t = WLK.sub('', s); hit = 0
        def add(mm):
            nonlocal hit
            x = mm.group(1); p = P.get(x)
            if not p: return mm.group(0)
            g = way(p['r']); L = []
            if g and x in g.k:
                for y in g.k:
                    q = P.get(y)
                    if not q or y == x or q['c'] in ('food', 'cafe') or y.startswith('eat_') or not (SP.get(y) or {}).get('s'): continue
                    v = g.of(x, y)
                    if v and 0 < v[0] <= 1400: L.append((max(2, round(v[0] / 70 + max(0, v[3]) / 10)), y))
            L.sort()
            if not L: return mm.group(0)
            hit += 1; return mm.group(0) + '<!-- at:walk --><p class="wt-l"><b>걸어서 갈 볼거리</b>' + ''.join(f'<a href="/klink/#{y}" data-klink-from="{slug}" data-klink-kind="walk">{e(short(P[y]["n"]["ko"]))} <i>{a}분</i></a>' for a, y in L[:3]) + '</p><!-- /at:walk -->'
        t = re.sub(r'<p class="at-acts">(?:(?!</p>).)*?href="/klink/#([a-z0-9_]+)"(?:(?!</p>).)*?</p>', add, t, flags=re.S)
        if hit: m += 1; w += hit
        if t != s: write(f, t)
    return n, m, w
