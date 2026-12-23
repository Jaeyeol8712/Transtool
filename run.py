# 2026-12-24 맛집 좌표 3차: 짧은 골목길의 길 모양(OSM)과 지번 확인
import urllib.request,urllib.parse,json,time,os
os.makedirs('out',exist_ok=True)
UA={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)'}
def ov(ql):
    for h in ('https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter','https://overpass-api.de/api/interpreter'):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(h,data=urllib.parse.urlencode({'data':ql}).encode(),headers=UA),timeout=60).read())['elements']
        except Exception as e: print(h[8:30],str(e)[:60]);time.sleep(8)
def no(q):
    try: return [{k:x.get(k) for k in('lat','lon','display_name','type')} for x in json.loads(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=3&countrycodes=kr&accept-language=ko&q='+urllib.parse.quote(q),headers=UA),timeout=30).read())]
    except Exception as e: return str(e)[:60]
R={'w':{},'n':{}}
B={'incheon':'37.36,126.60,37.44,126.71','busan':'35.14,129.13,35.18,129.21','daejeon':'36.30,127.38,36.35,127.45','seoul':'37.47,126.90,37.60,127.08'}
for b,rs in {'incheon':['한나루로196번길','청능대로53번길','먼우금로222번길','송도과학로28번길','청량로'],'busan':['달맞이길117번가길','달맞이길65번길','구남로'],'daejeon':['대종로460번길'],'seoul':['자하문로17길','동광로15길','대사관로5길','한강대로40길']}.items():
    R['w'][b]=ov(f'[out:json][timeout:50];way["highway"]["name"~"^({"|".join(rs)})$"]({B[b]});out geom tags;');time.sleep(3)
    print(b,len(R['w'][b] or []))
for q in ['제주시 삼도2동 1069-2','제주시 무근성길','제주시 어영길','제주시 용담삼동 1174-1','인천시립박물관','인천상륙작전기념관','힐스테이트 레이크 송도','캠퍼스타운역','광주 광산구 월계동 874-7','경동리인뷰2차 해운대','달맞이길65번길 154 해운대구','달맞이길117번가길 219 해운대구','대종로460번길 57 대전 중구','한나루로196번길 8 인천','김희선몸국 제주','정성듬뿍제주국','대원식당 용산구','정성손칼국수 용산구']:
    R['n'][q]=no(q);time.sleep(1.3)
json.dump(R,open('out/food3.json','w'),ensure_ascii=False)
