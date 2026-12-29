# 한국관광공사 K-TRIP TIPS 에 이름으로 찾는 길이 있는지 살핀다(데이터 작업용)
import json, os, urllib.request, urllib.parse, re
O = os.environ['WORK'] + '/out'; os.makedirs(O, exist_ok=True); r = {}
def g(u, n=6000):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; AroundtoolBot/1.0; +https://www.aroundtool.com/)', 'Accept-Language': 'ko'}), timeout=30) as f: b = f.read().decode('utf-8', 'replace'); return [f.geturl(), len(b), b[:n]]
    except Exception as e: return ['오류', str(e)]
B = 'https://www.ktriptips.com'
h = g(B + '/kor/search?keyword=x', 200000)[2]
r['form'] = re.findall(r'(?is)<form.*?</form>', h)[:6]; r['js'] = [x[:400] for x in re.findall(r'(?i).{0,160}(?:search|keyword|검색).{0,240}', h) if 'function' in x or 'ajax' in x or 'location' in x or 'name=' in x][:30]
P = g(B + '/kor/culture/130536', 200000)[2]; t = re.sub(r'(?is)<(script|style).*?</\1>', ' ', P); r['page'] = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '|', t))[:5000]
json.dump(r, open(O + '/probe2.json', 'w'), ensure_ascii=False, indent=1)
