# K링크 소스

`/klink/index.html`은 이 폴더의 소스를 한 파일로 묶은 결과물입니다.

- `src/` 화면·일정 엔진 코드, `build/places.json` 장소 데이터, `build/geo.json` 지도 경계 데이터
- 묶기: `python3 scripts/klink/tools/build.py scripts/klink klink/index.html klink/around.json`
- `klink/around.json`은 `scripts/build.py`가 사이트를 빌드할 때 만듭니다(여행 가이드·맛집 기록 연결 데이터).
  새 여행 가이드(`travel-<지역>.html`)나 맛집 지역이 생기면 사이트 빌드만 다시 하면 K링크에 이어집니다.
- K링크에 새 지역을 넣을 때는 `scripts/build.py`의 `KLINK_REGIONS`에도 같은 id를 추가합니다.

## 해외 도시 (2026-11-12 추가)

- 원본: `tools/overseas_data.py` — 어라운드툴 해외 여행 가이드(`travel-<id>.html`)의 '지역별 볼거리'에 나온 곳만 넣는다.
  새 해외 가이드를 올리면 같은 id로 도시를 추가한다(공항 A, 숙소 권역 S, 구역 Z, 장소 P).
- 빌드: `python3 scripts/klink/tools/build_overseas.py <earth-lands-250m map.geo.json> [--keep-world]`
  - 땅 경계: `npm i @geo-maps/earth-lands-250m` 의 `map.geo.json` (OpenStreetMap · ODbL, 화면에 출처 표기)
  - `--keep-world`: 해외 전체 지도는 그대로 두고 도시 지도만 다시 만든다(전체 지도는 6~7분 걸림)
  - 장소 문구만 바꿨다면 경계 파일 없이 돌려도 된다(places·overseas·regions만 갱신)
  - '바다 위로 보이는 좌표'가 나오면 섬·바다 투어처럼 원래 바다인 곳인지 확인한다
- 결과: `build/places.json`(해외 장소 추가), `build/overseas.json`(지역·공항·숙소), `build/regions.json`(사이트 빌드가 읽어 홈·여행 글의 K링크 연결에 씀), `build/geo.json`
- 해외 장소는 `est: 1` — 운영 시간·요금은 일정 계산용 기본값이라 화면에 '현지 확인'으로 보이고 비용 합계에 넣지 않는다.
- 해외 3D 거리는 준비 중(구역을 눌러도 2D 지도). 해외 '예약' 탭은 '준비' 탭(어라운드툴 계산기·가이드)으로 바뀐다.
- 그다음 사이트 빌드(`python3 scripts/build.py`) → K링크 묶기(위 명령) 순서로 돌린다.

## 명소 안내 (2026-11-12 추가)

- K링크에서 장소를 누르면 나오는 정보는 어라운드툴 콘텐츠에서 온다.
  - `scripts/spots_data.py`의 `SPOTS`: 어라운드툴이 공식 안내로 확인해 쓴 명소 안내(요약·운영 시간·요금·볼거리·팁·출처·확인일·사진). 같은 내용이 그 지역 여행 가이드의 '명소 안내' 카드(`travel-<지역>.html#spot-<id>`)로도 실린다.
  - 여행 가이드의 권역 표·일정·이동 표·FAQ에서 그 장소가 나오는 줄은 사이트 빌드가 자동으로 뽑는다(`build.py` `guide_for`).
  - 둘 다 `klink/around.json`의 `spots`로 나가고 K링크 상세 화면이 읽는다. 안내가 아직 없는 곳은 '명소 안내 준비 중'으로 보인다.
- 아직 안내가 없는 장소 목록: `build/spots_todo.json`(사이트 빌드가 갱신). 새 안내는 이 목록에서 고른다.
- 사진: `scripts/photo_queries.json`에 `k-<지역>-<이름>` 검색어 추가 → 푸시하면 후보 모음이 `photo-candidates` 브랜치에 올라옴 → 보고 골라 `scripts/photos.json`에 적고 푸시 → `assets/photos/`에 저장됨 → `SPOTS[...]["photo"]`에 이름.
- 가이드에서 장소 이름으로 못 찾는 곳은 `spots_data.py`의 `ALIASES`에 다른 이름을 넣는다.
- 여행 가이드 URL로 바로 열기: `/klink/#<장소 id>` (예: `/klink/#gj_bulguksa`).

