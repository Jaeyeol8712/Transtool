# 매일 콘텐츠 작성 브리프 (2026-11-30)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-11-30, 못 쓴 것·확인 못 한 숫자 메모.

## 형식 예시 (어제 완성본, 그대로 따라 한다)
- 새 국내 지역(ARTICLES·SPOTS·PLACES·STAYS·META): scripts/daily_1129/daejeon.py, scripts/daily_1129/wonju.py (그리고 scripts/daily_1128/andong.py)
- 새 해외 지역(CITY_LINES·SPOTS·ARTICLES): scripts/daily_1129/miyakojima.py (그리고 scripts/daily_1129/zhangjiajie.py — CITY_LINES+GUIDE 조합) (형식 설명: scripts/klink/tools/overseas_data.py 맨 위)
- 기존 지역 글(ARTICLES만): scripts/daily_1129/dom.py, scripts/daily_1129/ov.py
- 가이드(GUIDE dict): scripts/daily_1129/hanoi_guide.py (GUIDE), scripts/daily_1129/zhangjiajie.py (GUIDE)
- 계산기: scripts/calc_1129.py + src/tools/namhae_trip_budget_calculator.html, src/tools/nami_island_ticket_family_calculator.html, src/tools/hkd_hongkong_budget_calculator.html (그리고 calc_1128)
- 페이지 생성 방식 참고: scripts/daily_1129/__init__.py

```python
ARTICLES = [ dict(kind="trip"|"season", slug=..., region=..., places=[K링크 장소 id, ...], kw=("키워드", 검색수), name=짧은 이름,
             title=..., desc=..., intro=..., first="먼저 알아둘 것: ...", cards=[(h2, html), ...3~5개], table=([머리], [[...],...]),
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.11.30)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-11-30", photo=None) }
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
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.11.30)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-11-30", photo=None.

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


## 2026-11-30 배정 (총괄)
| 파일 | 담당 | 내용 |
|---|---|---|
| cheongju.py | 새 국내 청주 (cj_) | PLACES 6~8(청남대·상당산성·수암골·국립현대미술관 청주·청주 성안길·문의문화재단지 등 공식 확인되는 곳)·STAYS 2·META(KOSTAT 2013 청주시 코드: 상당구·흥덕구 + 청원군 — kostat_code 에 메모로 남김)·SPOTS + 글 2: travel-cheongju-attractions (kw 청주가볼만한곳 46,800; 청남대 69,750·상당산성 3,450·수암골 2,090), season-cheongju-food (kw 청주맛집 79,500; 육거리종합시장·서문시장 삼겹살거리 등 공식 확인되는 것만) |
| paju.py | 새 국내 파주 (pj_) | PLACES 6~8(임진각 평화누리·마장호수 출렁다리·감악산 출렁다리·헤이리 예술마을·파주출판도시·DMZ 등 공식 확인되는 곳)·STAYS 2·META(KOSTAT 파주시 31200 추정, 메모)·SPOTS + 글 1: travel-paju-attractions (kw 파주가볼만한곳 46,400; 마장호수 15,830·임진각 11,060·감악산출렁다리 6,530·헤이리마을 3,160) |
| sendai.py | 새 해외 센다이 (sd_, 일본 jp) | CITY_LINES(공항 SDJ)·SPOTS + 글 1: travel-sendai-attractions (kw 센다이 14,430; 센다이여행 5,130·규탄 2,650·마쓰시마 410 — 즈이호덴·센다이성터(아오바성)·마쓰시마·조젠지 거리 등) |
| manila.py | 새 해외 마닐라 (ml_, 필리핀 ph) | CITY_LINES(공항 MNL)·SPOTS + GUIDE 1: slug "manila-airport-to-city" (kw 마닐라 13,130; 마닐라여행 3,930·인트라무로스 4,300·마닐라공항 1,590 — NAIA 터미널별 그랩·택시·공항버스, 인트라무로스·마카티·BGC 가는 법, eTravel은 guide-philippines-etravel.html 링크) |
| dom.py | 기존 국내 | travel-daejeon-jangtaesan (kw 장태산자연휴양림 70,640; dj_jangtae '대전 장태산자연휴양림' — 스카이웨이·출렁다리·숲속어드벤처, 유성온천 족욕(dj_footbath '유성온천 족욕체험장') 묶기), travel-pohang-spacewalk (kw 포항스페이스워크 17,140; ph_spacewalk '스페이스워크'·ph_yeongildae '영일대해수욕장' 11,400 — 기존 travel-pohang-attractions 와 겹치지 않게 운영 시간·휴무·기상 통제·야경 동선 중심), season-wonju-food (kw 원주맛집 68,770; wj_market '원주 중앙시장' 7,660 — 원주 먹거리·중앙시장·미로예술시장·자유시장 등 공식 확인되는 것만) |
| ov.py | 기존 해외 | travel-hochiminh-attractions (kw 호치민여행 12,880; hc_benthanh '벤탄 시장'·hc_post '중앙우체국'·hc_palace '통일궁'·hc_buivien '부이비엔 거리' — 구찌 터널은 기존 travel-hochiminh-cu-chi 링크만), travel-guam-food (kw 괌맛집 4,710; gm_chamorro '차모로 빌리지 야시장'·gm_shop '투몬 쇼핑몰' — 차모로 음식 레드라이스·켈라구엔·BBQ, 팁 문화는 guam_price_tip_calculator.html 링크), travel-bangkok-food (kw 방콕맛집 2,600; bk_chatuchak '짜뚜짝 주말시장'·bk_khaosan '카오산 로드' — 팟타이·똠얌꿍·카오만까이·망고 찰밥, 야시장·푸드코트) |
| nagoya_guide.py | 기존 해외 | GUIDE slug "nagoya-airport-to-city" (kw 나고야공항 7,150; 주부국제공항 센트레아→나고야역 메이테쓰 뮤스카이·특급 요금·시간, 리무진 버스, 사카에·나고야성 가는 법. ng_sakae '사카에'·ng_castle '나고야성'·ng_osu '오스 상점가' 이름을 본문에 3번 이상) |
| ../calc_1130.py + src/tools 3 | 계산기 | andong_trip_budget_calculator (kw 안동여행 6,410; 청량리~안동 KTX-이음·하회마을·월영교·숙박·식비), sogeumsan_ticket_family_calculator (kw 소금산출렁다리 19,980; 원주 소금산 그랜드밸리 출렁다리·울렁다리·스카이타워 등 가족 인원별 요금 합계), myr_kualalumpur_budget_calculator (kw 말레이시아환율 66,100·링깃환율 29,620; 링깃 원화 환산 + KLIA 익스프레스·숙박·식비 합계) |
