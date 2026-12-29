# -*- coding: utf-8 -*-
"""2026-12-29 대표 컨펌 K130~K133: 깃허브 작업(klink-roads)이 klink-data 가지에 만든 길 자료를 K링크가 읽는 작은 파일로 바꾼다.
쓰는 법: python3 scripts/klink/tools/ways.py <klink-data 를 푼 폴더>
  klink/way/<지역>.json   i 이름표 · f 걷는 거리(10m) · c 자동차 시간(초) · d 찻길 거리(10m) · u 오르내림(m, 걷는 길) · n 가까운 역·화장실·주차장 · w 공식 누리집 · a 한 줄 소개
  klink/way/<지역>-g.json 길 모양(누를 때만 받는다)
  klink/way/inter.json    국내 출발 도시 28곳과 지역 113곳 사이 자동차 시간(분)
값은 앞 번호 < 뒤 번호인 짝만 한 줄로 늘어놓는다. 0 은 모름. 자료: © OpenStreetMap 기여자(ODbL), 높이 SRTM"""
import glob, json, os, re, sys
R = sys.argv[1]; T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); O = os.path.join(T, 'klink', 'way'); os.makedirs(O, exist_ok=True)
W = lambda p, x: open(p, 'w', encoding='utf-8').write(json.dumps(x, ensure_ascii=False, separators=(',', ':')))
B = os.path.join(T, 'scripts', 'klink', 'build'); KNOW = {p['id'] for f in ('places.json', 'shops.json') for p in json.load(open(os.path.join(B, f), encoding='utf-8'))}
ST = json.load(open(os.path.join(B, 'station_ko.json'), encoding='utf-8')) if os.path.exists(os.path.join(B, 'station_ko.json')) else {}
OW = json.load(open(os.path.join(B, 'official.json'), encoding='utf-8')) if os.path.exists(os.path.join(B, 'official.json')) else {}
AB = json.load(open(os.path.join(B, 'about.json'), encoding='utf-8')) if os.path.exists(os.path.join(B, 'about.json')) else {}
POI = {}
for f in sorted(glob.glob(R + '/roads/poi-*.json')): POI.update(json.load(open(f, encoding='utf-8')))
SKIP_ST = {}


def near(i, rg, la):
    """[역 [이름 ko,en,zh,ja, 종류, 미터], 화장실 미터, 주차 [미터, 유료 1·무료 0·모름 -1]]"""
    x = POI.get(i) or {}; o = [0, 0, 0]; s = (x.get('st') or [None])[0]
    if s and s[0] <= 1500:
        t = s[1]; n = t.get('name', ''); en = t.get('name:en', ''); ko = t.get('name:ko') or ST.get(n) or (n if re.search('[가-힣]', n) else '')
        en = re.sub(r'^(?:[A-Z]{2}\d+[A-Z]? )+|\s*(?:Railway |MRT |BTS )?(?:Station|Stn)$', '', en); n = re.sub(r'^(?:[A-Z]{2}\d+[A-Z]? )+', '', n)
        if len(n) > 1 and not re.fullmatch(r'[A-Z]{1,3}\d*', n): o[0] = [ko, en, t.get('name:zh') or t.get('name:zh-Hans') or '', t.get('name:ja') or '', n, t['t'], s[0]]
    w = (x.get('wc') or [None])[0]
    if w and w[0] <= 400: o[1] = max(10, w[0])
    P = [p for p in x.get('pk') or [] if p[0] <= 500]
    if P: p = next((p for p in P if p[1].get('fee')), P[0]); o[2] = [max(10, p[0]), {'yes': 1, 'no': 0}.get(p[1].get('fee'), -1)]
    return o if any(o) else 0


