-- 떠몽이(A.I)에게 물은 말과 보여 준 코스 (2026-12-23 대표). Supabase > SQL Editor 에서 한 번만 실행.
-- 이름·계정·IP·MBTI 는 저장하지 않는다. 1년 지난 줄은 api-maintain.yml 이 지운다.
create table if not exists public.ai_searches (
  id text primary key,
  created_at timestamptz not null default now(),
  q text not null,
  region text, nights int, people int, comp text, wish text,
  days jsonb not null default '[]'::jsonb,
  src text not null,
  taken boolean not null default false
);
create index if not exists ai_searches_created on public.ai_searches (created_at desc);
alter table public.ai_searches enable row level security;
revoke all on public.ai_searches from anon, authenticated;
grant select, insert, update, delete on public.ai_searches to service_role;

-- 한눈에 보기: 검색어·지역별 횟수, 담은 비율, AI가 못 답한 횟수
create or replace view public.ai_search_summary with (security_invoker = true) as
select lower(regexp_replace(q, '\s+', ' ', 'g')) as "검색어", region as "추천 지역", count(*) as "횟수",
  count(*) filter (where taken) as "담음", round(100.0 * count(*) filter (where taken) / count(*)) as "담은 비율",
  count(*) filter (where src = 'fail') as "실패", max(created_at) as "마지막"
from public.ai_searches group by 1, 2 order by 3 desc, 7 desc;
revoke all on public.ai_search_summary from anon, authenticated;
grant select on public.ai_search_summary to service_role;
