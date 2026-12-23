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
def LL(s):
    co=re.search(r'(3[3-8]\.\d{4,})\D{1,60}(12[4-9]\.\d{4,}|13[01]\.\d{4,})',s);co2=re.search(r'(12[4-9]\.\d{4,}|13[01]\.\d{4,})\D{1,60}(3[3-8]\.\d{4,})',s)
    return (float(co[1]),float(co[2])) if co else (float(co2[2]),float(co2[1])) if co2 else None
def det(u,la,ln):
    s=g(u);time.sleep(.6);t=txt(s);ll=LL(s);ad=re.search(r'\|주소\|([^|]+)',t);a=t.find('|소개정보|');j=t.find('|공통정보|')
    return dict(u=u,ll=ll,km=round(km(la,ln,*ll),1) if ll else None,ad=ad and ad[1],info=t[a+6:j][:1300] if a>=0 else '',mod=(re.search(r'최종수정일\|([\d-]+)',t) or [0,0])[1])
def one(q):
    i,n,al,la,ln=q;cand={}
    for key in al:
        s=g(B+'/kor/search?s_ci=I&s_K='+urllib.parse.quote(key));time.sleep(.6)
        for m in re.finditer(r'<a class="content_box" href="(/kor/(\w+)/(\d+))" title="([^"]*)">(.*?)</a>',s,re.S):
            if m[2] in('course','food','stay','festival','shopping'): continue
            t=html.unescape(m[4]);a,b=N(re.sub(r'\(.*?\)','',t)),N(re.sub(r'\(.*?\)','',key))
            sc=3 if a==b else 2 if b in a else 1 if a in b and len(a)>1 else 0
            if sc: cand[m[1]]=max(cand.get(m[1],(0,0,'')),(sc,-len(a),t))
    top=sorted(cand.items(),key=lambda c:c[1],reverse=True)[:7]
    return {'id':i,'n':n,'c':sorted([dict(t=v[2],sc=v[0],**det(B+k,la,ln)) for k,v in top],key=lambda d:d['km'] if d['km'] is not None else 999)[:3]}
J=json.load(open('queue4.json'))
with ThreadPoolExecutor(3) as ex:
    a=list(ex.map(lambda q:dict(id=q[0],**det(q[1],q[2],q[3])),J['a']))
    json.dump({'a':a,'b':[]},open('out/r4.json','w'),ensure_ascii=False)
    b=list(ex.map(one,J['b']))
json.dump({'a':a,'b':b},open('out/r4.json','w'),ensure_ascii=False);print(len(a),len(b))
