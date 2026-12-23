# -*- coding: utf-8 -*-
"""2026-12-24 K링크 새 지역 광주 (대표 승인). 명소는 한국관광공사 자료(K-TRIP TIPS)에서 좌표·시간·요금을 확인했다.
자료끼리 다르거나 모르는 값은 짐작하지 않고 '확인 필요'로 적는다(대표 지시 05:56).
usage: python3 scripts/klink/tools/add_gwangju.py <sigungu.json>   → places.json · geo.json · scripts/spots_gwangju.json
구역은 5개 구(서울·부산처럼 구 경계 그대로)."""
import json, os, sys
from shapely.geometry import Point, Polygon, box, shape
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = lambda f: os.path.join(ROOT, "build", f); K = "https://www.ktriptips.com/kor/"
# id | 종류 | 위도,경도 | 여는,닫는 | 쉬는 요일(0=일) | 때 | 시간 | 요금(빈칸=모름) | 표시(est·hx·meal) | 주소 | 이름 4개 | 설명 4개 | 시간 글 | 요금 글 | 머무는·추천 | 팁(; 로 나눔) | 자료
ROWS = """
gwangju_acc | palace | 35.14727,126.9208 | 10,18 | 1 | day | 2 | 0 | | 광주 동구 문화전당로 38 | 국립아시아문화전당;国立亚洲文化殿堂;Asia Culture Center (ACC);国立アジア文化殿堂 | 옛 전남도청 자리의 전시·공연 공간;位于旧全南道厅的展览与演出空间;Exhibitions and performances on the site of the former provincial office;旧全羅南道庁跡の展示・公演空間 | 10:00~18:00 (문화창조원·문화정보원은 수·토 20:00까지) · 월요일, 1월 1일 휴관 | 상설 전시 무료 (기획전·공연은 확인 필요) | 약 2시간;낮 | 수·토요일은 문화창조원과 문화정보원이 20시까지 열어요.;바로 앞이 5·18민주광장이라 함께 걸어요. | culture/2009775
gwangju_yangnim | palace | 35.14009,126.91699 | 0,24 | | day | 1.5 | 0 | | 광주 남구 천변좌로446번길 7 | 양림동 역사문화마을;杨林洞历史文化村;Yangnim History & Culture Village;楊林洞歴史文化村 | 근대 선교사 사택과 한옥이 남은 골목;保留近代传教士住宅与韩屋的街巷;Lanes with early missionary homes and hanok;近代宣教師の住宅と韓屋が残る路地 | 상시 개방 | 무료 | 약 1시간 30분;낮 | 이장우가옥은 일요일에 쉬어요(09:00~18:00).;우일선 선교사 사택은 늘 볼 수 있어요. | tourspot/2524187
gwangju_penguin | shop | 35.14018,126.91628 | 10,18 | | day | 1 | 0 | | 광주 남구 백서로 92-8 | 펭귄마을 공예거리;企鹅村工艺街;Penguin Village Craft Street;ペンギン村工芸通り | 옛 물건으로 꾸민 골목과 공방;用旧物装饰的小巷与工坊;Alleys decorated with old objects, plus craft studios;古い品で飾った路地と工房 | 골목 상시 개방, 공방 10:00~18:00 · 공방은 월요일 휴무 | 무료 (체험은 공방마다 다름) | 약 1시간;낮 | 공방은 월요일에 쉬니 다른 요일에 가는 편이 좋아요.;체험은 공방에 직접 물어보고 신청해요. | tourspot/2603494
gwangju_minju | palace | 35.14673,126.92027 | 0,24 | | day | 0.5 | 0 | | 광주 동구 문화전당로 38 | 5·18민주광장;5·18民主广场;5·18 Democracy Square;5・18民主広場 | 1980년 5월의 현장인 옛 도청 앞 광장;1980年5月历史现场的旧道厅前广场;Square before the old provincial office, the site of May 1980;1980年5月の現場、旧道庁前の広場 | 상시 개방 | 무료 | 약 30분;낮 | 전일빌딩245와 국립아시아문화전당이 걸어서 닿는 거리예요. | tourspot/1621360
gwangju_jeonil | palace | 35.14836,126.91872 | 10,18 | | day | 1 | 0 | hx | 광주 동구 금남로 245 | 전일빌딩245;全日大厦245;Jeonil Building 245;全日ビル245 | 5·18의 총탄 자국이 남은 건물;保留5·18弹痕的建筑;Building that still bears bullet marks from May 1980;5・18の弾痕が残る建物 | 시설마다 다름 (확인 필요) · 1월 1일, 설·추석 당일 휴무 | 무료 | 약 1시간;낮 | 주차장이 없어 지하철이나 버스가 편해요. | tourspot/2666987
gwangju_cemetery | palace | 35.23577,126.93925 | 9,18 | | day | 1 | 0 | | 광주 북구 민주로 200 | 국립5·18민주묘지;国立5·18民主墓地;May 18th National Cemetery;国立5・18民主墓地 | 5·18민주화운동 희생자가 잠든 곳;5·18民主化运动牺牲者长眠之地;Resting place of those who died in the May 18 movement;5・18民主化運動の犠牲者が眠る墓地 | 09:00~18:00 (입장 마감 17:00) | 무료 | 약 1시간;낮 | 입장은 17시에 마감해요. | tourspot/126425
gwangju_mudeung | nature | 35.13147,126.94789 | 4,16 | | am | 3 | 0 | | 광주 동구 동산길7번길 5 | 무등산국립공원;无等山国立公园;Mudeungsan National Park;無等山国立公園 | 서석대·입석대 주상절리가 있는 산;拥有瑞石台、立石台柱状节理的名山;Mountain with the Seoseokdae and Ipseokdae rock columns;瑞石台・立石台の柱状節理がある山 | 입산 04:00~16:00 (12~2월), 04:00~17:00 (3~11월) | 무료 | 약 3시간;오전 | 겨울에는 16시까지 입산해야 해요.;날씨나 산불 예방 기간에 따라 막히는 구간이 있어 국립공원 공지를 확인하세요. | tourspot/127575
gwangju_lift | fun | 35.14875,126.94684 | 10,18 | | day | 1.5 | | | 광주 동구 지호로164번길 14-10 | 무등산 리프트·모노레일 (지산유원지);无等山缆椅·单轨列车;Mudeungsan Chairlift & Monorail;無等山リフト・モノレール | 리프트와 모노레일로 오르는 전망;乘缆椅和单轨列车登高望远;Ride a chairlift and monorail to the views;リフトとモノレールで登る展望 | 평일 10:00~18:00 (주말은 확인 필요) | 확인 필요 | 약 1시간 30분;낮 | 요금이 자료마다 달라요. 가기 전에 확인하세요(062-221-2760). | tourspot/2755042
gwangju_museum | palace | 35.189,126.88305 | 10,18 | | day | 1.5 | 0 | | 광주 북구 하서로 110 | 국립광주박물관;国立光州博物馆;Gwangju National Museum;国立光州博物館 | 호남의 유물과 도자기를 보는 국립박물관;展示湖南文物与陶瓷的国立博物馆;National museum of Honam relics and ceramics;湖南の遺物と陶磁器の国立博物館 | 10:00~18:00 (입장 마감 17:30) · 월요일은 확인 필요 | 무료 (유료 특별전 제외) | 약 1시간 30분;낮 | 어린이박물관은 17시까지예요.;월요일에 여는지는 자료마다 달라요. 가기 전에 확인하세요. | culture/129782
gwangju_artmuseum | palace | 35.18318,126.88583 | 10,18 | 1 | day | 1 | 0 | | 광주 북구 하서로 52 | 광주시립미술관;光州市立美术馆;Gwangju Museum of Art;光州市立美術館 | 중외공원 안의 무료 미술관;中外公园内的免费美术馆;Free art museum in Jungoe Park;中外公園にある無料の美術館 | 10:00~18:00 · 월요일, 1월 1일, 설·추석 당일 휴관 | 무료 | 약 1시간;낮 | 역사민속박물관과 같은 공원에 있어요. | culture/129761
gwangju_folk | palace | 35.18398,126.88836 | 9,18 | 1 | day | 1 | 0 | | 광주 북구 서하로 48-25 | 광주역사민속박물관;光州历史民俗博物馆;Gwangju History & Folk Museum;光州歴史民俗博物館 | 광주의 옛 생활과 역사를 보는 곳;了解光州旧时生活与历史;Old life and history of Gwangju;光州の昔の暮らしと歴史 | 09:00~18:00 (입장 마감 17:30) · 월요일, 1월 1일, 공휴일 다음 날 휴관 | 무료 | 약 1시간;낮 | 공휴일 다음 날에도 쉬어요. | culture/130065
gwangju_tower | night | 35.14161,126.91149 | 9,22 | | night | 0.75 | 0 | | 광주 남구 사직길 49-1 | 광주 사직공원 전망타워;光州社稷公园展望塔;Gwangju Sajik Park Observatory;光州社稷公園展望タワー | 도심 야경을 보는 무료 전망대;免费观赏市中心夜景的展望台;Free observatory with downtown night views;都心の夜景を見る無料展望台 | 09:00~22:00 (입장 마감 21:40) | 무료 | 약 40분;밤 | 입장은 21시 40분에 마감해요.;양림동을 둘러본 뒤 이어서 가기 좋아요. | tourspot/2752383
gwangju_songjeong | food | 35.1353,126.79172 | 11,22 | | day | 1 | 0 | any | 광주 광산구 송정로8번길 13 | 1913송정역시장;1913松汀站市场;1913 Songjeong Station Market;1913松汀駅市場 | 광주송정역 앞 먹거리 시장;光州松汀站前的美食市场;Food market in front of Gwangju Songjeong Station;光州松汀駅前のグルメ市場 | 월~목 11:00~22:00, 금~일 11:00~23:00 · 둘째·넷째 월요일 휴무 | 먹거리마다 다름 (확인 필요) | 약 1시간;점심, 저녁 | KTX를 타기 전후에 들르기 좋아요.;둘째·넷째 월요일은 쉬어요. | shopping/2488192
gwangju_tteok | food | 35.139,126.7949 | 11,20 | | day | 1 | | est any | 광주 광산구 광산로29번길 일대 | 송정 떡갈비 거리;松汀牛肉饼街;Songjeong Tteokgalbi Street;松汀トッカルビ通り | 떡갈비와 뼛국을 내는 가게가 모인 골목;聚集牛肉饼与骨汤店的小巷;Lane of tteokgalbi houses that also serve bone broth;トッカルビと骨スープの店が集まる路地 | 가게마다 다름 (확인 필요) | 가게마다 다름 (확인 필요) | 약 1시간;점심, 저녁 | 광주송정역에서 가까워 도착하는 날이나 떠나는 날에 넣기 좋아요. | food/133461
gwangju_yangdong | food | 35.15425,126.90223 | 7,21 | | day | 1 | 0 | any | 광주 서구 천변좌로 238 | 양동시장;良洞市场;Yangdong Market;良洞市場 | 통닭과 홍어로 이름난 큰 시장;以炸鸡和斑鳐闻名的大市场;Large market known for fried chicken and skate;チキンとエイで知られる大きな市場 | 07:00~21:00 (점포마다 다름) · 첫째·셋째·다섯째 일요일 휴무 | 먹거리마다 다름 (확인 필요) | 약 1시간;점심, 저녁 | 첫째·셋째·다섯째 일요일은 쉬는 점포가 많아요. | shopping/2488243
gwangju_daein | food | 35.1539,126.917 | 8,20 | | day | 1 | 0 | any | 광주 동구 제봉로184번길 13-9 | 대인예술시장;大仁艺术市场;Daein Art Market;大仁芸術市場 | 작가 공간이 함께 있는 1959년 시장;设有艺术家空间、始于1959年的市场;Market from 1959 with artists' spaces;作家の空間が同居する1959年からの市場 | 08:00~20:00 (점포마다 다름) | 먹거리마다 다름 (확인 필요) | 약 1시간;낮 | 야시장이 열리는 날은 확인이 필요해요. | shopping/2488220
gwangju_namgwangju | food | 35.139,126.9213 | 9,18 | | day | 1 | | est any | 광주 동구 제봉로17번길 18-6 | 남광주시장;南光州市场;Namgwangju Market;南光州市場 | 해산물과 채소를 파는 원도심 시장;出售海鲜与蔬菜的老城市场;Old-town market for seafood and vegetables;海産物と野菜の旧市街市場 | 점포마다 다름 (확인 필요) · 첫째·셋째 일요일 휴무 | 먹거리마다 다름 (확인 필요) | 약 1시간;낮 | 첫째·셋째 일요일은 쉬어요. | shopping/2565937
gwangju_dongmyeong | cafe | 35.14838,126.9253 | 11,21 | | day | 1 | | est | 광주 동구 장동로 23-16 | 동명동 카페거리;东明洞咖啡街;Dongmyeong-dong Café Street;東明洞カフェ通り | 오래된 주택을 고친 카페가 모인 동네;老住宅改造的咖啡馆聚集地;Neighborhood of cafés in remodeled old houses;古い住宅を改装したカフェの街 | 가게마다 다름 (확인 필요) | 가게마다 다름 (확인 필요) | 약 1시간;낮 | 국립아시아문화전당에서 이어 걷기 좋아요. | tourspot/2565865
gwangju_chungjangno | shop | 35.14812,126.91648 | 11,21 | | eve | 1 | 0 | | 광주 동구 충장로 일대 | 충장로;忠壮路;Chungjang-ro Shopping Street;忠壮路 | 옷집과 소품 가게가 이어진 번화가;服装店与杂货店林立的繁华街;Downtown street of fashion and lifestyle shops;服や雑貨の店が並ぶ繁華街 | 거리 상시 개방 (가게마다 다름, 확인 필요) | 무료 (둘러보기) | 약 1시간;오후, 저녁 | 가게마다 여닫는 시각이 달라요. | shopping/4008430
gwangju_kpop | kpop | 35.14762,126.91724 | 0,24 | | day | 0.5 | 0 | | 광주 동구 충장로 94 | 충장로 케이팝 스타의 거리;忠壮路K-POP明星街;Chungjang-ro K-pop Star Street;忠壮路K-POPスターの通り | 광주 출신 케이팝 스타를 만나는 거리;介绍光州出身K-POP明星的街道;Street celebrating K-pop stars from Gwangju;光州出身のK-POPスターを紹介する通り | 상시 개방 | 무료 | 약 30분;낮 | 충장로 안에 있어 함께 둘러봐요. | tourspot/2946224
gwangju_science | fun | 35.22986,126.84986 | 9.5,17.5 | 1 | day | 3 | 3000 | | 광주 북구 첨단과기로 235 | 국립광주과학관;国立光州科学馆;Gwangju National Science Museum;国立光州科学館 | 빛과 소리를 주제로 한 체험 과학관;以光与声为主题的体验科学馆;Hands-on science museum about light and sound;光と音をテーマにした体験科学館 | 09:30~17:30 (입장 마감 16:30) · 월요일, 1월 1일, 설·추석 당일 휴관 | 어른 3,000원 · 청소년·어린이 2,000원 | 약 3시간;낮 | 천체투영관과 4D영상관은 요금을 따로 내요. | culture/2033294
gwangju_zoo | fun | 35.223,126.8891 | 9,18 | | day | 2 | 0 | | 광주 북구 우치로 677 | 우치공원 동물원;牛峙公园动物园;Uchi Park Zoo;牛峙公園動物園 | 입장권 없이 보는 무료 동물원;无需门票的免费动物园;Free zoo, no ticket needed;入場券なしで見られる無料動物園 | 09:00~18:00 (입장 마감 17:00) | 무료 | 약 2시간;낮 | 주차는 5시간까지 1,000원(소형차)이에요. | tourspot/2002480
gwangju_family | fun | 35.22269,126.89359 | 10,18 | | day | 4 | 32000 | | 광주 북구 우치로 677 | 광주패밀리랜드;光州家庭乐园;Gwangju Family Land;光州ファミリーランド | 우치공원에 있는 놀이공원;位于牛峙公园的游乐园;Amusement park in Uchi Park;牛峙公園にある遊園地 | 10:00~18:00 (날씨에 따라 바뀜) | 자유이용권 어른 32,000원 · 공원 입장 어른 6,000원 | 약 4시간;낮 | 비나 추위로 일찍 닫을 수 있어 누리집을 확인하세요. | tourspot/127539
gwangju_lake | nature | 35.1843,127.0012 | 9,18 | | day | 1 | 0 | | 광주 북구 충효동 905 | 광주호 호수생태원;光州湖生态园;Gwangjuho Lake Eco Park;光州湖湖水生態園 | 호숫가 습지와 숲을 걷는 산책길;漫步湖畔湿地与树林;Walk through lakeside wetland and woods;湖畔の湿地と林を歩く散策路 | 09:00~18:00 | 무료 | 약 1시간;낮 | 환벽당과 담양 소쇄원이 가까워 함께 묶기 좋아요. | tourspot/129443
gwangju_hwanbyeok | palace | 35.18552,127.00281 | 0,24 | | day | 0.5 | 0 | | 광주 북구 환벽당길 10 | 환벽당;环碧堂;Hwanbyeokdang Pavilion;環碧堂 | 무등산 자락의 조선 시대 정자;无等山脚下的朝鲜时代亭子;Joseon-era pavilion below Mudeungsan;無等山の麓にある朝鮮時代の東屋 | 상시 개방 | 무료 | 약 30분;낮 | 주차장이 없어 광주호 호수생태원에 세우고 걷는 편이 편해요. | tourspot/127401
gwangju_uijae | palace | 35.12932,126.9674 | 9.5,17 | 1 | day | 0.5 | 2000 | | 광주 동구 증심사길 155 | 의재미술관;毅斋美术馆;Uijae Museum of Korean Art;毅斎美術館 | 증심사 오르는 길의 한국화 미술관;通往证心寺路上的韩国画美术馆;Korean painting museum on the way to Jeungsimsa;証心寺へ登る道の韓国画美術館 | 09:30~17:00 (10~3월, 입장 마감 16:30) · 월요일, 설·추석 당일 휴관 | 어른 2,000원 · 청소년 1,000원 | 약 30분;낮 | 4~9월에는 17시 30분까지 열어요. | culture/130497
gwangju_cinema | fun | 35.14982,126.91246 | 11,21 | | day | 2 | 10000 | hx | 광주 동구 충장로5가 62-2 | 광주극장;光州剧场;Gwangju Cinema;光州劇場 | 손간판이 남은 오래된 단관 극장;保留手绘招牌的老式单厅影院;Old single-screen cinema with hand-painted signs;手描き看板が残る古い単館映画館 | 상영 시간표 확인 필요 | 성인 10,000원 | 약 2시간;낮, 저녁 | 상영작과 시간은 극장 공지를 확인하세요. | culture/3380156
gwangju_woljeong | palace | 35.23583,126.74519 | 0,24 | | day | 0.75 | 0 | | 광주 광산구 광곡길 133 | 월봉서원 (빙월당);月峰书院;Wolbong Seowon Academy;月峰書院 | 고봉 기대승을 기리는 서원;纪念高峰奇大升的书院;Confucian academy honoring scholar Gi Dae-seung;高峰・奇大升を祀る書院 | 상시 개방 | 무료 | 약 45분;낮 | 시내에서 떨어져 있어 차로 가는 편이 편해요. | tourspot/250450
"""
GU = {"29110": ("24010", ["동구", "东区", "Dong-gu", "東区"]), "29140": ("24020", ["서구", "西区", "Seo-gu", "西区"]), "29155": ("24030", ["남구", "南区", "Nam-gu", "南区"]), "29170": ("24040", ["북구", "北区", "Buk-gu", "北区"]), "29200": ("24050", ["광산구", "光山区", "Gwangsan-gu", "光山区"])}