## AI 맞춤 코스 · MBTI 여행 성향 (2026-12-18 추가)

- 코드는 `src/mbti.js` 한 파일에 모았다. 기존 화면에 붙인 곳(고칠 때 같이 확인):
  - `ui_shell.js` `regionHero()` — '추천 코스 바로 담기' 아래 `aiCourseBtn(r)`
  - `ui_shell.js` `panelMap0()` — 성향 순 정렬(`mbtiOn`, `mbtiW`), 제목 'ENTP 떠몽이 추천 장소'
  - `ui_views.js` 일정 요약 줄(`S.course.ai`)·장소 줄 아래 이유(`S.aiWhy`), `loadMbtiPlan()`
  - `v2.js` 위쪽 칩 `mbtiChip()`, `main.js` `#mbti:` 주소 처리
- 서버: `workers/api` `POST /ai/course`(코스 고르기), `POST /ai/mong`(지금 안 씀). Cloudflare Workers AI 무료 한도, 실패하면 K링크가 규칙 코스(`ACT.mbtiCourse`)로 대신한다.
- AI에 보내는 것: 그 지역 장소 최대 40곳의 `[id, 이름, 종류, 설명(d.ko 50자), 구역]`. AI는 이 id 안에서만 고르고, 서버가 목록 밖 id·숫자 섞인 이유를 버린다. 화면은 `PBY`에 없는 id를 다시 걸러낸다.
  → 장소를 추가·삭제·이름 변경해도 충돌하지 않는다(캐시 키에 후보 id가 들어가 새 데이터면 새로 고른다). 단, **장소 id를 바꾸면** 예전에 저장된 AI 코스의 그 장소는 빠진다.
  → 종류(c) 이름을 새로 만들면 서버 `CAT`와 `MBTI_T.w`(가중치)에도 넣는다.
- 성향 저장 형식(바꾸지 말 것): localStorage `at_mbti` = `{mbti, type, at}`, 회원은 계정 `app_metadata.travel_type` 같은 형식. 유형 가중치는 테스트 페이지(`scripts/mbti_test/src.html` TYPES)와 `mbti.js` MBTI_T 두 곳에 있으니 같이 고친다.

## 2026-12-23 장소 한꺼번에 채우기 (대표: "K링크 여행지 좀 채우자, 앞으로 테마에 나올 법한 여행지 우선으로 많이")
- 국내 381곳: 한국관광공사 자료(K-TRIP TIPS)에서 좌표·운영 시간·쉬는 날·요금을 확인해 넣음(겨울 시간 기준). 확인 안 된 값은 est=1('현지 확인'). 배로 가는 섬은 far=1(자동 추천에서 빠짐).
- 해외 170곳: 좌표는 위키백과·OpenStreetMap, 시간·요금은 다른 해외 장소처럼 '현지 확인'.
- 출처: build/place_sources.json (id → 출처 주소, 자료 수정일). 이 파일에 있는 id 는 여행 글의 대표 코스를 고르는 기준에서 빠진다(build.py KLINK_BULK) — 글에 보이는 코스 제목이 바뀌지 않게.
- 원본 줄: tools/places_1223_kr.txt · places_1223_ov.txt. 명소 안내(SPOTS)와 사진은 아직 없다.

## 2026-12-23 일수 맞추기 (업무판 L2)
- `v3.js` `v3AutoDays`(날짜를 안 고른 여행의 일수) · `v3CourseFit`(추천 코스가 안 들어가면 순서대로 나눠 최대 이틀 늘림) · `v3FitBox`(플래너의 '늘리기·줄이기'). 집에서 출발하는 국내 여행만. 이야기·떠몽이 코스(`exact`)는 건드리지 않는다.
- `S.trip.pick=1` = 이용자가 날짜를 직접 저장함(자동으로 안 바꿈), `S.trip.auto=1` = 자동으로 잡은 일수.
- `planner.js` `LAST_IN` = 운영 시간의 끝이 '마지막 입장'인 곳(한라산 영실).
- **`klink/index.html`만 고치지 말 것**: 다음 빌드에서 사라진다(12-20 S5가 그렇게 없어져 12-23에 `src/`에 다시 넣음).

