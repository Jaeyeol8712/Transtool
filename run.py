# 2026-12-24 맛집 좌표 2차: OSM 에서 같은 길의 건물 번호와 가게 이름을 찾는다. 관광공사 이름 변형도 한 번 더.
import urllib.request,urllib.parse,json,time,os,re,html
os.makedirs('out',exist_ok=True)
UA={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)'}
def ov(ql):
    for h in ('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter'):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(h,data=urllib.parse.urlencode({'data':ql}).encode(),headers=UA),timeout=150).read())['elements']
        except Exception as e: print(h[8:30],str(e)[:60]);time.sleep(12)
    return None
Q=json.load(open('queue_food2.json'));R={}
for gu,v in Q.items():
    c=gu.split()[-1];big=gu.split()[0];a=f'area["name"~"^{big}"]["admin_level"="4"]->.b;area(area.b)["name"="{c}"]["admin_level"~"^(5|6)$"]->.a;'
    a=f'rel["name"="{c}"]["boundary"="administrative"]["admin_level"~"^(5|6)$"];map_to_area->.a;'
    o={}
    if v['names']:
        rx='|'.join(v['names']).replace('"','')
        o['names']=ov(f'[out:json][timeout:120];{a}nwr["name"~"{rx}",i](area.a);out center tags 120;');time.sleep(4)
    if v['roads']:
        rx='|'.join(sorted(set(v['roads'])))
        o['roads']=ov(f'[out:json][timeout:120];{a}nwr["addr:street"~"^({rx})$"]["addr:housenumber"](area.a);out center tags 1500;');time.sleep(4)
    R[gu]=o;print(gu,{k:(len(x) if x is not None else None) for k,x in o.items()})
json.dump(R,open('out/food2.json','w'),ensure_ascii=False)
