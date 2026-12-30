# 모임 (moim.aroundtool.com)

동네 사람들과 여행, 커피, 책 이야기를 가볍게 나누는 술 없는 모임. 어라운드툴과 회원, 약관, 정지, 탈퇴가 모두 따로다.

- `web/` 화면 원본: template.html(모양), app.js(동작), legal/(약관). `python3 web/build.py` → `dist/`
- `server/` 모임 전용 서버(moim-api). 어라운드툴 서버와 따로 배포한다
- `server/sql/moim.sql` 모임 표와 함수. Supabase SQL Editor 에서 한 번 실행
- `test/server.mjs` 서버 시험, `test/ui.py` 처음부터 끝까지 눌러 보는 시험(가짜 자료)

## 여는 순서
1. Supabase SQL Editor 에서 `server/sql/moim.sql` 실행
2. Supabase 로그인 허용 주소에 `https://moim.aroundtool.com/**` 추가
3. `server/` 배포 (비밀값: SUPABASE_URL, SUPABASE_SECRET_KEY, MOIM_SALT. MOIM_SALT 는 한 번 정하면 바꾸지 않는다)
4. GitHub `moim` 저장소에 `dist/` 올리고 Pages 켜기, DNS CNAME `moim` → `jaeyeol8712.github.io`
5. 어라운드툴: 약관 제9조와 처리방침의 모임 항목을 빼고, `/moim/` 을 새 주소로 보낸다
6. 운동 모임은 보험을 정한 뒤 `server/wrangler.toml` 의 SPORT 를 on 으로
