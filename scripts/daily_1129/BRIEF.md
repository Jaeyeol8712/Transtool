# 매일 콘텐츠 작성 브리프 (2026-11-29)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-11-29, 못 쓴 것·확인 못 한 숫자 메모.

## 형식 예시 (어제 완성본, 그대로 따라 한다)
- 새 국내 지역(ARTICLES·SPOTS·PLACES·STAYS·META): scripts/daily_1128/andong.py, scripts/daily_1128/namhae.py
- 새 해외 지역(CITY_LINES·SPOTS·ARTICLES): scripts/daily_1128/kumamoto.py, scripts/daily_1128/yokohama.py (형식 설명: scripts/klink/tools/overseas_data.py 맨 위)
- 기존 지역 글(ARTICLES만): scripts/daily_1128/dom.py, scripts/daily_1128/ov.py
- 가이드(GUIDE dict): scripts/daily_1128/yokohama.py (GUIDE), scripts/daily_1128/sapporo_guide.py (GUIDE)
- 계산기: scripts/calc_1128.py + src/tools/mokpo_trip_budget_calculator.html, src/tools/okinawa_rentcar_cost_calculator.html, src/tools/eworld_ticket_family_calculator.html
- 페이지 생성 방식 참고: scripts/daily_1128/__init__.py

```python
ARTICLES = [ dict(kind="trip"|"season", slug=..., region=..., places=[K링크 장소 id, ...], kw=("키워드", 검색수), name=짧은 이름,
             title=..., desc=..., intro=..., first="먼저 알아둘 것: ...", cards=[(h2, html), ...3~5개], table=([머리], [[...],...]),
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.11.29)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-11-29", photo=None) }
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
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.11.29)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-11-29", photo=None.

## 새 국내 지역 담당만: PLACES·STAYS·META
- PLACES = { id: dict(ko=("이름","한 줄 설명 20자 안팎"), en=("Name","one-line"), zh=("名称","说明"), ja=("名前","説明"), lat=, lng=, o=[여는 시각, 닫는 시각](24시간제 소수, 상시 [0,24]), cost=성인 요금(원, 무료 0), closed=[쉬는 요일 0=일~6=토], best="am"|"day"|"eve"|"night"|"any", meal=None|"any", h=머무는 시간, cat="palace"|"nature"|"food"|"shop"|"night"|"fun"|"cafe", st="도로명 주소") }
- 좌표는 공식 주소/시설 기준 소수 4자리. id는 지정 접두어.
- STAYS = [ (id, lat, lng, ["ko 권역 이름","zh","en","ja"], ["ko 한 줄 설명","zh","en","ja"]) ] 2곳 (숙소 권역: 역·터미널 주변 등, 상호 아님).
- META = andong.py 의 META 와 같은 키(center, fromSeoul, main, rail, stays, zones, tag, kostat_code). zones 는 PLACES 를 3~4 권역으로.
- 장소 이름은 흔한 낱말 하나(시장·해변·케이블카·전망대)만으로 짓지 말고 지역명이나 고유한 부분을 포함.
## 새 해외 지역 담당만: CITY_LINES·SPOTS
- kumamoto.py 의 CITY_LINES 형식(C·A·S 2개·Z·P 6~8개). SPOTS 는 P 의 모든 id.

## 끝나면
`python3 -c "import ast;ast.parse(open('파일').read())"` 통과 확인. 마지막 답변 3~8줄: 쓴 글/장소 수·제목, 못 쓴 것과 이유, 확인이 애매한 숫자.

## 2026-11-29 배정 (총괄)
| 파일 | 담당 | 내용 |
|---|---|---|
| daejeon.py | 새 국내 대전 (dj_) | PLACES 7~8·STAYS 2·META(kostat_code="25", 대전 5개 구 전체)·SPOTS + 글 2: travel-daejeon-attractions (kw 대전가볼만한곳 77,350), season-daejeon-food (kw 대전맛집 128,600) |
| wonju.py | 새 국내 원주 (wj_) | PLACES 6~8·STAYS 2·META(kostat_code="32020")·SPOTS + 글 1: travel-wonju-attractions (kw 원주가볼만한곳 50,810, 뮤지엄 산 66,900·소금산 출렁다리 19,980 포함) |
| miyakojima.py | 새 해외 미야코지마 (mk_) | CITY_LINES·SPOTS + 글 1: travel-miyakojima-attractions (kw 미야코지마 69,000) |
| zhangjiajie.py | 새 해외 장가계 (zj_, 중국 cn) | CITY_LINES·SPOTS + GUIDE 1: slug "zhangjiajie-weather-prep" (kw 장가계날씨 61,100; 월별 날씨·준비물, 무비자, 인천 직항, 입장권 체계) |
| dom.py | 기존 국내 | travel-namhae-boriam (kw 남해보리암 33,350; 장소 nh_boriam '남해 금산 보리암', nh_sangju '남해 상주은모래비치', nh_garden '남해 원예예술촌'), season-jeju-heukdwaeji (kw 제주흑돼지 16,140; jj_pork '제주 흑돼지 거리'), season-eonyang-bulgogi (kw 언양불고기 19,750; ul_eonyang_bulgogi '언양불고기 특구') |
| ov.py | 기존 해외 | travel-nhatrang-hopping (kw 나트랑호핑투어 16,900; nt_hopping '호핑투어(혼문섬)'·'혼문섬', nt_ponagar '포나가르 탑', nt_mud '머드 온천(탑바)'), travel-tokyo-kamakura (kw 가마쿠라 10,350; tk_kamakura '가마쿠라 대불'), travel-hongkong-food (kw 홍콩맛집 8,370; hk_mongkok '몽콕 야시장') |
| hanoi_guide.py | 기존 해외 | GUIDE slug "hanoi-airport-to-city" (kw 하노이공항 2,550; 노이바이 공항→시내 86번 버스·택시·그랩, hn_hoankiem '호안끼엠 호수'·hn_36 '36거리' 이름을 본문에 3번 이상) |
| ../calc_1129.py + src/tools 3 | 계산기 | nami_island_ticket_family_calculator (kw 남이섬입장권 31,180), namhae_trip_budget_calculator (kw 남해여행 6,130), hkd_hongkong_budget_calculator (kw 홍콩달러 87,700) |
