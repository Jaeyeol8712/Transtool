# -*- coding: utf-8 -*-
"""sapa — 2026-12-03 새 해외 지역 '사파'(베트남 라오까이성, K링크 region id sapa, 장소 id 접두어 sa_) 데이터. 확인일 2026-12-03.
장소 7곳: 판시판·사파 성당·함롱산·깟깟 마을·타반 마을·실버 폭포·오꾸이호 고개.
가이드 1개: guide-sapa-from-hanoi (slug "sapa-from-hanoi", kw 베트남사파 21550, 하노이사파 1410).
K링크 연결: sa_church '사파 성당', sa_fansipan '판시판', sa_catcat '깟깟 마을' (가이드 본문에 각각 3번 이상).

확인한 사실 (출처):
- vietnam.travel(베트남 관광청) 지속가능 여행 일정: 하노이→사파 리무진 밴 450,000동부터 5~6시간, 야간열차 900,000동부터 라오까이까지 약 8시간+사파 약 1시간,
  기사 딸린 차 편도 약 350만 동. 라오까이 안내: 버스·차 약 5.5~6.5시간, 야간열차 약 7.5~8시간+약 1시간, 라오짜이·타반 므엉호아 계곡, 판시판 3,143m.
  사파 안내: 케이블카 6km 약 15분, 9~11월이 좋은 때.
- 라오까이 신문(baolaocai.vn, 2026.10.11, 라오까이 철도운수 영업소 인용): 10.10 새 시각표 하노이 출발 SP15 21:45→05:20, SP3 22:00→05:50, SP7 22:40→06:27,
  라오까이 출발 SP16 21:25→05:15, SP4 21:50→05:40, SP8 12:05→19:30.
- Sun World Fansipan(sunworld.vn): 운영 07:30~17:00(변동 가능), 2026 안내 케이블카 왕복 성인 850,000동·어린이(1m~1.4m 미만) 550,000동·1m 미만 무료,
  라오까이역→사파 약 35km, 정상은 시내보다 7~10도 낮음. Sun Paradise Land(운영사 안내): 므엉호아 열차 선플라자→케이블카역 약 2km 약 6분,
  케이블카역은 성당 일대에서 약 3km, 정상부 산악열차 또는 계단 약 600개.
- 라오까이 신문(2024.7.9): 2025.1.1부터 판시판 정상 구역·깟깟 폭포 참관료 16세 이상 10,000동, 16세 미만 5,000동(성 인민의회 결의 05/2024).
- 라오까이 신문(2021.12.23): 성당 1925년 착공 1935년 완공, 종탑 18m, 화강암, 뒤가 함롱산. (2026.5.12) 깟깟 마을 약 2~3km, 흐몽족 직조·쪽염색·은세공·공연.
  (2025.3.1) 타반 마을 산길 약 10km, 자이족. (2024.10.23) 함롱산 오르는 길은 성당 옆 작은 길, 타반의 구름다리(꺼우머이).
- VietnamPlus(2026.2.22): 함롱산에서 시내 전경, 성당 주변 저녁 야시장, 오꾸이호 고개 겨울 서리. VietnamPlus(top50 기사): 실버 폭포 성당에서 약 12km, 높이 100m 이상.
- 라오까이 신문(2021.10.15)·년전(2024.4.30): 오꾸이호 고개 길이 약 50km, 정상 약 2,000m, 라오까이~라이쩌우.

메모(확인 못 한·애매한 숫자 / 못 쓴 것):
- 노이바이공항→사파 직행 버스 시각·요금은 공식 출처 없음 -> 안 씀. CITY_LINES apMin=330 은 하노이→사파 버스 5~6.5시간(vietnam.travel) 기준 대략값(공항 출발 실측 아님).
- 버스·열차 요금 '부터'는 vietnam.travel 기사 값(기사 날짜 표시 없음). 열차 좌석 등급별 요금, 하노이 승차역 출입구는 확인 못 함.
- Sun World 케이블카 마지막 시각: 공식 페이지 07:30~17:00과 Sun Paradise Land 글(요일별 8:00~14:30 등)이 달라 요일별 시간은 쓰지 않고 '방문 전 확인'.
  므엉호아 열차·정상 산악열차 요금은 표기가 모호해 쓰지 않음. 참관료가 케이블카 표에 포함되는지 확인 못 함. 2025년 성 통합 뒤 참관료 결의 변동 여부 확인 못 함.
- 깟깟 마을 입장권 요금(언론·운영 글마다 7만~15만 동으로 다름), 함롱산·실버 폭포·타반 요금과 운영 시간은 '방문 전 확인'.
- 실버 폭포 거리·높이는 언론(VietnamPlus) 값. 좌표는 공식 좌표가 없어 대표 지점의 대략값(특히 실버 폭포·오꾸이호 고개·타반).
- fly=280 은 하노이 데이터의 인천 비행 분을 그대로 씀.
"""

