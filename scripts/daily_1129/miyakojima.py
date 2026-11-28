# -*- coding: utf-8 -*-
"""miyakojima — 2026-11-29 새 해외 지역 '미야코지마'(일본 오키나와현, K링크 region id miyakojima, 장소 id 접두어 mk_) 데이터. 확인일 2026-11-29.
장소 8곳: 이라부 대교·시모지시마 17END·도오리이케(이라부·시모지 3) + 요나하 마에하마 비치·구리마 대교·히가시헨나자키(남부·동부 3) +
  이케마 대교·스나야마 비치(북부 2). 사이트에 travel-miyakojima*.html 이 없어 이번 글(travel-miyakojima-attractions)이 정보처 역할.
글 1개: travel-miyakojima-attractions (kind=trip, kw 미야코지마 69000).
메모(출처): 오키나와 관광 공식 OTS(visitokinawajapan.com: Miyako Island·Irabu·Shimoji·Ikema 페이지), 미야코지마 관광협회(miyako-guide.net:
  다리 길이·개통, 도오리이케, 가는 법), 미야코지마시(city.miyakojima.lg.jp 해변 안내), 오키나와현(17END 통행 안내), 미야코 시모지시마 공항 터미널
  (shimojishima.jp: 진에어 취항 안내 PDF·택시·이동 안내), 기상청 미야코지마 평년값(1991~2020).
메모(인천 노선): 진에어 인천~미야코(시모지시마 공항 SHI) 2024년 5월 29일 취항, 당시 시각 인천 12:40 → 시모지시마 15:10(약 2시간 30분, 공항 터미널 PDF).
  2026년 6월 1일 보도(진에어 발표 인용) 기준 매일 운항, 한국 항공사 유일 직항. 부산~미야코지마 2026년 4월 취항(목·일 주 2회).
  -> fly=150. 지금 시각표는 확인 못 함('방문 전 확인'). 미야코 공항(MMY)은 국제선 없음, 나하 경유 시 나하~미야코 약 45분(관광협회).
메모(확인 못 한·애매한 숫자):
  - 미야코 공항→히라라 시내 이동 시간 공식 값 못 찾음 -> apMin 15(대략). 시모지시마 공항→시내 택시 약 25분·약 3,500엔(공항 터미널 안내, 작성 시점 불명) -> apMin 25.
  - 히가시헨나자키 등대(평안명기 등대) 상시 참관 시간·요금은 공식 값을 못 찾아 '방문 전 확인'. 높이 24.5m·곶 길이 약 2km 는 OTS·관광협회.
  - 이라부 대교 3,540m(관광협회·OTS), 2015년 개통(OTS). 이케마 대교 1,425m·1992년 2월, 구리마 대교 1,690m·1995년 3월(관광협회).
  - 12월 수영 가능 여부: 공식 기준·수온 값 못 찾음 -> 쓰지 않고 평년 기온만(12월 평균 20.0도, 최고 22.2도, 최저 18.2도, 강수 147.2mm).
    시 공식: 소개한 해변은 해수욕장이 아니라 사고는 이용자 책임.
  - 스나야마 비치·이케마 대교까지 시내에서 걸리는 시간 공식 값 없음 -> 쓰지 않음. 이케마섬은 미야코섬에서 차로 약 30분(OTS, 출발점 불명확).
  - 시모지시마 공항 버스(에어포트 라이너·리조트선)는 항공편 시각에 맞춰 운행, 요금·시간 확인 못 함. 루프 버스는 2025년 2월까지 운행 안내만 봄 -> 쓰지 않음.
  - 니시자토 거리(시내 번화가)는 공식 상세 페이지를 못 찾아 장소로 넣지 않음.
  - 좌표는 다리 가운데·해변 대표 지점 등 대략값(소수 4자리). 도시 중심은 히라라 시내.
"""

