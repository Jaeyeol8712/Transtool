# 매일 콘텐츠 작성 브리프 (2026-12-02, 어제 형식은 daily_1130)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-12-02, 못 쓴 것·확인 못 한 숫자 메모.

## 형식 예시 (11-30 완성본, 그대로 따라 한다)
- 새 국내 지역(ARTICLES·SPOTS·PLACES·STAYS·META): scripts/daily_1130/cheongju.py, scripts/daily_1130/paju.py (META·PLACES·STAYS 형식은 이 둘)
- 새 해외 지역(CITY_LINES·SPOTS·ARTICLES): scripts/daily_1130/sendai.py, scripts/daily_1130/manila.py (CITY_LINES+SPOTS(+GUIDE) 조합) (형식 설명: scripts/klink/tools/overseas_data.py 맨 위)
- 기존 지역 글(ARTICLES만): scripts/daily_1130/dom.py, scripts/daily_1130/ov.py
- 가이드(GUIDE dict): scripts/daily_1130/nagoya_guide.py (GUIDE), scripts/daily_1130/manila.py (GUIDE)
- 계산기: scripts/calc_1130.py + src/tools/andong_trip_budget_calculator.html, src/tools/sogeumsan_ticket_family_calculator.html, src/tools/myr_kualalumpur_budget_calculator.html (그리고 calc_1129)
- 페이지 생성 방식 참고: scripts/daily_1202/__init__.py

```python
ARTICLES = [ dict(kind="trip"|"season", slug=..., region=..., places=[K링크 장소 id, ...], kw=("키워드", 검색수), name=짧은 이름,
             title=..., desc=..., intro=..., first="먼저 알아둘 것: ...", cards=[(h2, html), ...3~5개], table=([머리], [[...],...]),
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.12.02)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-12-02", photo=None) }
PLACES = {}   # 새 국내 지역 담당만
STAYS = []    # 새 국내 지역 담당만
```

## 글 구성 (대표 확정 시안, 바꾸지 않음)
제목+한 줄 소개(intro) → 먼저 알아둘 것(first, 결론 2~3문장) → 카드 3~5개(h2 짧게, 조건은 괄호) → 정리 표 1개(첫 열 짧은 이름, 칸 한두 줄) → 노란 실전 팁(tip 1~2문장) → 자주 묻는 질문 5개 → 근거 자료. 요약형(휴대폰 한 화면 반~두 화면), 해요체, 짧은 문장. 이모지·색 표현 금지. '비슷한 글' 목록 넣지 않음.
- title: 지정 키워드를 맨 앞에. 띄어쓰기는 자연스럽게("대전맛집" → "대전 맛집"). 사이트 기존 글 제목과 겹치지 않게(`grep -o '<title>[^<]*' /home/claude/transtool/*<지역>*.html` 로 확인).
- desc: 120자 안팎 '~정리했습니다.', 기존 글 설명과 다르게. intro: 한 문장, 핵심어 <b>굵게</b>.
- 카드 HTML은 <p>·<ul><li>·<ol><li>·<b>·<a href="/...">만. 사이트 내부 링크는 실제 있는 파일만(ls로 확인). 같은 지역 기존 글(travel-<지역>.html 등)에 1~2번 링크.
- 해외 지역 글도 kind="trip" (맛집 글이라도 slug travel-<지역>-food), 국내 먹거리 글만 kind="season"(slug season-<영문>).

## K링크 연결 (중요)
- places 에 이 글이 다루는 K링크 장소 id. **그 장소의 K링크 이름(아래 배정표에 적음)을 본문에 정확히 그대로 3번 이상**(제목에 들어가면 더 좋음).

## 사실 확인
- 공식 출처만: 지자체·한국관광공사(visitkorea.or.kr, korean.visitkorea.or.kr, ktriptips.com)·시설 공식 사이트·국가유산청·국립공원공단·코레일·현지 관광청(JNTO·홍콩관광청 discoverhongkong.com·베트남 관광청)·시설 공식·공항 공식. 블로그·여행사 후기 금지(언론은 공식 발표 인용일 때 보조).
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.12.02)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-12-02", photo=None.