CITY_LINES = """C sapa vn 22.3364 103.8438 0 280 | 사파|沙坝|Sa Pa|サパ | 판시판 케이블카와 계단식 논, 소수민족 마을의 고원 도시 | Highland town with the Fansipan cable car, rice terraces and hill villages
A HAN 21.2212 105.8072 330 | 노이바이공항|内排机场|Noi Bai (HAN)|ノイバイ空港
S sa_stay_center 22.3358 103.8425 | 사파 성당·시내 중심|沙坝石教堂·镇中心|Church Square & Town Center|サパ教会・中心部 | 광장과 야시장, 판시판행 열차 타는 곳이 가까운 중심가 | Town center near the square, night market and the train toward Fansipan
S sa_stay_valley 22.2990 103.8840 | 타반·므엉호아 계곡|大湾村·芒花谷|Ta Van & Muong Hoa Valley|タヴァン・ムオンホア谷 | 계단식 논 사이 홈스테이가 있는 조용한 마을 | Quiet homestays among the rice terraces
Z sa_z1 | 사파 시내 | Sa Pa Town
P sa_church palace 22.3355 103.8420 0.5 o=A | 사파 성당|沙坝石教堂|Sa Pa Stone Church|サパ石の教会 | 1935년 완공한 시내 한가운데 화강암 성당 | Granite church in the town center, completed in 1935
P sa_hamrong nature 22.3372 103.8455 2 am o=D | 함롱산|含龙山|Ham Rong Mountain|ハムロン山 | 성당 뒤로 올라 시내를 내려다보는 산 | Hill behind the church with views over town
Z sa_z2 | 판시판·깟깟 | Fansipan & Cat Cat
P sa_fansipan nature 22.3220 103.8220 5 am o=D | 판시판|番西邦峰|Fansipan|ファンシーパン | 케이블카로 오르는 높이 3,143m 봉우리 | 3,143 m summit reached by cable car
P sa_catcat nature 22.3290 103.8325 2.5 am o=D | 깟깟 마을|猫猫村|Cat Cat Village|カットカット村 | 시내에서 가까운 흐몽족 마을과 폭포 | Hmong village and waterfall close to town
Z sa_z3 | 므엉호아 계곡 | Muong Hoa Valley
P sa_tavan nature 22.2985 103.8845 3 o=A | 타반 마을|大湾村|Ta Van Village|タヴァン村 | 계단식 논에 둘러싸인 자이족 마을 | Giay village surrounded by rice terraces
Z sa_z4 | 폭포·고개 (서쪽) | Waterfall & Pass (west)
P sa_silverfall nature 22.3615 103.7790 0.75 o=D | 실버 폭포|银瀑布|Silver Waterfall (Thac Bac)|シルバー滝 | 성당에서 약 12km, 100m 넘게 떨어지는 폭포 | Falls of over 100 m, about 12 km from the church
P sa_oquyho nature 22.3540 103.7735 1 eve o=A | 오꾸이호 고개|乌归湖垭口|O Quy Ho Pass|オクイホー峠 | 라이쩌우로 넘어가는 약 50km 산악 도로 | Mountain road of about 50 km toward Lai Chau"""