CITY_LINES = """C miyakojima jp 24.8050 125.2810 0 150 | 미야코지마|宫古岛|Miyakojima|宮古島 | 이라부 대교와 요나하 마에하마 비치, 다리로 섬을 잇는 바다 드라이브 | Bridge-hopping sea drives past Irabu Bridge and Yonaha Maehama Beach
A MMY 24.7828 125.2950 15 | 미야코 공항|宫古机场|Miyako (MMY)|宮古空港
A SHI 24.8267 125.1447 25 | 시모지시마 공항|下地岛机场|Shimojishima (SHI)|下地島空港
S mk_stay_hirara 24.8040 125.2800 | 히라라 시내|平良市区|Hirara Downtown|平良市街地 | 미야코 공항에서 가깝고 식당이 모인 섬 중심가 | Island center with restaurants, close to Miyako Airport
S mk_stay_south 24.7280 125.3560 | 남부 리조트 해안|南部度假海岸|South Coast Resorts|南部リゾート | 시기라 비치 쪽 리조트가 모인 남쪽 해안 | Resort strip on the south coast near Shigira Beach
Z mk_z1 | 이라부·시모지시마 | Irabu & Shimoji
P mk_irabu nature 24.8150 125.2430 0.75 o=A | 이라부 대교|伊良部大桥|Irabu Bridge|伊良部大橋 | 길이 3,540m, 통행료 없는 다리 중 일본에서 가장 긴 다리 | 3,540 m, Japan's longest toll-free bridge
P mk_17end nature 24.8440 125.1480 1 eve o=A | 시모지시마 17END|下地岛17END|Shimoji 17END|下地島17END | 활주로 북쪽 끝 해변, 수영 금지 | Beach at the runway's north end, no swimming
P mk_tooriike nature 24.8125 125.1380 0.75 o=A | 도오리이케|通池|Tooriike Ponds|通り池 | 바다와 동굴로 이어진 두 연못, 현 천연기념물 | Twin ponds linked to the sea by caves, prefectural natural monument
Z mk_z2 | 남부·동부 | South & East
P mk_maehama nature 24.7330 125.2620 1.5 o=A | 요나하 마에하마 비치|与那霸前滨海滩|Yonaha Maehama Beach|与那覇前浜ビーチ | 약 7km 이어지는 흰 모래 해변 | White sand beach stretching about 7 km
P mk_kurima nature 24.7290 125.2520 0.75 o=A | 구리마 대교|来间大桥|Kurima Bridge|来間大橋 | 마에하마 남쪽에서 구리마섬으로 가는 1,690m 다리 | 1,690 m bridge to Kurima Island south of Maehama
P mk_hennazaki nature 24.7190 125.4710 1.25 o=D | 히가시헨나자키|东平安名崎|Cape Higashi-Hennazaki|東平安名崎 | 약 2km 뻗은 동쪽 끝 곶과 24.5m 흰 등대 | Eastern cape about 2 km long with a 24.5 m white lighthouse
Z mk_z3 | 북부·시내 근교 | North & near Hirara
P mk_sunayama nature 24.8290 125.2830 1 o=A | 스나야마 비치|砂山海滩|Sunayama Beach|砂山ビーチ | 모래 언덕 너머 작은 만, 아치 바위 | Small cove past a sand dune with an arch rock
P mk_ikema nature 24.9190 125.2630 0.75 o=A | 이케마 대교|池间大桥|Ikema Bridge|池間大橋 | 섬 북쪽 끝에서 이케마섬으로 가는 1,425m 다리 | 1,425 m bridge from the north tip to Ikema Island"""

