# 2026-12-23 K14: 요금을 모르는 국내 장소 560곳을 한국관광공사 자료(K-TRIP TIPS)에서 찾는다. 이름이 맞고 우리 좌표와 12km 안인 것만.
import urllib.request,urllib.parse,re,os,json,html,time,math
from concurrent.futures import ThreadPoolExecutor
os.makedirs('out',exist_ok=True)
UA={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)'};B='https://www.ktriptips.com'
def g(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','replace')
        except Exception: time.sleep(3*(k+1))
    return ''
N=lambda s:re.sub(r'[^0-9A-Za-z가-힣]','',s)
def txt(s):
    s=re.sub(r'<(script|style).*?</\1>','',s,flags=re.S);s=html.unescape(re.sub(r'<[^>]+>','|',s));return re.sub(r'\s*\|[|\s]*','|',s)
def km(a,b,c,d): return math.hypot((a-c)*111,(b-d)*111*math.cos(math.radians(a)))
def one(q):
    i,r,city,n,al,la,ln=q;rec={'id':i,'r':r,'n':n};cand=[]
    for key in al:
        s=g(B+'/kor/search?s_ci=I&s_K='+urllib.parse.quote(key));time.sleep(.6)
        for m in re.finditer(r'<a class="content_box" href="(/kor/(\w+)/(\d+))" title="([^"]*)">(.*?)</a>',s,re.S):
            t=html.unescape(m[4]);ar=re.sub(r'\s+',' ',txt(m[5]))
            if m[2] in('course','food','stay','festival','shopping'): continue
            a,b=N(re.sub(r'\(.*?\)','',t)),N(key);sc=4 if a==b or a==N(n) else 3 if a.startswith(b) or a.endswith(b) else 2 if b in a else 1 if a in b and len(a)>2 else 0
            if sc: cand.append((sc+(1 if '#'+city in ar else 0),-len(a),m[1],t))
        if any(c[0]>=4 for c in cand): break
    cand=sorted(set(cand),reverse=True);rec['alt']=[c[3] for c in cand[:6]]
    for c in cand[:3]:
        s=g(B+c[2]);time.sleep(.6);t=txt(s)
        co=re.search(r'(3[3-8]\.\d{4,})\D{1,60}(12[4-9]\.\d{4,}|13[01]\.\d{4,})',s);co2=re.search(r'(12[4-9]\.\d{4,}|13[01]\.\d{4,})\D{1,60}(3[3-8]\.\d{4,})',s)
        ll=(float(co[1]),float(co[2])) if co else (float(co2[2]),float(co2[1])) if co2 else None
        d=km(la,ln,*ll) if ll else None
        if d is None or d>12: continue
        ad=re.search(r'\|주소\|([^|]+)',t);a=t.find('|소개정보|');j=t.find('|공통정보|')
        rec.update(t=c[3],sc=c[0],u=B+c[2],km=round(d,1),ad=ad and ad[1],info=t[a+6:j][:1300] if a>=0 else '',mod=(re.search(r'최종수정일\|([\d-]+)',t) or [0,0])[1]);break
    return rec
Q=json.load(open('queue3.json'));out=[]
with ThreadPoolExecutor(3) as ex:
    for k,x in enumerate(ex.map(one,Q)):
        out.append(x)
        if k%20==0: json.dump(out,open('out/r3.json','w'),ensure_ascii=False)
json.dump(out,open('out/r3.json','w'),ensure_ascii=False);print(len(out),sum('u' in x for x in out))