## 2026-12-23 나만의 여행 — 도착 버튼·기록 화면 (대표: "시안대로 적용", 시안 https://claude.ai/artifact/JWUT5UVhLLF3jAbwx1Dth7)
- 흐름: 확정한 여행 중 마이 여행 카드에 '도착했어요' → 사진·한 줄 → 다 돌면 '방금 다녀온 여행' → '나만의 여행'(지도·날짜별 기록·길 따라가기). 국내 112곳·해외 모두 같은 기능.
- 파일: `src/triplog.js`(페이지에 실림, 보여 줄 때만 판단) · `src/trip.js`(화면. `klink/trip.js`로 따로 나가고 필요한 사람만 받음, 다른 파일과 이름이 겹치지 않게 함수 하나로 감쌈) · `klink/img/trip-jeju-*.webp`(제주 그림 지도 2장: e 동쪽, a 섬 전체) · 서버 `workers/api/src/stories.js`의 `/klink/photo`.
- **안전장치**: 아래 자리의 이름이 바뀌거나 없어지면 묶기(`tools/build.py` `_HOOK`)가 멈추고 어디가 없어졌는지 알려 준다. 개편하면서 이 기능이 조용히 사라지지 않게 하려는 것이니 목록에서 빼지 말고 두 파일을 같이 고친다.
- 붙인 곳(고칠 때 같이 확인): `v3.js`의 `.v3-tw`·`.v3-trip`·`.v3-tac`·`.v3-row`·`.v3-h2`·`.v3-cont`·`.v2-reset`, 플래너의 `<h3>숙소</h3></div><div class="k-stays">`. 이 이름을 바꾸면 도착 버튼이나 '준비 중' 표시가 사라진다.
- 기록: 여행마다 `log = { a: [[장소 id, '2026-12-19T11:40']], n: 한 줄, p: 사진 id, s: 안 간 곳, at: 고친 때 }`. `extras.js` `TRIP_KEYS`의 `'log'`를 빼면 여행을 바꿔 열 때 기록이 사라진다. 두 기기에서 쓸 때는 `log.at`이 더 나중인 쪽을 남긴다.
- **노출 단계** (검색·속도에 부담 없게 차례대로, `src/triplog.js` `TLG.from`)
  | 단계 | 때 | 누구에게 | 무엇 | 다음 단계로 가는 기준 |
  |---|---|---|---|---|
  | 0 | 12-23 | 대표(관리자) 계정, 체험 주소 `/klink/#trip-demo` | 전부(체험은 저장 안 함) | 처리방침 7일 전 공지가 끝남 |
  | 1 | 12-30 0시 자동 | 로그인한 회원 | 도착 버튼·사진·나만의 여행(본인만 봄) | 1주 동안 오류가 없고, 검색 방문이 전주보다 30% 넘게 줄지 않음 |
  | 2 | 1-6 이후 대표 확인 뒤 | 회원 | 친구에게 공유(지금은 '준비 중') | 네이버 색인이 230을 넘어 2주 연속 늘고, 구글 주간 노출이 2주 연속 1,000 이상 |
  | 3 | 날짜 없음, 대표 확인 뒤 | 모두 | 검색에 보이는 소개 글(새 주소는 하나만) | |
  - 기준으로 삼은 숫자(12-23): 구글 주간 노출 3,388(11/9~15) → 30(11/16~22) → 97(12/14~20) · 네이버 색인 230에서 멈춤(11/5~) · 검색 방문 주 531회(12/14~20). `cta-report` 브랜치 kpi.json 에서 다시 본다.
  - 멈추는 법: 문제가 생기면 `TLG.from`을 먼 날짜로 바꿔 다시 묶는다. 화면만 닫히고 그동안 남긴 기록은 지워지지 않는다.
  - 1단계 날짜는 개인정보처리방침 7일 전 공지(12-23)에 맞춘 것이라 앞당기지 않는다. 서버의 `KP_FROM`과 같아야 한다.
  - 어느 단계에서도 새 .html 주소·사이트맵·제목·`#seo` 글을 바꾸지 않는다(3단계 소개 글 하나만 예외). 공유 화면은 `#` 뒤 주소로 만들어 검색 주소가 늘지 않게 한다.
