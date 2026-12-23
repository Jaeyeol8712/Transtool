# 2026-12-24 맛집 글의 가게를 K링크에 넣기: 좌표·영업시간을 공식 페이지(미쉐린·한국관광공사)와 OSM 에서 찾는다. 막힌 페이지는 우회하지 않는다.
import urllib.request,urllib.parse,re,os,json,html,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('out',exist_ok=True)
UA={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)','Accept-Language':'ko,en'};B='https://www.ktriptips.com'
def g(u,tries=3):
    e=''
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','replace')
        except Exception as x:
            e=str(getattr(x,'code',x))[:60]
            if getattr(x,'code',0) in (401,403,404,410): break
            time.sleep(3*(k+1))
    return 'ERR '+e
N=lambda s:re.sub(r'[^0-9a-z가-힣]','',(s or '').lower())
def txt(s):
    s=re.sub(r'<(script|style).*?</\1>','',s,flags=re.S);s=html.unescape(re.sub(r'<[^>]+>','|',s));return re.sub(r'\s*\|[|\s]*','|',s)
def LL(s):
    co=re.search(r'(3[3-8]\.\d{4,})\D{1,60}(12[4-9]\.\d{4,}|13[01]\.\d{4,})',s);co2=re.search(r'(12[4-9]\.\d{4,}|13[01]\.\d{4,})\D{1,60}(3[3-8]\.\d{4,})',s)
    return (float(co[1]),float(co[2])) if co else (float(co2[2]),float(co2[1])) if co2 else None
def mich(q):
    if not q['mich']: return None
    s=g(q['mich'],1);time.sleep(1.5)
    if s.startswith('ERR'): return {'err':s}
    r={}
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',s,re.S):
        try: j=json.loads(m)
        except Exception: continue
        if isinstance(j,dict) and j.get('@type')=='Restaurant': r={k:j.get(k) for k in('name','address','latitude','longitude','geo','telephone','priceRange','servesCuisine','openingHours','openingHoursSpecification')}
    return r or {'err':'no ld '+str(len(s)),'ll':LL(s)}
def names(q):
    n=re.sub(r'\s*(본점|[가-힣]+점)$','',re.sub(r'[A-Za-z& ]+$','',q['n']).strip()).strip() or q['n']
    return list(dict.fromkeys([q['n'],n]))
def kto(q):
    cand={}
    for key in names(q):
        s=g(B+'/kor/search?s_ci=I&s_K='+urllib.parse.quote(key));time.sleep(.6)
        for m in re.finditer(r'<a class="content_box" href="(/kor/(\w+)/(\d+))" title="([^"]*)">(.*?)</a>',s,re.S):
            if m[2] in('course','stay','festival'): continue
            t=html.unescape(m[4]);a,b=N(re.sub(r'\(.*?\)','',t)),N(key);sc=3 if a==b else 2 if b in a else 1 if a in b and len(a)>2 else 0
            if sc: cand[m[1]]=max(cand.get(m[1],(0,0,'')),(sc,-len(a),t))
    out=[];city=q['gu'].split()[-1]
    for u,v in sorted(cand.items(),key=lambda c:c[1],reverse=True)[:8]:
        s=g(B+u);time.sleep(.6);t=txt(s);ad=re.search(r'\|주소\|([^|]+)',t);ad=ad and ad[1]
        if not ad or city[:2] not in ad: continue
        a=t.find('|소개정보|');j=t.find('|공통정보|')
        out.append(dict(u=u,t=v[2],sc=v[0],ad=ad,ll=LL(s),info=t[a+6:j][:900] if a>=0 else '',mod=(re.search(r'최종수정일\|([\d-]+)',t) or [0,0])[1]))
    return out[:3]
def osm(q):
    r={}
    def nom(**k):
        s=g('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(dict(format='jsonv2',addressdetails=1,limit=5,countrycodes='kr',**k)));time.sleep(1.2)
        try: return [dict(lat=float(x['lat']),lng=float(x['lon']),name=x.get('name'),cat=x.get('category')+'/'+x.get('type'),at=x.get('addresstype'),hn=x['address'].get('house_number'),road=x['address'].get('road'),dn=x['display_name'][:140]) for x in json.loads(s)]
        except Exception: return []
    if q['addr']:
        a=re.sub(r',.*$|\s*(지하)?\d+층.*$|\s*[가-힣]+빌딩.*$','',q['addr']).strip();r['a']=nom(q=a);r['aq']=a
    for key in names(q):
        r['n']=nom(q=q['gu'].split()[-1]+' '+key)
        if r['n']: break
    return r
Q=json.load(open('queue_food.json'))
with ThreadPoolExecutor(3) as ex:
    fo=ex.submit(lambda:[osm(q) for q in Q]);fm=ex.submit(lambda:[mich(q) for q in Q])
    with ThreadPoolExecutor(3) as e2: K=list(e2.map(kto,Q))
    M=fm.result();O=fo.result()
R=[dict(q,M=m,K=k,O=o) for q,m,k,o in zip(Q,M,K,O)]
json.dump(R,open('out/food.json','w'),ensure_ascii=False)
print(len(R),'mich',sum(bool(m and not m.get('err')) for m in M),'kto',sum(bool(k) for k in K),'osm addr',sum(bool(o.get('a')) for o in O),'osm name',sum(bool(o.get('n')) for o in O))
