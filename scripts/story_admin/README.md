# 운영자 추천 이야기 (최근 인기 여행지)

- 파일 하나 = 글 하나. main 에 푸시하면 '운영자 추천 이야기 올리기' 워크플로가 '어라운드툴 운영자' 이름으로 /story/ 에 올린다(같은 slug → 같은 글을 고침).
- 필드: slug · rank(네이버 검색수 순위) · keywords · title(60자) · region(K링크 지역 id 또는 null) · photos(최대 5, 위키미디어 공용 사진) · body(첫 줄 '※ 최근 인기 여행지 · … 직접 다녀온 후기가 아니에요')
- **사진은 꼭 넣는다 (2026-12-24 대표)**: 사진 없는 글을 올리지 않는다. 먼저 scripts/klink/place_photos.json·scripts/photos.json 에서 그 장소 사진을 찾고, 없으면 photo_queries.json 에 검색어를 넣어 후보를 받아 고른다. 상업 이용이 되는 것(CC0·퍼블릭 도메인·CC BY·CC BY-SA)만 쓰고 저작자를 적는다. 다른 장소 사진으로 대신하지 않는다.
- **klink**: K링크 AI(/ai/course·/ai/ask)가 나중에 근거로 쓸 구조화 정보. region·nights·days(날짜별 K링크 장소 id) 또는 picks([지역, 장소 id]), tags. 장소 id 는 scripts/klink/build/places.json 의 id.
- 사실은 어라운드툴 가이드에서 공식 출처로 확인한 내용만, 본문 끝에 출처·확인일·사진 저작자.
- /story/ 는 noindex. 검색 반영은 대표가 정한다.

## 순환 구조 — 이야기 ↔ K링크 (2026-12-19 대표: "이야기 콘텐츠가 발행되면 그 여행코스 중 K링크에 없는 게 있을 수 있잖아? 잘 녹여들게 해주는 순환구조 기억해")
**2026-12-23 대표: K링크에 코스를 먼저 넣고, 그다음 글을 발행한다.** 없는 장소가 하나라도 있으면 글은 자동으로 보류된다.
1. **코스 정하기**: 글에 쓸 장소를 scripts/klink/build/places.json 에서 찾는다. 모두 있으면 4번으로.
2. **없는 장소 확인**: 공식 출처(지자체·한국관광공사·해외 관광청·공식 홈페이지)로 좌표·운영 시간·요금·소요 시간을 확인한다. 확인 못 하면 그 장소를 글과 코스에서 모두 빼거나 다른 장소로 바꾼다. 대신할 곳도 없으면 글을 올리지 않는다.
3. **K링크에 먼저 넣기**: 국내는 `scripts/klink/tools/places_master.py`(좌표·시간 표, 상세 튜플, 별칭)와 places.json, 해외는 `scripts/klink/tools/overseas_data.py` 와 places.json. 명소 안내는 `scripts/spots_data.py` SPOTS(출처·확인일·사진). `python3 scripts/build.py`(약 2분, 시간 제한 10분) → `python3 scripts/klink/tools/build.py scripts/klink klink/index.html klink/around.json` → title_guard → main 푸시. 본보기: 커밋 ef6eaf7ff (장소 8곳).
4. **글 쓰기**: klink.days 에 날짜별 장소 id(본문 순서와 똑같이), missing 은 빈 배열. `python3 scripts/story_gate.py` 가 '모두 통과'일 때만 푸시한다.
5. **자동 검사**: '운영자 추천 이야기 올리기'가 다시 검사해 통과한 글만 테마에 넣고 → 글을 올린다. 보류 글이 있으면 실행이 실패로 표시되고 이유가 로그에 남는다.
6. 반대 방향: K링크 일정·AI에서 자주 담기는데 이야기에 없는 코스는 다음 이야기 후보로 콘텐츠/이야기_운영자추천.md 에 올린다.