- 2026-12-23 대표: 해외는 '서비스 중', 호텔 예약처럼 아직 안 되는 것은 '준비 중'으로 표시(`triplog.js` `tlSvc`, 플래너 숙소 칸). 새로 열면 그 글자만 바꾼다.

## 2026-12-24 맛집 (대표: "맛집들도 K링크에 들어가게 해")

- 맛집 글의 가게 가운데 위치가 확인된 곳을 K링크 장소로 넣는다. 자료는 `tools/shops_data.py` 한 줄에 한 곳, `python3 scripts/klink/tools/shops.py` 가 `build/shops.json` 을 만든다.
- `places.json` 에 섞지 않는다. 여행 글의 코스·경비·장소 수는 `places.json` 으로 만들고, 가게 이름은 짧아서(미진·안암·할매집) 다른 글에 잘못 붙기 때문이다. 가게는 자기 맛집 글하고만 잇는다(`scripts/build.py` 의 `shop_of`·`klink_shops`).
- 맛집 글의 가게마다 'K링크에서 보기', 지역 맛집 목록에 'K링크' 버튼이 자동으로 붙는다(K링크에 있는 가게만).
- 새 맛집 글을 쓰면: `python3 scripts/klink/tools/shops.py check` 로 빠진 가게를 보고, 주소와 위치가 확인되면 한 줄 더한다. 모르는 값은 비워 둔다('방문 전 확인'으로 나온다).
- 자동으로 권하는 자리(끼니 채우기·AI 후보·성향 코스)에는 영업시간이 확인된 곳만 나온다(`core.js` 의 `shopOk`). AI 후보 40곳 가운데 맛집은 많아야 8곳.

## 2026-12-24 광주 · 애매한 정보 표시 (대표: 광주 추가 "응", "정보가 애매한 건 알 수 있는 정도까지만 표시하고 확인 필요라고 해")

- 광주 28곳은 `tools/add_gwangju.py` 한 줄에 한 곳(→ places.json·geo.json·scripts/spots_gwangju.json). 구역은 5개 구 경계 그대로. 다시 만들 때는 시군구 경계 파일(npm korea-sigungu-geocoding)이 필요하다.
- 모르거나 자료끼리 다른 값은 짐작하지 않고 '확인 필요'로 보인다(K링크 화면의 '현지 확인'·'방문 전 확인'도 같은 말로 통일).
- 맛집 표시: `na` 지도 자리를 모름(핀·거리·내 주변에서 뺌), `lo` 주소도 모름('정확한 위치 확인 필요', 지도 앱은 지역+이름으로 찾음), `est` 영업시간 모름(자동 추천에서 뺌).
- 다른 지역 글에 걸리는 흔한 말은 `build.py` 의 `PLACE_KEY_SKIP` 에 장소별로 적는다.

## 지역 행사 (2026-12-24)
- 자료는 `tools/events_data.py` 한 곳. 고친 뒤 `python3 scripts/klink/tools/events_data.py` → `build/events.json` → K링크 빌드.
- 날짜는 주최·관광청 공식 안내에서 확인한 것만 `s`·`e` 에 넣는다. 아직이면 지난번 날짜(`prev`)만 넣는다('발표 전'으로 보이고 담을 수 없음).
- 끝난 행사는 화면에서 저절로 사라진다. 새 날짜가 나오면 같은 줄의 날짜만 바꾼다.
- `pk`: 여러 날 가운데 가장 볼 만한 날. `na`: 자리를 몰라 지도에 찍지 않는 행사. 화면은 `src/events.js`.
