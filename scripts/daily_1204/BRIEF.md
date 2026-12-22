# 매일 콘텐츠 작성 브리프 (2026-12-04, 형식은 daily_1203)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-12-04, 못 쓴 것·확인 못 한 숫자 메모.

## 형식 예시 (12-02 완성본, 그대로 따라 한다)
- 새 국내 지역(ARTICLES·SPOTS·PLACES·STAYS·META): scripts/daily_1203/jecheon.py, pocheon.py
- 새 해외 지역(CITY_LINES·SPOTS·ARTICLES): scripts/daily_1203/beijing.py, sapa.py (형식 설명: scripts/klink/tools/overseas_data.py 맨 위)
- 기존 지역 글(ARTICLES만): scripts/daily_1203/dom.py, ov.py
- 가이드(GUIDE dict): scripts/daily_1203/kanazawa_guide.py
- 계산기: scripts/calc_1203.py + src/tools/php_manila_budget_calculator.html
- 페이지 생성 방식 참고: scripts/daily_1203/__init__.py

```python
ARTICLES = [ dict(kind="trip"|"season", slug=..., region=..., places=[K링크 장소 id, ...], kw=("키워드", 검색수), name=짧은 이름,
             title=..., desc=..., intro=..., first="먼저 알아둘 것: ...", cards=[(h2, html), ...3~5개], table=([머리], [[...],...]),
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.12.04)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-12-04", photo=None) }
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
- WebFetch·WebSearch로 열리지 않는 페이지를 curl·wget·파이썬 등 다른 방법으로 받지 않는다. 못 연 것은 그대로 두고 보고한다.
- 공식 출처만: 지자체·한국관광공사(visitkorea.or.kr, korean.visitkorea.or.kr, ktriptips.com)·시설 공식 사이트·국가유산청·국립공원공단·코레일·현지 관광청(JNTO·홍콩관광청 discoverhongkong.com·베트남 관광청)·시설 공식·공항 공식. 블로그·여행사 후기 금지(언론은 공식 발표 인용일 때 보조).
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.12.04)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-12-04", photo=None.

## 새 국내 지역 담당만: PLACES·STAYS·META
- PLACES = { id: dict(ko=("이름","한 줄 설명 20자 안팎"), en=("Name","one-line"), zh=("名称","说明"), ja=("名前","説明"), lat=, lng=, o=[여는 시각, 닫는 시각](24시간제 소수, 상시 [0,24]), cost=성인 요금(원, 무료 0), closed=[쉬는 요일 0=일~6=토], best="am"|"day"|"eve"|"night"|"any", meal=None|"any", h=머무는 시간, cat="palace"|"nature"|"food"|"shop"|"night"|"fun"|"cafe", st="도로명 주소") }
- 좌표는 공식 주소/시설 기준 소수 4자리. id는 지정 접두어.
- STAYS = [ (id, lat, lng, ["ko 권역 이름","zh","en","ja"], ["ko 한 줄 설명","zh","en","ja"]) ] 2곳 (숙소 권역: 역·터미널 주변 등, 상호 아님).
- META = daily_1203/jecheon.py 의 META 와 같은 키(center, fromSeoul, main, rail, stays, zones, tag, kostat_code). zones 는 PLACES 를 3~4 권역으로.
- 장소 이름은 흔한 낱말 하나(시장·해변·케이블카·전망대)만으로 짓지 말고 지역명이나 고유한 부분을 포함.
## 새 해외 지역 담당만: CITY_LINES·SPOTS
- daily_1203/beijing.py 의 CITY_LINES 형식(C·A·S 2개·Z·P 6~8개). SPOTS 는 P 의 모든 id.

## 끝나면
`python3 -c "import ast;ast.parse(open('파일').read())"` 통과 확인. 마지막 답변 3~8줄: 쓴 글/장소 수·제목, 못 쓴 것과 이유, 확인이 애매한 숫자.



## 12-04 추가 품질 기준 (대표 12-03: 양보다 질, 하루 글 5개)
- 글마다 공식 출처 3개 이상, 정리 표 1개 이상, 그 지역만의 구체 정보(이동 시간·요금·운영 시간·기준일)를 넣는다. 다른 지역 글에 이름만 바꿔 넣을 수 있는 일반론 문단 금지.
- 근거가 부족하면 억지로 채우지 말고 보고한다.
- 사진은 총괄이 따로 붙인다(넣지 않는다).
- 배정표 밖 파일·git·빌드는 건드리지 않는다.

## 2026-12-04 배정 (총괄) — 파일은 scripts/daily_1204/ 안
| 파일 | 내용 |
|---|---|
| buyeo.py | 새 국내 부여 (region id buyeo, 장소 접두어 by_). PLACES 6~8 (이 id를 그대로 쓴다: by_land 백제문화단지, by_busosan 부소산성, by_jeongnimsa 정림사지, by_gungnamji 궁남지, by_museum 국립부여박물관, by_tombs 부여 왕릉원, + 공식 확인되면 1~2곳 더)·STAYS 2·META(kostat_code 44760)·SPOTS + ARTICLES 1: kind trip, slug travel-buyeo-baekje-land, kw 백제문화단지 21,960 (부여가볼만한곳 32,990). 백제문화단지 한 곳을 깊이: 요금·계절별 시간·휴무·야간 개장·관람 동선·소요 시간·부여 시내에서 가는 법·주차. 기존 travel-buyeo.html(부여 여행 코스)과 겹치지 않게, 그 글에 링크 |
| takayama.py | 새 해외 다카야마·시라카와고 (region id takayama, 일본 jp, 접두어 tky_). CITY_LINES(공항: 나고야 NGO 또는 도야마 TOY, S 2, Z, P 6~8; id를 그대로: tky_ogimachi 시라카와고 합장촌, tky_viewpoint 오기마치성터 전망대, tky_sanmachi 산마치 옛 거리, tky_jinya 다카야마 진야, tky_morningmarket 미야가와 아침시장, tky_hidanosato 히다 민속촌, + 와다가 등)·SPOTS + ARTICLES 1: kind trip, slug travel-takayama-shirakawago, kw 시라카와고 25,180 (다카야마 6,810, 시라카와고라이트업 1,990). 시라카와고 가는 법(다카야마·나고야에서 노히버스 시간·요금·예약), 합장가옥 관람 요금, 2027년 겨울 라이트업 일정·예약 방식(시라카와고 관광협회 공식), 겨울 주의. 제목은 '시라카와고'로 시작 |
| existing.py | 기존 지역 2개. ① ARTICLES 1: kind trip, region yufuin, slug travel-yufuin-food, kw 유후인맛집 11,610, 제목 '유후인 맛집'으로 시작. 유후인·오이타 향토 먹거리(유후인 관광협회·오이타현 관광 공식 확인분만), 거리·역 주변 동선, 가게 영업 특성은 공식 확인분만. places 는 K링크 yf_ 장소(scripts/klink/tools/overseas_data.py 의 yufuin 줄 참고). 기존 travel-yufuin-attractions.html·guide-yufuin-from-fukuoka.html 링크. ② GUIDE dict slug "miyakojima-rental-car" (형식 daily_1203/kanazawa_guide.py), kw 미야코지마렌트카 2,570. 미야코지마 렌트카: 국제운전면허(제네바 협약)·공항(미야코/시모지시마)에서 렌터카 수령, 섬 운전 규칙(속도·음주·주차), 이라부 대교 등 거리·소요, 공식 요금이 있는 것만. 기존 guide-international-driving-permit.html·travel-miyakojima-attractions.html·guide-guam-rental-car.html 과 내용 겹치지 않게(면허 일반론은 링크로). 장소 이름은 mk_ 또는 miyakojima 장소의 K링크 이름 3번 이상 |
| ../calc_1204.py + src/tools/cny_beijing_budget_calculator.html | 계산기 slug cny_beijing_budget_calculator, 제목 '위안화 환율 계산기'로 시작(위안화환율 246,500). 위안 → 원 환산 + 베이징 여행 경비(자금성·천단·팔달령 장성 입장, 교통, 숙박, 식비, 카드 수수료). 장소 K링크 bj_forbidden '자금성', bj_tiantan '천단공원', bj_badaling '만리장성 팔달령'. 요금은 scripts/daily_1203/beijing.py 확인값을 인용(확인일 표기)하되 가능하면 오늘 재확인. 환율은 공식/은행 고시값과 기준일(못 열면 출처를 분명히). 겨울(11~3월) 요금 기준. 기존 exchange_rate_calculator.html 링크. 예시 값(value 속성)은 위젯 JS를 node로 돌려 손 계산과 일치 확인 |
