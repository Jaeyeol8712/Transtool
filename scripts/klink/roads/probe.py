# 한국관광공사 K-TRIP TIPS 에 이름으로 찾는 길이 있는지 살핀다(데이터 작업용)
import json, os, urllib.request, urllib.parse, re
O = os.environ['WORK'] + '/out'; os.makedirs(O, exist_ok=True); r = {}
def g(u, n=6000):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; AroundtoolBot/1.0; +https://www.aroundtool.com/)', 'Accept-Language': 'ko'}), timeout=30) as f: b = f.read().decode('utf-8', 'replace'); return [f.geturl(), len(b), b[:n]]
    except Exception as e: return ['오류', str(e)]
B = 'https://www.ktriptips.com'
for u in ['/robots.txt', '/sitemap.xml', '/kor', '/kor/search?keyword=' + urllib.parse.quote('마곡사'), '/kor/search?q=' + urllib.parse.quote('마곡사'), '/kor/tourspot', '/kor/tourspot?keyword=' + urllib.parse.quote('마곡사')]: r[u] = g(B + u)
json.dump(r, open(O + '/probe.json', 'w'), ensure_ascii=False, indent=1)
