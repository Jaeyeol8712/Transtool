# 2026-12-24 K링크 광주 지역 2차: 명소의 좌표·운영 시간·쉬는 날·요금을 한국관광공사 자료(K-TRIP TIPS)로, 가게 위치는 OSM 으로 확인한다. 막힌 페이지는 우회하지 않는다.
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
R={}
for u in ['/kor/culture/2009775','/kor/tourspot/1621360','/kor/tourspot/2524187','/kor/tourspot/1621447','/kor/tourspot/250450','/kor/tourspot/2946224','/kor/tourspot/1621334','/kor/tourspot/2755042','/kor/tourspot/127539','/kor/tourspot/1621360']:
    s=g(B+u);time.sleep(.5);x=txt(s);t=re.search(r'<title>(.*?)</title>',s,re.S);ad=re.search(r'\|주소\|([^|]+)',x);i=x.find('|소개정보|');j=x.find('|공통정보|')
    R[u]=dict(t=t and html.unescape(t[1]).strip(),ad=ad and ad[1],ll=LL(s),ov=x[max(0,i-500):i],info=x[i+6:j][:1500] if i>=0 else '',mod=(re.search(r'최종수정일\|([\d-]+)',x) or [0,0])[1])
def no(q):
    try: return [{k:x.get(k) for k in('lat','lon','display_name','type','name')} for x in json.loads(g('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=3&countrycodes=kr&accept-language=ko&q='+urllib.parse.quote(q)))]
    except Exception as e: return str(e)[:60]
R['n']={}
for q in ['함박마을 연수구','연수동 연수구','역삼동 강남구','논현동 강남구','삼성동 강남구','후암동 용산구','용산동2가 용산구','용산역 용산구','서울중앙성원','우사단로 용산구','해운대구청','달맞이길117번가길','속초시청','속초관광수산시장','둔산동 대전 서구','갈마동 대전','봉명동 대전 유성구','신탄진역','제주시청','노형동 제주시','삼도2동 제주시','용담3동 제주시','서귀포시청','월계동 광산구 광주','상무지구 광주','유동 북구 광주','무등산국립공원 광주 북구','강남구청','대종로460번길 대전','수인분당선 연수역','인천글로벌캠퍼스 송도과학로28번길','영동전통시장 강남구']:
    R['n'][q]=no(q);time.sleep(1.2)
json.dump(R,open('out/gwangju2.json','w'),ensure_ascii=False)