ARTICLES = [
 dict(
  kind="trip",
  slug="travel-miyakojima-attractions",
  region="miyakojima",
  places=["mk_irabu", "mk_maehama", "mk_sunayama", "mk_hennazaki", "mk_ikema", "mk_kurima", "mk_17end", "mk_tooriike"],
  kw=("미야코지마", 69000),
  name="미야코지마 여행",
  title="미야코지마 여행 — 이라부 대교·요나하 마에하마 비치·시모지시마 17END, 다리 드라이브 동선과 인천 직항",
  desc="미야코지마 이라부 대교·이케마 대교·구리마 대교 다리 드라이브와 요나하 마에하마 비치·스나야마 비치, 시모지시마 17END·도오리이케, 인천 직항과 나하 경유, 렌터카, 12월 날씨를 공식 안내 기준으로 정리했습니다.",
  intro="<b>이라부 대교</b>·<b>이케마 대교</b>·<b>구리마 대교</b> 세 다리를 차로 잇고 <b>요나하 마에하마 비치</b>와 <b>시모지시마 17END</b>를 도는 미야코지마 정리예요.",
  first="먼저 알아둘 것: 인천에서 진에어 직항이 시모지시마 공항으로 매일 다니고(2026년 6월 발표 기준), 그 밖에는 나하를 거쳐 미야코 공항으로 가요(나하~미야코 약 45분). 볼거리가 섬 곳곳의 다리·해변·곶에 흩어져 있어 렌터카로 도는 게 편해요.",
  cards=[
   ("가는 법 (인천 직항·나하 경유)",
    "<ul><li>인천~미야코(시모지시마 공항): 진에어 매일 운항, 한국 항공사 유일 직항 (2026년 6월 1일 발표 기준)</li>"
    "<li>2024년 5월 취항 때 시각은 인천 12:40 → 시모지시마 15:10, 약 2시간 30분 (지금 시각표는 방문 전 확인)</li>"
    "<li>나하 경유: 나하~미야코 공항 약 45분, 시모지시마 공항은 약 50분 (미야코지마 관광협회)</li>"
    "<li>부산~미야코지마는 2026년 4월 취항, 목·일 주 2회</li></ul>"
    "<p>본섬 오키나와와 묶는다면 <a href=\"/travel-okinawa.html\">오키나와 여행 코스</a>를 먼저 보고 나하에서 한 번 더 타면 돼요. 미야코섬까지 오는 여객선은 없어 비행기로만 와요.</p>"),
   ("세 다리 드라이브 (이라부·이케마·구리마)",
    "<ul><li><b>이라부 대교</b>: 3,540m, 통행료 없는 다리 중 일본에서 가장 길어요(2015년 개통). 미야코섬과 이라부섬을 이어요</li>"
    "<li><b>이케마 대교</b>: 1,425m, 1992년 2월 개통. 섬 북쪽 끝 니시헨나자키에서 이케마섬으로 건너가요</li>"
    "<li><b>구리마 대교</b>: 1,690m, 1995년 3월 개통. 다리 위에서 <b>요나하 마에하마 비치</b>가 보여요</li></ul>"
    "<p>세 다리 모두 통행료가 없어요. <b>이라부 대교</b>를 건너면 작은 다리로 시모지섬까지 이어져 차로 그대로 돌 수 있어요.</p>"),
   ("해변 (요나하 마에하마·스나야마)",
    "<ul><li><b>요나하 마에하마 비치</b>: 흰 모래가 약 7km 이어지는 해변, 주차장·화장실·샤워·매점이 있어요 (관광협회)</li>"
    "<li><b>스나야마 비치</b>: 모래 언덕을 넘으면 나오는 작은 만, 아치 모양 바위가 볼거리예요</li>"
    "<li>스노클링은 아라구스쿠 해안·시기라 비치가 알려져 있어요</li></ul>"
    "<p>미야코지마시는 소개한 해변이 정식 해수욕장이 아니라 사고는 이용자 책임이라고 안내해요. 위험 생물·깊은 곳·조류를 조심하세요. <b>스나야마 비치</b>는 히라라 시내 북쪽이라 시내 숙소에서 가볍게 다녀오기 좋아요.</p>"),
   ("시모지시마 17END·도오리이케 (서쪽)",
    "<ul><li><b>시모지시마 17END</b>: 시모지시마 공항 활주로 북쪽 끝 해변, 비행기 뜨고 내리는 모습과 해 질 녘 풍경이 좋아요. 수영은 금지예요</li>"
    "<li>17END 관리 통로는 관계 차량 말고는 차가 못 들어가요. 걸어서 가고, 단차와 모래로 미끄러운 곳을 조심하세요 (오키나와현)</li>"
    "<li><b>도오리이케</b>: 지름 약 75m·55m 두 연못이 바다와 동굴로 이어진 곳, 현 천연기념물. 나무 산책로로 한 바퀴 돌아요</li></ul>"
    "<p><b>도오리이케</b> 산책로 입구에 주차장이 있어요. 해 지기 전에 <b>도오리이케</b>를 먼저 보고 <b>시모지시마 17END</b>로 옮기면 동선이 짧아요.</p>"),
   ("히가시헨나자키·12월 날씨",
    "<ul><li><b>히가시헨나자키</b>: 섬 동쪽 끝에서 바다로 약 2km 뻗은 곶, 끝에 24.5m 흰 등대가 있어요</li>"
    "<li>등대 오르는 시간·요금은 공식 값을 못 찾아 방문 전 확인하세요</li>"
    "<li>12월 평년 기온: 평균 20.0도, 낮 최고 22.2도, 밤 최저 18.2도, 강수 147.2mm (기상청 1991~2020년)</li></ul>"
    "<p>12월 바다 수영 가능 여부는 공식 기준이 없어 단정하지 않아요. 겨울에는 다리 드라이브와 해변 산책 위주로 잡고, 바람막이를 챙기세요.</p>"),
  ],
  table=(["곳", "알아둘 것", "어디"], [
   ["이라부 대교", "3,540m, 통행료 없음", "미야코섬~이라부섬"],
   ["이케마 대교", "1,425m, 1992년 개통", "섬 북쪽 끝"],
   ["구리마 대교", "1,690m, 마에하마가 보임", "섬 남서쪽"],
   ["마에하마", "약 7km 흰 모래, 샤워·주차장", "구리마 대교 북쪽"],
   ["스나야마 비치", "모래 언덕 너머 아치 바위", "히라라 시내 북쪽"],
   ["17END", "수영 금지, 차 통행 금지", "시모지시마 공항 북쪽"],
   ["도오리이케", "두 연못, 현 천연기념물", "시모지섬 서쪽"],
   ["히가시헨나자키", "약 2km 곶, 24.5m 등대", "섬 동쪽 끝"],
  ]),
  tip="시모지시마 공항에 내리면 이라부 대교·도오리이케·시모지시마 17END가 가까워 첫날 오후를 서쪽으로 잡고, 이튿날 남부·동부(마에하마·구리마 대교·히가시헨나자키)로 넘어가면 같은 길을 두 번 안 달려요.",
  faq=[
   ("인천에서 미야코지마 직항이 있나요?", "진에어가 인천~시모지시마 공항을 매일 운항해요(2026년 6월 발표 기준). 2024년 취항 때 비행 시간은 약 2시간 30분이었어요. 지금 시각표는 예약 전 확인하세요."),
   ("직항이 아니면 어떻게 가나요?", "나하 공항에서 미야코 공항까지 약 45분 비행기를 한 번 더 타요. 도쿄·오사카 등에서 오는 국내선도 있고, 여객선은 없어요."),
   ("미야코지마는 렌터카가 꼭 필요한가요?", "다리·해변·곶이 섬 곳곳에 흩어져 있어 렌터카가 편해요. 시모지시마 공항에도 렌터카 업체가 있고, 버스는 항공편 시각에 맞춘 공항 노선 위주예요."),
   ("12월에 미야코지마 바다에서 수영할 수 있나요?", "공식 기준이 없어 단정하기 어려워요. 12월 평년 낮 최고 기온은 22.2도예요. 시는 소개 해변이 해수욕장이 아니라고 안내하니 들어간다면 스스로 안전을 챙기세요."),
   ("시모지시마 17END에서 수영할 수 있나요?", "수영은 금지예요. 관리 통로는 관계 차량 말고는 차가 못 들어가니 걸어서 가세요."),
  ],
  sources=[
   ("오키나와 관광 공식 — Miyako Island (확인 2026.11.29)", "https://visitokinawajapan.com/destinations/miyako-islands/miyako-island/"),
   ("오키나와 관광 공식 — Irabu Island (확인 2026.11.29)", "https://visitokinawajapan.com/destinations/miyako-islands/irabu-island/"),
   ("오키나와 관광 공식 — Shimoji Island (확인 2026.11.29)", "https://visitokinawajapan.com/destinations/miyako-islands/shimoji-island/"),
   ("오키나와 관광 공식 — Ikema Island (확인 2026.11.29)", "https://visitokinawajapan.com/destinations/miyako-islands/ikema-island/"),
   ("미야코지마 관광협회 — Beauty Spot (확인 2026.11.29)", "https://en.miyako-guide.net/beautyspot.html"),
   ("미야코지마 관광협회 — 가는 법 (확인 2026.11.29)", "https://miyako-guide.net/about/access/"),
   ("미야코지마 관광협회 — 마에하마 비치 (확인 2026.11.29)", "https://miyako-guide.net/spots/spots-785/"),
   ("미야코지마시 — 비치·마린 레저 (확인 2026.11.29)", "https://www.city.miyakojima.lg.jp/kanko/annai/beach.html"),
   ("오키나와현 — 17END 관리 통로 통행 (확인 2026.11.29)", "https://www.pref.okinawa.jp/machizukuri/kowankuko/1012617/1012639/1023024.html"),
   ("미야코 시모지시마 공항 터미널 — 진에어 인천 노선 취항 안내 (확인 2026.11.29)", "https://shimojishima.jp/wp-content/uploads/2024/05/20240529_jinair.pdf"),
   ("기상청 — 미야코지마 평년값 (확인 2026.11.29)", "https://www.data.jma.go.jp/stats/etrn/view/nml_sfc_ym.php?prec_no=91&block_no=47927&year=&month=&day=&view="),
  ],
 ),
]