def rings(g, nd):
    out = []
    for p in ([g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))):
        if not p.is_empty and p.geom_type == "Polygon":
            p = orient(p, sign=-1.0); out.append([[[round(x, nd), round(y, nd)] for x, y in r.coords] for r in [p.exterior] + list(p.interiors)])
    return out


def main():
    P = [p for p in json.load(open(B("places.json"), encoding="utf-8")) if p["r"] != "gwangju"]; new, spots = [], {}
    for l in ROWS.strip().split("\n"):
        i, c, ll, o, cl, best, h, cost, fl, st, n, d, hrs, fee, sw, tips, src = [x.strip() for x in l.split("|")]
        n, d, f = [x.strip() for x in n.split(";")], [x.strip() for x in d.split(";")], fl.split(); assert len(n) == len(d) == 4, i
        p = {"id": i, "c": c, "r": "gwangju", "cost": int(cost) if cost else None, "rsv": False, "closed": [int(x) for x in cl.split(",")] if cl else [], "prem": False, "st": st, "n": dict(zip(("ko", "zh", "en", "ja"), n)), "d": dict(zip(("ko", "zh", "en", "ja"), d)),
             "lat": float(ll.split(",")[0]), "lng": float(ll.split(",")[1]), "o": [float(x) for x in o.split(",")], "best": best, "meal": "any" if "any" in f else None, "h": float(h)}
        for k in ("est", "hx"):
            if k in f:
                p[k] = 1
        new.append(p)
        spots[i] = {"k": 1, "one": d[0] + ".", "see": [], "facts": {"hours": hrs, "fee": fee, "stay": sw.split(";")[0], "when": sw.split(";")[1], "access": st}, "tips": [t.strip() for t in tips.split(";")], "src": [["K-TRIP TIPS(한국관광공사 자료) — " + n[0], K + src]], "checked": "2026-12-24"}
    k = next(j for j, p in enumerate(P) if p["r"] not in KR)   # 국내 장소 끝(해외 앞)
    json.dump(P[:k] + new + P[k:], open(B("places.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(spots, open(os.path.join(os.path.dirname(ROOT), "spots_gwangju.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    F = json.load(open(sys.argv[1], encoding="utf-8"))["features"]; mine = {}
    for f in F:
        g = shape(f["geometry"]).buffer(0); s = str(f["properties"]["sig_cd"])
        if s in GU: mine[s] = g
    land = unary_union(list(mine.values())); x0, y0, x1, y1 = land.bounds; ex = max(x1 - x0, y1 - y0) * 0.35; ctx = box(x0 - ex, y0 - ex, x1 + ex, y1 + ex)
    neigh = []
    fill = ctx.difference(land.buffer(0.002)); n = 6   # 내륙: 빈 곳이 바다로 보이지 않게 격자로 채운다(겹치면 색이 뒤집혀 이웃 경계는 넣지 않는다)
    X0, Y0, X1, Y1 = ctx.bounds
    for a in range(n):
        for b in range(n):
            c = fill.intersection(box(X0 + (X1 - X0) * a / n, Y0 + (Y1 - Y0) * b / n, X0 + (X1 - X0) * (a + 1) / n, Y0 + (Y1 - Y0) * (b + 1) / n))
            neigh += [[r[0]] for r in rings(c, 3) if Polygon(r[0]).area > 1e-6]
    geo = json.load(open(B("geo.json"), encoding="utf-8")); reg = {"munis": [], "neigh": neigh, "districts": [], "water": []}
    for i in [i for i in geo["pd"] if i.startswith("gwangju_")]: geo["pd"].pop(i)
    for s, (code, nm) in GU.items():
        reg["munis"].append({"code": code, "n": nm, "g": rings(mine[s].simplify(0.0012), 4)})
        ids = [p["id"] for p in new if min(GU, key=lambda q: mine[q].distance(Point(p["lng"], p["lat"]))) == s]
        for i in ids: geo["pd"][i] = code
        reg["districts"].append({"id": code, "n": nm, "ids": ids, "g": rings(mine[s].simplify(0.0008), 4), "kind": "gu"})
        print(nm[0], ids); bad = [p["st"] for p in new if p["id"] in ids and nm[0] not in p["st"]]; assert not bad, bad
    geo["regions"]["gwangju"] = reg
    json.dump(geo, open(B("geo.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("광주", len(new), "곳")


KR = {r["id"] for r in json.load(open(B("regions.json"), encoding="utf-8")) if r["cc"] == "kr"} | {"gwangju"}
if __name__ == "__main__":
    main()