## 새 국내 지역 담당만: PLACES·STAYS·META
- PLACES = { id: dict(ko=("이름","한 줄 설명 20자 안팎"), en=("Name","one-line"), zh=("名称","说明"), ja=("名前","説明"), lat=, lng=, o=[여는 시각, 닫는 시각](24시간제 소수, 상시 [0,24]), cost=성인 요금(원, 무료 0), closed=[쉬는 요일 0=일~6=토], best="am"|"day"|"eve"|"night"|"any", meal=None|"any", h=머무는 시간, cat="palace"|"nature"|"food"|"shop"|"night"|"fun"|"cafe", st="도로명 주소") }
- 좌표는 공식 주소/시설 기준 소수 4자리. id는 지정 접두어.
- STAYS = [ (id, lat, lng, ["ko 권역 이름","zh","en","ja"], ["ko 한 줄 설명","zh","en","ja"]) ] 2곳 (숙소 권역: 역·터미널 주변 등, 상호 아님).
- META = daejeon.py 의 META 와 같은 키(center, fromSeoul, main, rail, stays, zones, tag, kostat_code). zones 는 PLACES 를 3~4 권역으로.
- 장소 이름은 흔한 낱말 하나(시장·해변·케이블카·전망대)만으로 짓지 말고 지역명이나 고유한 부분을 포함.
## 새 해외 지역 담당만: CITY_LINES·SPOTS
- miyakojima.py 의 CITY_LINES 형식(C·A·S 2개·Z·P 6~8개). SPOTS 는 P 의 모든 id.

## 끝나면
`python3 -c "import ast;ast.parse(open('파일').read())"` 통과 확인. 마지막 답변 3~8줄: 쓴 글/장소 수·제목, 못 쓴 것과 이유, 확인이 애매한 숫자.