_OTS_MIYAKO = ("오키나와 관광 공식 — Miyako Island", "https://visitokinawajapan.com/destinations/miyako-islands/miyako-island/")
_OTS_IRABU = ("오키나와 관광 공식 — Irabu Island", "https://visitokinawajapan.com/destinations/miyako-islands/irabu-island/")
_OTS_SHIMOJI = ("오키나와 관광 공식 — Shimoji Island", "https://visitokinawajapan.com/destinations/miyako-islands/shimoji-island/")
_OTS_IKEMA = ("오키나와 관광 공식 — Ikema Island", "https://visitokinawajapan.com/destinations/miyako-islands/ikema-island/")
_OTS_3DAYS = ("오키나와 관광 공식 — Three Days Exploring Miyako Island", "https://visitokinawajapan.com/plan-your-trip/recommended-trips/three-days-miyako-island/")
_MG_SPOT = ("미야코지마 관광협회 — Beauty Spot", "https://en.miyako-guide.net/beautyspot.html")
_MG_MAEHAMA = ("미야코지마 관광협회 — 마에하마 비치", "https://miyako-guide.net/spots/spots-785/")
_CITY_BEACH = ("미야코지마시 — 비치·마린 레저", "https://www.city.miyakojima.lg.jp/kanko/annai/beach.html")
_PREF_17 = ("오키나와현 — 17END 관리 통로 통행", "https://www.pref.okinawa.jp/machizukuri/kowankuko/1012617/1012639/1023024.html")