_VT_ITIN = ("베트남 관광청 — 사파 일정과 하노이 이동", "https://vietnam.travel/things-to-do/sapa-itinerary-sustainable-travellers/")
_VT_SAPA = ("베트남 관광청 — 사파", "https://vietnam.travel/places-to-go/northern-vietnam/sapa")
_VT_LAOCAI = ("베트남 관광청 — 라오까이", "https://vietnam.travel/place-to-go/northern-midlands-mountains/lao-cai/")
_SW = ("Sun World Fansipan Legend 공식", "https://sunworld.vn/en/fansipan")
_SW_GUIDE = ("Sun World Fansipan 공식 — 2026 여행 안내", "https://sunworld.vn/en/fansipan/travel-guide/your-essential-fansipan--travel-guide-from-a-to-z-most-detailed-2026-23023")
_SPL = ("Sun Paradise Land — 판시판 이용 안내", "https://sunparadiseland.com/en/tin-tuc/the-most-detailed-sun-world-fansipan-legend-experience-guide-2025-5861")
_LC_TRAIN = ("라오까이 신문 — 하노이~라오까이 열차 새 시각 (2026.10)", "https://baolaocai.vn/tuyen-duong-sat-ha-noi-lao-cai-tang-len-3-doi-tau-khach-moi-ngay-them-lua-chon-cho-du-khach-post911633.html")
_LC_FEE = ("라오까이 신문 — 판시판·깟깟 참관료", "https://baolaocai.vn/se-thu-phi-khach-tham-quan-khu-vuc-dinh-fansipan-va-thac-cat-cat-post386596.html")
_LC_CHURCH = ("라오까이 신문 — 사파 석조 성당", "https://baolaocai.vn/nha-tho-da-co-diem-du-lich-hap-dan-cua-sa-pa-post350972.html")
_LC_CATCAT = ("라오까이 신문 — 깟깟 마을 (2026.05)", "https://baolaocai.vn/cat-cat-ban-nguoi-mong-dep-nhat-tay-bac-post899387.html")
_LC_VILLAGE = ("라오까이 신문 — 사파 마을 5곳", "https://baolaocai.vn/5-ban-lang-nhat-dinh-phai-den-khi-du-lich-sa-pa-post398127.html")
_LC_VIEW = ("라오까이 신문 — 사파 명소 사진", "https://baolaocai.vn/anh-nhung-diem-den-dep-o-sa-pa-post392242.html")
_LC_PASS = ("라오까이 신문 — 오꾸이호 고개", "https://baolaocai.vn/kham-pha-ve-dep-hung-vy-cua-vua-deo-viet-nam-post468419.html")
_VNP_SPRING = ("VietnamPlus(베트남통신) — 사파 명소 (2026.02)", "https://www.vietnamplus.vn/nhung-diem-du-lich-sa-pa-khong-the-bo-lo-vao-dip-dau-xuan-post1094351.vnp")
_VNP_TOP = ("VietnamPlus(베트남통신) — 사파 성당·실버 폭포", "https://www.vietnamplus.vn/ly-do-de-sa-pa-lot-top-50-nhung-thi-tran-nho-dep-nhat-the-gioi-post862028.vnp")

ARTICLES = []