def main():
    regs = []; tot = [0, 0, 0]
    for f in sorted(glob.glob(R + '/roads/way-*.json')):
        d = json.load(open(f, encoding='utf-8')); r = d['r']; I = d['id']; n = len(I); F = []; C = []; D = []; U = []; keep = [k for k, x in enumerate(I) if x[0] == '@' or x in KNOW or True]
        ok = lambda k, m: d['snap'][k][m] is not None and d['snap'][k][m] <= (700 if m == 0 else 450)
        # 차가 바로 앞까지 못 가도(700m~2.5km) 걸어서 이어진 곳이면 차 시간에 걷는 시간을 더한다(오동도·봉정사·성산일출봉). 배를 타야 하는 섬은 걷는 길이 끊겨 있어 빠진다
        far = lambda k: 700 < (d['snap'][k][0] or 0) <= 2500 and ok(k, 1) and I[k][0] != '@' and any(d['foot'][k][z] for z in range(n) if z != k and I[z][0] != '@' and (d['snap'][z][0] or 9e9) <= 400)
        FW = {k: d['snap'][k][0] * 1.3 / 1.17 / 1.35 for k in range(n) if far(k)}; okc = lambda k: ok(k, 0) or k in FW
        up = {}
        for k, v in d['geo'].items():
            if 'f' in v and len(v['f']) > 1 and v['f'][1]: up[k] = v['f'][1]
        for a in range(n):
            for b in range(a + 1, n):
                x = d['foot'][a][b]; y = d['foot'][b][a]; ft = min(z for z in (x, y) if z is not None) if (x is not None or y is not None) and ok(a, 1) and ok(b, 1) else 0
                if ft: ft += d['snap'][a][1] + d['snap'][b][1]
                p, q = d['car'][a][b], d['car'][b][a]; L = [z for z in (p, q) if z]
                c = sum(z[0] for z in L) / len(L) + FW.get(a, 0) + FW.get(b, 0) if L and okc(a) and okc(b) else 0; m = sum(z[1] for z in L) / len(L) if c else 0
                F.append(round(ft / 10)); C.append(round(c)); D.append(round(m / 10)); g = up.get(I[a] + '~' + I[b]); net = g[0] - g[1] if g else 0; U.append(net if g and abs(net) >= 25 and g[2] >= 7 else 0)
        o = {'i': I, 'f': F, 'c': C, 'd': D}
        if any(U): o['u'] = {k: v for k, v in enumerate(U) if v}
        N = {x: near(x, r, 0) for x in I if x[0] != '@' and x in KNOW}; N = {k: v for k, v in N.items() if v}
        if N: o['n'] = N
        w = {x: OW[x] for x in I if x in OW}
        if w: o['w'] = w                      # C20 공식 누리집(열리는 것을 확인한 주소만). 고칠 때는 build/official.json
        a = {x: AB[x] for x in I if x in AB}
        if a: o['a'] = a                      # C19 한 줄 소개 [한국어, 영어, 중국어, 일본어]. 고칠 때는 tools/about_add.py
        W(f'{O}/{r}.json', o); G = {k: [v.get('f', [0])[0], v.get('c', [0])[0]] for k, v in d['geo'].items()}; W(f'{O}/{r}-g.json', G); regs.append(r); tot[0] += n * (n - 1) // 2; tot[1] += len(G); tot[2] += len(N)
    p = R + '/roads/inter-kr.json'
    if os.path.exists(p):
        d = json.load(open(p)); I = d['ids']; H = [k for k, x in enumerate(I) if x[0] != '@']; G = [k for k, x in enumerate(I) if x[0] == '@']; M = lambda a, b: round(d['dur'][a][b] / 60) if d['dur'] and d['dur'][a][b] else 0
        W(O + '/inter.json', {'h': [I[k] for k in H], 'r': [I[k][1:] for k in G], 'm': [[M(a, b) for b in G] for a in H], 'q': [[M(a, b) if b > a else 0 for b in G] for a in G]})
    print('지역', len(regs), '짝', tot[0], '길 모양', tot[1], '둘레', tot[2])


main()
