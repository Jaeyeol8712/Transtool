# -*- coding: utf-8 -*-
"""2026-12-29 C16·C17·C21: 장소 공식 누리집에서 여는 시간·쉬는 날·요금이 적힌 줄만 찾아 온다. 깃허브 작업에서만 돈다: python3 official.py <몫> <몫 수>
robots.txt 가 막은 쪽은 열지 않는다. 한 누리집을 천천히(1초 간격) 연다. 가져온 줄은 사람이 보고 고친다."""
import html, json, os, re, sys, time, urllib.parse, urllib.request, urllib.robotparser, ssl
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('WORK', '/tmp/w') + '/out'; os.makedirs(OUT, exist_ok=True); K, N = int(sys.argv[1]), int(sys.argv[2])
Q = json.load(open(os.path.join(H, 'official-queue.json'), encoding='utf-8')); hosts = sorted({urllib.parse.urlparse(u).netloc for q in Q for u in q['u']}); MY = set(hosts[K::N]); UA = 'Mozilla/5.0 (compatible; AroundtoolBot/1.0; +https://www.aroundtool.com/)'
KEY = re.compile(r'휴관|휴무|휴원|휴장|쉬는 ?날|연중무휴|관람 ?시간|운영 ?시간|이용 ?시간|개방 ?시간|개장 ?시간|입장 ?마감|매표 ?마감|관람료|입장료|休館|休園|定休|閉館|閉園|開館|開園|営業時間|開門|閉門|最終入|入館料|入園料|拝観|年中無休|無休|休業|休息|闭馆|閉館日|休館日|开放时间|開放時間|参观时间|參觀時間|營業時間|票價|票价|門票|门票|周一|星期一|週一|closed|closing day|opening hours|open daily|open every|last admission|last entry|admission|entrance fee|opening time|giờ mở|đóng cửa|mở cửa|เปิด|ปิด|วันหยุด|jam buka|tutup|waktu operasi|lunes|sarado', re.I)
DIG = re.compile(r'\d|휴|休|閉|闭|closed|daily|월요일|周|星期|週|曜|every', re.I)
LINK = re.compile(r'이용 ?안내|관람 ?안내|이용 ?시간|관람 ?시간|운영 ?시간|이용 ?요금|관람료|입장료|시설 ?안내|利用案内|利用のご案内|ご利用|開館時間|開園時間|営業時間|営業案内|休館|料金|入館|入園|拝観|案内|参観|参拝|開放時間|參觀|参观|票價|票价|門票|门票|营业|hours|opening|visit|admission|ticket|plan your|information|guide|fee|tariff|price', re.I)
RB = {}; CT = ssl.create_default_context()


def ok(u):
    p = urllib.parse.urlparse(u); k = p.scheme + '://' + p.netloc
    if k not in RB:
        r = urllib.robotparser.RobotFileParser()
        try:
            t = urllib.request.urlopen(urllib.request.Request(k + '/robots.txt', headers={'User-Agent': UA}), timeout=12, context=CT).read(200000).decode('utf-8', 'replace'); r.parse(t.splitlines())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): r.disallow_all = True
            else: r.allow_all = True
        except Exception: r.allow_all = True
        RB[k] = r
    return RB[k].can_fetch('AroundtoolBot', u)


def get(u):
    if not ok(u): return None, 'robots'
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA, 'Accept-Language': 'ko,ja;q=0.9,zh;q=0.8,en;q=0.7'}), timeout=25, context=CT) as r:
            if 'html' not in r.headers.get('Content-Type', 'text/html'): return None, r.headers.get('Content-Type')
            b = r.read(2500000); cs = r.headers.get_content_charset() or (re.search(rb'charset=["\']?([\w-]+)', b[:3000]) or [0, b'utf-8'])[1].decode()
            try: return (r.geturl(), b.decode({'euc-kr': 'cp949', 'ks_c_5601-1987': 'cp949', 'shift_jis': 'cp932', 'x-sjis': 'cp932', 'gb2312': 'gb18030'}.get(cs.lower(), cs), 'replace')), ''
            except LookupError: return (r.geturl(), b.decode('utf-8', 'replace')), ''
    except Exception as e: return None, str(getattr(e, 'code', '') or type(e).__name__)


def lines(h):
    h = re.sub(r'(?is)<(script|style|noscript|svg|head)\b.*?</\1>', ' ', h); h = re.sub(r'(?i)</(td|th|dt|span|b|strong)>', ' ', h); h = re.sub(r'(?i)<(br|/p|/li|/tr|/div|/h\d|/dd|/table|/section)[^>]*>', '\n', h)
    L = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip() for x in h.split('\n')]; L = [x for x in L if x]; o = []
    for i, x in enumerate(L):
        if KEY.search(x):
            y = x if DIG.search(x) and len(x) > 9 else ' '.join(L[i:i + 3])
            if DIG.search(y):
                m = KEY.search(y); y = y[max(0, m.start() - 60):m.start() + 170]
                if y not in o and not any(y in z for z in o): o.append(y)
    return o


def one(q):
    r = {'id': q['i'], 'p': []}; left = 1500
    for u in [u for u in q['u'] if urllib.parse.urlparse(u).netloc in MY][:2]:
        g, e = get(u)
        if not g: r['p'].append([u, e]); continue
        base, h = g; S = [(base, lines(h))]; c = {}; tt = re.search(r'(?is)<title[^>]*>(.*?)</title>', h); r['p'].append(['title', html.unescape(re.sub(r'\s+', ' ', tt[1])).strip()[:90] if tt else '', base])
        for m in re.finditer(r'(?is)<a\b[^>]*href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', h):
            t = re.sub(r'<[^>]+>|\s+', ' ', m[2]).strip()[:60]; v = urllib.parse.urljoin(base, html.unescape(m[1]))
            if urllib.parse.urlparse(v).netloc != urllib.parse.urlparse(base).netloc or v == base or re.search(r'\.(pdf|jpg|png|zip|hwp)$', v, re.I): continue
            w = len(LINK.findall(t)) * 2 + (1 if re.search(r'hour|visit|guide|info|price|fee|ticket|access|riyou|annai|time', v, re.I) else 0)
            if w and w > c.get(v, 0): c[v] = w
        if sum(1 for x in S[0][1]) < 4 or q.get('deep'):
            for v in sorted(c, key=lambda x: -c[x])[:3]:
                time.sleep(1); g2, e2 = get(v)
                if g2: S.append((g2[0], lines(g2[1])))
        for v, L in S:
            o = []
            for x in L[:12]:
                if left - len(x) < 0: break
                o.append(x); left -= len(x)
            if o: r['p'].append([v, o])
        if not any(isinstance(x[1], list) for x in r['p']): r['p'].append([base, '줄 없음'])
        time.sleep(1)
    return r


by = {}
for q in Q:
    h = next((urllib.parse.urlparse(u).netloc for u in q['u'] if urllib.parse.urlparse(u).netloc in MY), None)
    if h and urllib.parse.urlparse(q['u'][0]).netloc in MY: by.setdefault(h, []).append(q)
def host(L):
    o = []
    for q in L:
        try: o.append(one(q))
        except Exception as e: o.append({'id': q['i'], 'p': [[q['u'][0], '오류 ' + type(e).__name__]]})
    return o
with ThreadPoolExecutor(24) as ex: R = [x for L in ex.map(host, by.values()) for x in L]
json.dump({x['id']: x['p'] for x in R}, open(f'{OUT}/official-{os.environ.get("TAG", "a")}-{K}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print('장소', len(R), '줄 있음', sum(1 for x in R if any(isinstance(y[1], list) for y in x['p'])))