SPOTS = {
 "sa_church": dict(
   one="사파 시내 한가운데 있는 화강암 성당으로, 1925년에 짓기 시작해 1935년에 완공했어요. 뒤로는 함롱산이 서 있어요.",
   see=[("석조 외관", "화강암으로 지은 성당 건물"), ("종탑", "높이 18m 종탑"), ("성당 앞 광장", "저녁이면 야시장으로 붐비는 주변")],
   facts=dict(hours="외부는 상시, 내부 개방·미사 시간은 방문 전 확인", fee="방문 전 확인", stay="약 20~30분", when="오전 또는 야시장이 서는 저녁", access="사파 시내 중심, 시내 숙소에서 걸어서 이동"),
   tips=["성당 옆 작은 길이 함롱산 오르는 길로 이어지니 두 곳을 한 번에 묶어요.", "예배 중에는 조용히 하고 내부 출입은 현장 안내를 따라요.", "토요일 밤에는 광장에 사람이 몰리니 사진은 낮에 먼저 찍어요."],
   src=[_LC_CHURCH, _VNP_SPRING, _VNP_TOP],
   checked="2026-12-03", photo=None),
 "sa_hamrong": dict(
   one="사파 성당 뒤로 솟은 산으로, 올라가면 시내 전체가 내려다보여요. 구름이 낀 날에는 거리 위로 구름이 지나가는 모습을 볼 수 있어요.",
   see=[("시내 전망", "사파 시내를 한눈에 보는 자리"), ("꽃 정원", "설 무렵 색이 짙은 산 위 꽃밭"), ("구름 풍경", "시내를 덮는 구름")],
   facts=dict(hours="방문 전 확인", fee="방문 전 확인", stay="약 1~2시간", when="구름과 안개를 살펴 맑은 시간", access="사파 성당 근처 작은 길에서 걸어 올라가요"),
   tips=["오르막과 계단이 있으니 미끄럽지 않은 신발을 신어요.", "안개가 짙으면 전망이 가려지니 하늘이 트인 시간에 올라가요.", "먼 마을까지 갈 시간이 없을 때 구름 보는 곳으로 골라요."],
   src=[_LC_VIEW, _VNP_SPRING],
   checked="2026-12-03", photo=None),
 "sa_fansipan": dict(
   one="높이 3,143m 봉우리로, 약 6km 케이블카를 타면 15분 안팎에 정상부에 닿아요. 정상 아래에는 불교 사원 단지가 있어요.",
   see=[("케이블카", "므엉호아 계곡 위를 지나는 약 6km 구간"), ("사원 단지", "대불상과 탑, 선원"), ("정상", "3,143m 표지, 산악열차나 계단 약 600개로 이동")],
   facts=dict(hours="07:30~17:00 (변동 가능, 케이블카 막차는 방문 전 확인)", fee="케이블카 왕복 성인 850,000동, 1m~1.4m 미만 550,000동, 1m 미만 무료 (2026년 안내)", stay="약 반나절", when="맑은 날 오전", access="케이블카역은 사파 성당 일대에서 약 3km, 선플라자에서 므엉호아 열차 약 6분"),
   tips=["정상은 시내보다 7~10도쯤 낮으니 겨울에는 방한 겉옷과 장갑을 챙겨요.", "주말과 공휴일에는 표를 미리 사고 출발 20~30분 전에 도착해요.", "므엉호아 열차와 정상 산악열차는 케이블카 표와 별도 상품일 수 있으니 표 구성을 확인해요."],
   src=[_SW_GUIDE, _SW, _VT_SAPA],
   checked="2026-12-03", photo=None),
 "sa_catcat": dict(
   one="사파 시내에서 약 2~3km 떨어진 흐몽족 마을이에요. 나무 집과 시냇물, 계단식 논 사이를 걸어 둘러봐요.",
   see=[("전통 수공예", "삼베 짜기, 쪽 염색, 은세공"), ("민속 공연", "정해진 시간에 여는 음악·춤 공연"), ("폭포와 시냇가", "마을 아래 물가 산책길")],
   facts=dict(hours="방문 전 확인", fee="마을 입장권은 현장 확인 (폭포 구역 참관료 16세 이상 10,000동, 2025년 시행분)", stay="약 2~3시간", when="오전", access="사파 시내에서 약 2~3km, 걷거나 택시"),
   tips=["내려갈 때는 쉬워도 올라올 때 가파르니 체력과 돌아올 차편을 먼저 생각해요.", "입장권과 작은 가게 계산에 쓸 동(VND) 현금을 준비해요.", "비나 안개 뒤에는 돌길이 미끄러우니 운동화를 신어요."],
   src=[_LC_CATCAT, _LC_FEE, _VT_SAPA],
   checked="2026-12-03", photo=None),
 "sa_tavan": dict(
   one="므엉호아 계곡의 계단식 논에 둘러싸인 마을로, 자이족 등 소수민족이 살아요. 사파 시내에서 산길로 약 10km예요.",
   see=[("계단식 논", "므엉호아 계곡을 따라 이어지는 논"), ("꺼우머이(구름다리)", "타반 지역의 다리"), ("마을 홈스테이", "논 사이의 현지 숙소")],
   facts=dict(hours="상시 (마을), 구역 입장료·운영 시간은 방문 전 확인", fee="방문 전 확인", stay="약 3시간 또는 1박", when="벼가 익는 9~10월 무렵, 맑은 낮", access="사파 시내에서 산길 약 10km, 트레킹이나 택시"),
   tips=["트레킹 전에 가이드와 코스와 돌아오는 방법을 먼저 정해요.", "황금빛 논 풍경은 가을(9~11월) 이야기라 겨울에는 모습이 다를 수 있어요.", "홈스테이에 묵으면 해 지기 전에 도착하도록 출발해요."],
   src=[_LC_VILLAGE, _LC_VIEW, _VT_LAOCAI],
   checked="2026-12-03", photo=None),
 "sa_silverfall": dict(
   one="사파 성당에서 약 12km 떨어진 폭포로, 100m 넘는 높이에서 물이 떨어져요. 오꾸이호 고개 바로 아래쪽에 있어요.",
   see=[("폭포 물줄기", "100m 넘게 떨어지는 흰 물보라"), ("산길 풍경", "고개로 올라가는 도로변 산세"), ("오꾸이호 방향", "이어서 올라가는 고갯길")],
   facts=dict(hours="방문 전 확인", fee="방문 전 확인", stay="약 30~45분", when="낮", access="사파 성당에서 약 12km, 택시·기사 딸린 차"),
   tips=["오꾸이호 고개와 같은 방향이라 차 한 번에 묶어요.", "물보라와 계단 때문에 미끄러우니 밑창이 거친 신발을 신어요.", "폭포 앞에서 돌아올 차를 못 잡을 수 있으니 왕복 차편을 미리 정해요."],
   src=[_VNP_TOP],
   checked="2026-12-03", photo=None),
 "sa_oquyho": dict(
   one="라오까이와 라이쩌우를 잇는 길이 약 50km의 산악 고개로, 정상부는 해발 약 2,000m예요. 구름이 자주 덮이고 겨울에는 서리가 내리기도 해요.",
   see=[("굽이진 고갯길", "절벽을 따라 도는 도로"), ("구름과 석양", "정상부에서 보는 산 풍경"), ("천국의 문 일대", "고개 정상 부근, 근처에 유리다리 시설")],
   facts=dict(hours="도로는 상시, 전망 시설 시간은 방문 전 확인", fee="전망 지점·유리다리 등 시설 요금은 방문 전 확인", stay="약 1시간", when="맑은 날 늦은 오후", access="사파 시내에서 서쪽 방향, 택시·기사 딸린 차"),
   tips=["안개가 짙거나 서리가 낀 날에는 오토바이 운전을 피하고 차를 타요.", "정상부는 바람이 차니 겉옷을 챙겨요.", "해 지는 시간에 맞추면 어두운 산길을 내려오게 되니 돌아올 차를 잡아 둬요."],
   src=[_LC_PASS, _VNP_SPRING],
   checked="2026-12-03", photo=None),
}