SPOTS = {
 "mk_irabu": dict(
   one="미야코섬과 이라부섬을 잇는 길이 3,540m 다리로, 통행료 없는 다리 중 일본에서 가장 길어요. 2015년에 열렸어요.",
   see=[("다리 위 바다 풍경", "양쪽으로 펼쳐지는 얕은 바다 빛깔"), ("마키야마 전망대", "이라부섬 쪽 언덕에서 다리를 내려다보는 자리"), ("시모지섬 연결", "건너편에서 작은 다리로 시모지섬까지 이어지는 길")],
   facts=dict(hours="상시 (도로)", fee="무료 (통행료 없음)", stay="약 30분~1시간 (전망 포함)", when="맑은 날 낮", access="히라라 시내 쪽에서 차로 진입, 시모지시마 공항에서 이라부섬을 거쳐 차로 이동"),
   tips=["다리 위에서는 차를 세울 수 없으니 사진은 건너편 이라부섬 쪽 전망 자리에서 찍어요.",
         "마키야마 전망대에서 다리까지 차로 약 5분이라 다리를 건넌 뒤 바로 들르기 좋아요.",
         "이라부섬·시모지섬은 여객선이 없어 이 다리가 유일한 길이니, 시모지시마 공항 이용 날에도 같은 길로 다녀요."],
   src=[_MG_SPOT, _OTS_IRABU, _OTS_3DAYS],
   checked="2026-11-29", photo=None),
 "mk_17end": dict(
   one="시모지시마 공항 활주로 북쪽 끝에 붙은 해변으로, 맑은 바다와 비행기 뜨고 내리는 모습을 함께 봐요. 해 질 녘 풍경으로 알려져 있어요.",
   see=[("활주로 끝 바다", "얕은 바다가 활주로 옆까지 이어지는 풍경"), ("비행기 이착륙", "머리 위로 지나가는 비행기"), ("해 질 녘", "서쪽 바다로 지는 해")],
   facts=dict(hours="상시 (관리 통로는 걸어서만 통행)", fee="무료", stay="약 30분~1시간", when="해 질 녘, 비행기 시각", access="이라부 대교를 건너 시모지섬 북쪽으로 차 이동, 통로 입구부터는 걸어서"),
   tips=["수영은 금지라 물놀이 대신 산책·사진 위주로 가요.",
         "관리 통로는 관계 차량 말고는 차가 못 들어가니 입구 밖에 차를 두고 걸어가요(자전거·킥보드는 천천히 달리면 가능).",
         "통로에 단차가 있고 바다에서 날린 모래로 미끄러운 곳이 있어 샌들보다 운동화가 나아요."],
   src=[_OTS_SHIMOJI, _PREF_17],
   checked="2026-11-29", photo=None),
 "mk_tooriike": dict(
   one="시모지섬 서쪽에 지름 약 75m·55m 두 연못이 나란히 있고, 물속 굴과 동굴로 바다와 이어진 곳이에요. 오키나와현 천연기념물이에요.",
   see=[("두 연못", "거의 같은 크기로 나란한 짙은 파란 연못"), ("나무 산책로", "연못 둘레를 도는 보행로"), ("다이빙 지점", "물속 동굴로 이어지는 상급 다이빙 장소")],
   facts=dict(hours="상시 (방문 전 확인)", fee="무료", stay="약 30분~1시간", when="낮, 맑은 날", access="이라부 대교를 건너 시모지섬 서쪽으로 차 이동"),
   tips=["산책로 시작점에 주차장이 있어 차를 두고 바로 걸어 들어가요.",
         "동굴 다이빙은 상급 기술이 필요해 혼자 들어가지 말고 투어로 가요.",
         "해 지기 전에 보고 시모지시마 17END로 옮기면 해 질 녘에 맞출 수 있어요."],
   src=[_MG_SPOT, _OTS_SHIMOJI, _OTS_3DAYS],
   checked="2026-11-29", photo=None),
 "mk_maehama": dict(
   one="흰 모래가 약 7km 이어지는 미야코섬 대표 해변이에요. 해마다 열리는 트라이애슬론 미야코지마 대회 출발점이기도 해요.",
   see=[("7km 흰 모래 해변", "끝없이 이어지는 고운 모래"), ("구리마 대교 풍경", "해변 남쪽으로 보이는 다리"), ("얕은 바다", "멀리까지 얕고 맑은 바다 빛깔")],
   facts=dict(hours="상시", fee="무료 (샤워 등 시설 요금은 방문 전 확인)", stay="약 1~2시간", when="낮, 맑은 날", access="섬 남서쪽 시모지 요나하, 구리마 대교 바로 북쪽 (차 이동)"),
   tips=["주차장·화장실·샤워·매점이 있어 짐을 차에 두고 가볍게 내려가요.",
         "시는 정식 해수욕장이 아니라고 안내하니 물에 들어갈 때 깊은 곳·조류를 스스로 살펴요.",
         "관광협회가 해안에 폐유 덩어리가 밀려온 적이 있다고 알렸으니 맨발일 때 발밑을 봐요."],
   src=[_MG_MAEHAMA, _CITY_BEACH, _OTS_MIYAKO],
   checked="2026-11-29", photo=None),
 "mk_kurima": dict(
   one="미야코섬과 구리마섬을 잇는 길이 1,690m 다리로, 1995년 3월에 열렸어요. 다리 위에서 요나하 마에하마 비치가 보여요.",
   see=[("다리 위 풍경", "북쪽으로 보이는 마에하마 해변"), ("류구조 전망대", "구리마섬 쪽에서 다리를 보는 전망대"), ("구리마섬 마을", "작은 섬의 카페·가게")],
   facts=dict(hours="상시 (도로)", fee="무료 (통행료 없음)", stay="약 30분~1시간 (구리마섬 포함)", when="낮", access="요나하 마에하마 비치 남쪽에서 바로 진입 (차 이동)"),
   tips=["류구조 전망대가 다리에서 차로 약 4분이라 건너간 뒤 바로 들러요.",
         "마에하마와 같은 지역이라 해변을 본 뒤 이어서 건너면 동선이 짧아요."],
   src=[_MG_SPOT, _OTS_MIYAKO, _OTS_3DAYS],
   checked="2026-11-29", photo=None),
 "mk_hennazaki": dict(
   one="미야코섬 동쪽 끝에서 바다로 약 2km 뻗은 가느다란 곶이에요. 끝에 높이 24.5m 흰 등대가 서 있어요.",
   see=[("곶 끝 등대", "24.5m 흰 등대"), ("양쪽 바다", "좁은 곶 양옆으로 펼쳐지는 바다"), ("니시헨나자키 비교", "북서쪽 끝의 조용한 곶, 차로 약 45분")],
   facts=dict(hours="곶은 상시, 등대 참관 시간은 방문 전 확인", fee="곶 무료, 등대 요금 방문 전 확인", stay="약 1시간~1시간 10분", when="낮, 바람 약한 날", access="섬 동쪽 끝 구스쿠베 호라, 차 이동"),
   tips=["등대 참관은 날씨로 쉬는 날이 있어 강풍·비 오는 날에는 곶 산책만 생각하고 가요.",
         "히라라 시내·서쪽 다리들과 반대편이라 남부 해안(시기라 쪽) 숙소에 묵는 날에 넣어요."],
   src=[_OTS_MIYAKO, _MG_SPOT, _OTS_3DAYS],
   checked="2026-11-29", photo=None),
 "mk_sunayama": dict(
   one="모래 언덕을 넘으면 나오는 작은 만의 해변이에요. 아치 모양 바위로 알려져 있어요.",
   see=[("모래 언덕 길", "나무 터널과 모래 언덕을 넘는 진입로"), ("아치 바위", "해변의 아치 모양 바위"), ("작은 만", "아늑하게 둘러싸인 흰 모래 해변")],
   facts=dict(hours="상시", fee="무료", stay="약 1시간", when="낮", access="히라라 시내 북쪽, 차 이동 뒤 모래 언덕을 걸어서 넘음"),
   tips=["바비큐와 음주는 금지라고 관광협회가 안내한 적이 있어 먹을 것은 간단히 챙겨요.",
         "모래 언덕을 걸어 넘어야 해 짐은 가볍게 들고 가요.",
         "정식 해수욕장이 아니라 감시원이 없을 수 있으니 물에 들어갈 때 조류를 살펴요."],
   src=[_OTS_MIYAKO, _CITY_BEACH],
   checked="2026-11-29", photo=None),
 "mk_ikema": dict(
   one="미야코섬 북쪽 끝 니시헨나자키에서 이케마섬으로 건너가는 길이 1,425m 다리예요. 1992년 2월에 열렸어요.",
   see=[("다리 위 바다", "섬 북쪽의 맑은 바다"), ("이케마 습지", "오키나와에서 가장 큰 습지, 새 관찰"), ("이키즈 비치", "썰물 때 하트 모양 바위가 보이는 해변")],
   facts=dict(hours="상시 (도로)", fee="무료 (통행료 없음)", stay="약 1~2시간 (이케마섬 포함)", when="낮, 썰물 시각", access="섬 북쪽 끝으로 차 이동, 미야코섬에서 차로 약 30분"),
   tips=["이키즈 비치 하트 바위는 썰물 때 잘 보이니 물때를 미리 봐요.",
         "이케마섬 후나쿠스·이키즈 해변은 시설과 감시원이 없어 물과 수건을 챙겨요."],
   src=[_MG_SPOT, _OTS_IKEMA],
   checked="2026-11-29", photo=None),
}

PLACES = {}
STAYS = []