## 2026-12-02 배정 (총괄)
모든 파일은 scripts/daily_1202/ 안(계산기만 scripts/calc_1202.py + src/tools). 기존 글 제목과 겹치지 않게 title 확인(예: 기존 travel-suncheon.html '순천 여행 코스', travel-suwon.html '수원 여행 코스', season-suwon-tongdak-street.html 등).
| 파일 | 담당 | 내용 |
|---|---|---|
| suncheon.py | 새 국내 순천 (id suncheon, 접두어 sc_) | PLACES 6~8(순천만국가정원·순천만습지·낙안읍성·드라마촬영장·선암사·송광사·순천 웃장/아랫장 등 공식 확인되는 곳)·STAYS 2·META(KOSTAT 순천시 코드 35010 추정, 메모)·SPOTS + 글 1: season-suncheon-food (kind season, kw 순천맛집 55,370; 순천국밥 2,650·순천낙안읍성맛집 1,590 — 순천 먹거리(꼬막정식·국밥·웃장 국밥거리 등 공식 확인되는 것만), K링크 장소는 sc_ 시장·낙안읍성 등). 기존 travel-suncheon.html 로 1~2번 링크 |
| suwon.py | 새 국내 수원 (id suwon, 접두어 sw_) | PLACES 6~8(수원화성·화성행궁·행궁동·수원 통닭거리·팔달문시장·수원 월화원/광교호수공원 등)·STAYS 2·META(KOSTAT 수원시 31010·31011~31014 계열 확인 못 하면 메모)·SPOTS + 글 1: season-suwon-food (kind season, kw 수원맛집 57,680; 수원갈비 7,430·수원통닭거리 7,160·행궁동 31,910 — 수원 먹거리. 기존 season-suwon-tongdak-street.html 과 겹치지 않게 갈비·통닭·시장·행궁동을 먹거리 단위로 묶고, 그 글·travel-suwon.html 로 링크) |
| yufuin.py + yufuin_guide.py | 새 해외 유후인 (id yufuin, 일본 jp, 접두어 yf_) | CITY_LINES(공항 FUK 후쿠오카 또는 OIT 오이타 중 접근 현실적인 쪽을 A로, 숙소 권역 S 2·구역 Z·장소 P 6~8: 긴린코·유노츠보 거리·유후인 역·유후다케 전망 등 공식 확인되는 곳)·SPOTS(P 전부) + 글 1: travel-yufuin-attractions (kind trip, kw 유후인 34,880; 유후인온천 3,910·긴린코 250·유노츠보거리 960 — 당일치기·1박 중심 볼거리 시간·요금) + 가이드 1: GUIDE slug "yufuin-from-fukuoka" (kw 유후인 34,880 / 유후인노모리 3,200·유후인버스 1,190·유후인가는법 1,120 — 후쿠오카 공항·하카타에서 유후인노모리 열차·고속버스(유후인 버스 센터) 요금·시간·예약, 기존 guide-visit-japan-web.html·travel-fukuoka.html·travel-beppu.html 링크. 규슈 레일패스·JR 요금은 공식(JR규슈·JR 큐슈 고속버스)으로만) |
| samui.py | 새 해외 코사무이 (id samui, 태국 th, 접두어 sm_) | CITY_LINES(공항 USM 사무이공항, 숙소 권역 S 2·구역 Z·P 6~8: 빅붓·나무앙 폭포·핫차웽·라마이 해변·피셔맨 빌리지(보풋)·앙통 국립해양공원 등 공식 확인되는 곳)·SPOTS + 글 1: travel-samui-attractions (kind trip, kw 코사무이 8,740; 코사무이여행 400 — 주요 명소 시간·요금·섬 안 이동(송태우·택시) 주의. 한국발은 방콕 경유라는 점은 공식 확인 가능할 때만) |
| dom.py | 기존 국내 | travel-wonju-museumsan (kind trip, region wonju, kw 뮤지엄산 60,840; wj_museumsan '원주 뮤지엄 산'·wj_sogeumsan '원주 소금산 그랜드밸리' — 입장료·예약·휴관·관람 동선·시간. 기존 travel-wonju-attractions.html 과 겹치지 않게 뮤지엄 산 하나를 깊이), travel-namhae-german-village (kind trip, region namhae, kw 남해독일마을 20,980; nh_german '남해 독일마을'·nh_garden '남해 원예예술촌'·nh_sangju '남해 상주은모래비치' — 독일마을·원예예술촌·상주 묶음, 기존 travel-namhae-boriam.html 링크), season-gunsan-isungdang (kind season, region gunsan, kw 군산이성당 44,120; 이성당 29,060 — gs_chowon '초원사진관'·gs_museum '군산근대역사박물관'·gs_market '군산공설시장' 가운데 어울리는 것을 places 로. 이성당 공식(군산시·관광공사) 근거가 있는 정보만, 기존 season-gunsan-food.html 링크) |
| ov.py | 기존 해외 | travel-phuquoc-attractions (kind trip, region phuquoc, kw 푸꾸옥가볼만한곳 3,730; pq_vin '빈원더스·사파리'·pq_cable '혼텀 케이블카'·pq_sunset '선셋타운'·pq_sao '사오 해변'·pq_night '즈엉동 야시장'; 기존 travel-phuquoc.html·vietnam_dong_phuquoc_budget_calculator.html 링크), travel-shanghai-attractions (kind trip, region shanghai, kw 상하이가볼만한곳 6,390; sh_bund '와이탄'·sh_yuyuan '예원·위위안 상가'·sh_nanjing '난징루'·sh_zhujiajie 아님 sh_zhujiajiao '주자자오 수향'; 기존 travel-shanghai.html·travel-shanghai-oriental-pearl.html 링크, 운영 시간·요금·입장), travel-shanghai-food (kind trip, region shanghai, kw 상하이맛집 9,920; sh_yuyuan·sh_nanjing·sh_zhujiajiao 중 어울리는 곳 — 샤오룽바오·셩젠만터우·상하이 음식 먹거리 단위, 가게 이름은 공식 출처 있을 때만) |
| guam_guide.py | 기존 해외 가이드 | GUIDE slug "guam-rental-car" (kw 괌렌트카 10,010; 괌 렌터카 — 국제운전면허·한국 면허 인정 조건·보험·연료·주차·운전 규칙. 괌 정부·괌관광청(guamvisitorsbureau.com)·괌 경찰·렌터카사 공식 등 공식 확인만. gm_beach '투몬 비치'·gm_shop '투몬 쇼핑몰'·gm_lovers '사랑의 절벽'·gm_inarajan '이나라한 자연 풀' 이름을 본문에 3번 이상. 기존 guide-international-driving-permit.html·travel-guam.html 링크) |
| ../calc_1202.py + src/tools 3 | 계산기 | gapyeong_ticket_combo_calculator (가평 쁘띠프랑스·아침고요수목원 입장료 인원별 합계 + 교통·식비, kw 가평아침고요수목원 14,410·쁘띠프랑스 13,750; K링크 gp_petitefrance '쁘띠프랑스'·gp_morningcalm '아침고요수목원'), chuncheon_skywalk_cable_ticket_calculator (춘천 소양강 스카이워크·삼악산 호수케이블카 요금 인원별 합계, kw 소양강스카이워크 4,660; cc_skywalk '소양강 스카이워크'·cc_samak_cable '삼악산 호수케이블카'), sgd_singapore_budget_calculator (싱가포르 환율 계산기 — 1SGD 원화 환산 + 마리나베이샌즈·가든스 바이 더 베이 입장·MRT·숙박·식비 합계, kw 싱가포르환율 84,500; sg_gardens '가든스 바이 더 베이'·sg_mbs '마리나베이샌즈'). 환율은 한국수출입은행 등 공식 고시 값(기준일), 요금은 공식. 예시 값은 widget JS를 node로 돌려 손 계산과 일치 확인 |