PLACES = {}
STAYS = []

GUIDE = {
 "slug": "sapa-from-hanoi", "name": "하노이에서 사파", "date": "2026-12-03",
 "kw": ("베트남사파", 21550),
 "title": "베트남 사파 가는 법 — 하노이에서 버스·리무진·라오까이 야간열차 시간·요금과 주의점",
 "desc": "베트남 사파를 하노이에서 가는 법을 리무진 밴 약 5~6시간과 라오까이행 야간열차 시각, 수단별 요금 시작가, 도착 뒤 사파 성당·판시판·깟깟 마을 동선, 판시판 케이블카 요금과 겨울 주의점까지 정리했습니다.",
 "answer": "하노이에서 사파는 <b>리무진 밴·버스</b>로 약 5~6시간 30분, <b>야간열차</b>로 라오까이까지 약 8시간에 차로 약 1시간을 더 가요. 시간을 아끼려면 버스, 누워서 밤에 이동하려면 열차예요. 시내에 내리면 <b>사파 성당</b>을 기준으로 <b>깟깟 마을</b>과 <b>판시판</b> 케이블카 일정을 짜면 돼요.",
 "body": [
  ("버스와 열차 중 고르기 (먼저 정리)",
   "<ul><li><b>리무진 밴</b>: 450,000동부터, 약 5~6시간. 사파 시내에 내려요 (베트남 관광청)</li>"
   "<li><b>버스·차</b> 전체로는 약 5시간 30분~6시간 30분으로도 안내해요</li>"
   "<li><b>야간열차</b>: 900,000동부터, 라오까이역까지 간 뒤 사파까지 차로 갈아타요</li>"
   "<li><b>기사 딸린 차</b>: 편도 약 350만 동. 문 앞에서 문 앞까지 가요</li></ul>"
   "<p>요금은 시작가라 좌석 등급과 날짜에 따라 달라져요. 입국 서류는 <a href=\"/guide-vietnam-evisa.html\">베트남 무비자·전자비자 정리</a>에서 먼저 확인하세요.</p>"),
  ("라오까이 야간열차 (시각)",
   "<ul><li>하노이 출발 → 라오까이 도착: SP15 21:45 → 05:20, SP3 22:00 → 05:50, SP7 22:40 → 06:27</li>"
   "<li>라오까이 출발 → 하노이 도착: SP16 21:25 → 05:15, SP4 21:50 → 05:40, SP8 12:05 → 19:30(낮 열차)</li>"
   "<li>2026년 10월 10일부터 적용한 시각이에요 (라오까이 신문, 철도 영업소 인용)</li>"
   "<li>라오까이역에서 사파까지는 약 35km, 버스나 택시로 약 1시간이에요</li></ul>"
   "<p>시각은 시기에 따라 바뀌어요. 표를 살 때 열차 번호, 출발 시각, 하노이 쪽 타는 곳을 다시 확인하세요. 12월 말과 설 연휴에는 일찍 예매하는 편이 좋아요.</p>"),
  ("하노이 시내·공항에서 출발할 때",
   "<ul><li>노이바이 공항에서 바로 가는 차편은 업체마다 달라요. 공식 시각표를 찾지 못해 여기에는 적지 않았어요</li>"
   "<li>예약할 때 타는 곳(구시가지 픽업·터미널·공항), 내리는 곳, 짐 개수를 확인해요</li>"
   "<li>밤 도착 항공편이면 하노이에서 하루 묵고 아침에 출발하는 일정이 무난해요</li>"
   "<li>야간열차는 새벽에 도착하니 숙소의 이른 체크인이나 짐 맡기기를 물어 두세요</li></ul>"
   "<p>앞뒤 일정은 <a href=\"/travel-hanoi.html\">하노이 여행 코스</a>와 맞춰 보세요.</p>"),
  ("사파 도착 뒤 동선 (성당·깟깟·판시판)",
   "<ul><li><b>사파 성당</b>: 시내 중심의 1935년 완공 석조 성당. <b>사파 성당</b> 뒤가 함롱산이에요</li>"
   "<li><b>깟깟 마을</b>: 시내에서 약 2~3km. 흐몽족의 직조·염색·은세공을 볼 수 있어요</li>"
   "<li><b>판시판</b>: 높이 3,143m. 케이블카 약 6km, 15분 안팎이에요</li>"
   "<li><b>판시판</b> 케이블카 왕복: 성인 850,000동, 키 1m~1.4m 미만 550,000동, 1m 미만 무료 (2026년 안내)</li>"
   "<li>케이블카역은 <b>사파 성당</b> 일대에서 약 3km, 선플라자에서 므엉호아 열차로 약 6분이에요</li></ul>"
   "<p>도착한 날은 <b>사파 성당</b>과 <b>깟깟 마을</b>, 다음 날 맑은 오전에 <b>판시판</b>을 넣으면 날씨에 따라 바꾸기 쉬워요. <b>깟깟 마을</b>은 돌아올 때 오르막이에요. 지도는 <a href=\"/klink/#sa_church\">K링크에서 사파 성당 보기</a>, <a href=\"/klink/#sa_catcat\">깟깟 마을 보기</a>, <a href=\"/klink/#sa_fansipan\">판시판 보기</a>로 확인해요.</p>"),
  ("겨울 주의점과 수단별 정리",
   "<ul><li>사파는 겨울에 춥고 안개가 잦아요. <b>판시판</b> 정상은 시내보다 7~10도쯤 낮고 영하로 내려갈 수 있어요</li>"
   "<li>산길은 안개와 서리로 늦어질 수 있어요. 하노이에서 귀국편을 타는 날에는 여유 시간을 크게 두세요</li>"
   "<li>2025년부터 <b>판시판</b> 정상 구역과 <b>깟깟 마을</b> 폭포 구역에는 참관료(16세 이상 1만 동, 16세 미만 5천 동)가 정해졌어요. 표에 포함되는지는 살 때 확인하세요</li></ul>"
   "<div class=\"at-table\"><table><thead><tr><th>수단</th><th>시간(약)</th><th>요금(편도)</th><th>이럴 때</th></tr></thead><tbody>"
   "<tr><td>리무진 밴</td><td>5~6시간</td><td>450,000동부터</td><td>낮에 빨리</td></tr>"
   "<tr><td>야간열차+차</td><td>8시간+1시간</td><td>900,000동부터</td><td>밤에 누워서</td></tr>"
   "<tr><td>기사 딸린 차</td><td>방문 전 확인</td><td>약 350만 동</td><td>인원·짐이 많을 때</td></tr>"
   "</tbody></table></div>"
   "<p>요금과 시간은 베트남 관광청 안내 기준이에요(방문 전 확인). 야간열차 요금에 라오까이~사파 차비가 들어 있는지는 따로 확인하세요.</p>"
   "<div class=\"b-tip\"><p><b>실전 팁</b> 갈 때는 야간열차, 올 때는 낮 리무진처럼 섞어도 돼요. <b>판시판</b>은 날짜를 고정하지 말고 날씨가 트인 오전에 올라가세요.</p></div>"),
 ],
 "faq": [
  ("하노이에서 사파까지 얼마나 걸려요?", "리무진 밴이나 버스는 약 5~6시간 30분, 야간열차는 라오까이까지 약 7시간 30분~8시간에 사파까지 차로 약 1시간이 더 걸려요."),
  ("사파까지 기차가 바로 가나요?", "아니요. 열차는 라오까이역까지 가요. 거기서 약 35km를 버스나 택시로 이동해요."),
  ("하노이에서 사파 가는 요금은 얼마예요?", "베트남 관광청 안내로 리무진 밴 450,000동부터, 야간열차 900,000동부터, 기사 딸린 차 편도 약 350만 동이에요. 날짜와 좌석에 따라 달라요."),
  ("판시판 케이블카 요금은 얼마예요?", "2026년 안내로 왕복 성인 850,000동, 키 1m 이상 1.4m 미만 어린이 550,000동, 1m 미만은 무료예요. 바뀔 수 있으니 방문 전 확인하세요."),
  ("12월 사파는 많이 추워요?", "춥고 안개가 잦아요. 판시판 정상은 시내보다 7~10도쯤 낮고 영하가 될 수 있어 방한 겉옷과 장갑이 필요해요."),
 ],
 "tools": ["exchange_rate_calculator", "airport_transport_compare_calculator", "roaming_esim_compare_calculator"],
 "sources": [
  ("베트남 관광청 — 사파 일정과 하노이 이동 (확인 2026.12.03)", _VT_ITIN[1]),
  ("베트남 관광청 — 라오까이 이동 시간 (확인 2026.12.03)", _VT_LAOCAI[1]),
  ("베트남 관광청 — 사파·판시판 (확인 2026.12.03)", _VT_SAPA[1]),
  ("라오까이 신문 — 하노이~라오까이 열차 시각 2026.10 (확인 2026.12.03)", _LC_TRAIN[1]),
  ("Sun World Fansipan 공식 — 2026 요금·이동 안내 (확인 2026.12.03)", _SW_GUIDE[1]),
  ("Sun Paradise Land — 므엉호아 열차·케이블카역 안내 (확인 2026.12.03)", _SPL[1]),
  ("라오까이 신문 — 판시판·깟깟 참관료 (확인 2026.12.03)", _LC_FEE[1]),
  ("라오까이 신문 — 사파 석조 성당 (확인 2026.12.03)", _LC_CHURCH[1]),
  ("라오까이 신문 — 깟깟 마을 (확인 2026.12.03)", _LC_CATCAT[1]),
 ],
}
