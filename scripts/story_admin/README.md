# 운영자 추천 이야기 (최근 인기 여행지)

- 파일 하나 = 글 하나. main 에 푸시하면 '운영자 추천 이야기 올리기' 워크플로가 '어라운드툴 운영자' 이름으로 /story/ 에 올린다(같은 slug → 같은 글을 고침).
- 필드: slug · rank(네이버 검색수 순위) · keywords · title(60자) · region(K링크 지역 id 또는 null) · photos(최대 5, 위키미디어 공용 사진) · body(첫 줄 '※ 최근 인기 여행지 · … 직접 다녀온 후기가 아니에요')
- **klink**: K링크 AI(/ai/course·/ai/ask)가 나중에 근거로 쓸 구조화 정보. region·nights·days(날짜별 K링크 장소 id) 또는 picks([지역, 장소 id]), tags. 장소 id 는 scripts/klink/build/places.json 의 id.
- 사실은 어라운드툴 가이드에서 공식 출처로 확인한 내용만, 본문 끝에 출처·확인일·사진 저작자.
- /story/ 는 noindex. 검색 반영은 대표가 정한다.

## 순환 구조 — 이야기 ↔ K링크 (2026-12-19 대표: "이야기 콘텐츠가 발행되면 그 여행코스 중 K링크에 없는 게 있을 수 있잖아? 잘 녹여들게 해주는 순환구조 기억해")
1. **글 쓸 때**: 코스에 나오는 장소를 scripts/klink/build/places.json 에서 찾는다. 있으면 klink.days 에 id, **없으면 klink.missing 에 [이름, 지역 id]** 로 적는다(글은 그대로 올린다).
2. **빌드 때**: `scripts/klink_themes.py` 가 missing 과 잘못된 id 를 `scripts/klink/build/theme_missing.json` 으로 모은다(빌드·워크플로가 자동 실행).
3. **K링크에 넣기**(매일 K링크 UX 점검 예약 작업이 목록을 보고 진행, 하루 최대 3곳):
   - 공식 출처(지자체·한국관광공사·K-TRIP TIPS·공식 홈페이지)로 좌표·운영 시간·요금·소요 시간을 확인한다. 확인 못 하면 넣지 않고 사유를 적는다.
   - `scripts/klink/tools/places_master.py` TABLE(좌표·시간)과 상세 튜플(분류·지역·요금·이름 4개 언어·가는 법·한 줄 소개), 별칭 맵에 추가 → `scripts/spots_data.py` SPOTS 에 명소 안내(출처·확인일·사진) → `python3 scripts/build.py` → K링크 묶기.
4. **되먹임**: 넣은 장소 id 를 그 글의 klink.days 에 넣고 missing 에서 뺀다 → 테마 '코스 담기'와 떠몽이 AI 참고 코스에 그 장소가 들어간다. 그 지역 여행 가이드에도 같은 안내가 이어진다.
5. 반대 방향: K링크 일정·AI에서 자주 담기는데 이야기에 없는 코스는 다음 이야기 후보로 콘텐츠/이야기_운영자추천.md 에 올린다.
