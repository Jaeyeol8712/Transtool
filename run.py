# 2026-12-24 K링크 광주 지역: 명소의 좌표·운영 시간·쉬는 날·요금을 한국관광공사 자료(K-TRIP TIPS)로, 가게 위치는 OSM 으로 확인한다. 막힌 페이지는 우회하지 않는다.
import urllib.request,urllib.parse,re,os,json,html,time
os.makedirs('out',exist_ok=True)
UA={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)','Accept-Language':'ko,en'};B='https://www.ktriptips.com'
def g(u,data=None):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=60).read().decode('utf8','replace')
        except Exception as e: print(u[:70],str(e)[:60]);time.sleep(4*(k+1))
    return ''
N=lambda s:re.sub(r'[^0-9A-Za-z가-힣]','',s)
def txt(s):
    s=re.sub(r'<(script|style).*?</\1>','',s,flags=re.S);s=html.unescape(re.sub(r'<[^>]+>','|',s));return re.sub(r'\s*\|[|\s]*','|',s)
def LL(s):
    co=re.search(r'(3[3-8]\.\d{4,})\D{1,60}(12[4-9]\.\d{4,}|13[01]\.\d{4,})',s);co2=re.search(r'(12[4-9]\.\d{4,}|13[01]\.\d{4,})\D{1,60}(3[3-8]\.\d{4,})',s)
    return (float(co[1]),float(co[2])) if co else (float(co2[2]),float(co2[1])) if co2 else None
Q=['국립아시아문화전당','5·18민주광장','전일빌딩245','5·18민주화운동기록관','양림동역사문화마을','펭귄마을','이장우 가옥','우일선 선교사 사택','호랑가시나무 창작소','사직공원 전망타워','사직공원','국립5·18민주묘지','무등산국립공원','증심사','원효사','의재미술관','무등산 지산유원지','지산유원지','국립광주박물관','광주시립미술관','광주비엔날레','중외공원','광주역사민속박물관','국립광주과학관','우치공원','우치동물원','광주패밀리랜드','광주호 호수생태원','환벽당','충장사','월봉서원','1913송정역시장','송정떡갈비거리','떡갈비거리','대인시장','대인예술시장','남광주시장','양동시장','말바우시장','오리탕거리','유동 오리탕','보리밥거리','무등산 보리밥','동명동 카페거리','동명동','동리단길','충장로','광주 예술의거리','예술의거리','궁동 예술의거리','운천저수지','풍암호수공원','광주월드컵경기장','챔피언스필드','광주극장','푸른길공원','무등산 편백','너릿재','포충사','고싸움','황룡강','송산유원지','시화마을','청춘발산마을','발산마을','광주향교','희경루','상무시민공원','김대중컨벤션센터','518자유공원','5·18자유공원','광주전통문화관','한국문화','빛고을','극락강역','용아생가','쌍암공원','첨단','상무초밥','쑥스초코파이','아필코','산수쌈밥','영암마트']
R={'k':{},'o':{},'n':{}}
seen={}
for q in Q:
    s=g(B+'/kor/search?s_ci=I&s_K='+urllib.parse.quote(q));time.sleep(.5);c=[]
    for m in re.finditer(r'<a class="content_box" href="(/kor/(\w+)/(\d+))" title="([^"]*)">(.*?)</a>',s,re.S):
        t=html.unescape(m[4]);ar=re.sub(r'\s+',' ',txt(m[5]))
        if m[2] in('course','stay','festival') or '광주' not in ar or '경기' in ar: continue
        c.append((m[1],t,ar[:90]))
    R['k'][q]=c[:14]
    for u,t,a in c[:5]:
        if u in seen or not (N(q)[:3] in N(t) or N(t)[:3] in N(q)): continue
        s=g(B+u);time.sleep(.5);x=txt(s);ad=re.search(r'\|주소\|([^|]+)',x);i=x.find('|소개정보|');j=x.find('|공통정보|')
        seen[u]=dict(t=t,ad=ad and ad[1],ll=LL(s),ov=x[max(0,i-700):i][-700:],info=x[i+6:j][:1000] if i>=0 else '',mod=(re.search(r'최종수정일\|([\d-]+)',x) or [0,0])[1])
    print(q,len(c))
R['d']=seen;json.dump(R,open('out/gwangju.json','w'),ensure_ascii=False)
def no(q):
    try: return [{k:x.get(k) for k in('lat','lon','display_name','type','name')} for x in json.loads(g('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=4&countrycodes=kr&accept-language=ko&viewbox=126.64,35.26,127.03,35.05&bounded=1&q='+urllib.parse.quote(q)))]
    except Exception as e: return str(e)[:60]
for q in ['국립아시아문화전당','5·18민주광장','전일빌딩245','양림동 펭귄마을','사직공원 전망타워','국립5·18민주묘지','증심사','국립광주박물관','광주시립미술관','광주비엔날레전시관','국립광주과학관','우치동물원','광주패밀리랜드','광주호 호수생태원','환벽당','월봉서원','1913송정역시장','송정떡갈비거리','대인시장','남광주시장','양동시장','오리탕거리','동명동 카페거리','충장로','예술의거리 광주','운천저수지','광주-기아 챔피언스필드','광주송정역','광주공항','유스퀘어','상무초밥','쑥스초코파이','아필코','월계동 874-7','광주역','문화전당역','광주극장','지산유원지']:
    R['n'][q]=no(q);time.sleep(1.2)
ql='[out:json][timeout:50];nwr["name"~"상무초밥|쑥스|아필코|오리탕|보리밥|산수쌈밥|서울곱창|떡갈비"](35.05,126.64,35.26,127.03);out center tags;'
for h in ('https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter'):
    try: R['o']=[dict(t=e['tags'],ll=(e.get('lat') or e['center']['lat'],e.get('lon') or e['center']['lon'])) for e in json.loads(g(h,urllib.parse.urlencode({'data':ql}).encode()))['elements']];break
    except Exception as e: print('ov',str(e)[:60])
json.dump(R,open('out/gwangju.json','w'),ensure_ascii=False)
