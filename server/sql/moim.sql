-- 모임(moim.aroundtool.com) 전용 표와 함수. Supabase > SQL Editor 에서 한 번 실행한다(다시 실행해도 된다).
-- 어라운드툴 표와 섞지 않는다. 회원은 로그인 제공자의 고유값을 되돌릴 수 없게 바꾼 key 로 알아본다
--   → 어라운드툴을 탈퇴했다 다시 와도 모임 회원은 그대로, 모임에서 정지된 사람이 다시 가입해도 알아본다.
create table if not exists moim_members (id text primary key, key text unique not null, name text not null, role text not null default 'member' check (role in ('member','host')),
  ig text, ig_at timestamptz, agreed_at timestamptz not null default now(), agreed_ver text not null, joined_at timestamptz not null default now(), fresh boolean not null default false);
create table if not exists moim_blocks (key text primary key, until timestamptz, why text not null, at timestamptz not null default now(), keep_to timestamptz);
create table if not exists moim_meets (id text primary key, host text not null references moim_members on delete cascade, kind text not null, title text not null, descr text not null default '',
  starts timestamptz not null, hours int not null default 2, area text not null, addr text not null default '', seats int not null check (seats between 2 and 10), fee text not null default '', steps jsonb not null default '[]',
  st text not null default 'on' check (st in ('on','closed','off')), made_at timestamptz not null default now());
create index if not exists moim_meets_starts on moim_meets (starts);
create table if not exists moim_joins (meet text references moim_meets on delete cascade, member text references moim_members on delete cascade, at timestamptz not null default now(), pledged jsonb not null default '[]', absent boolean not null default false, primary key (meet, member));
create table if not exists moim_outs (meet text references moim_meets on delete cascade, member text references moim_members on delete cascade, primary key (meet, member));
create table if not exists moim_talks (id bigint generated always as identity primary key, meet text not null references moim_meets on delete cascade, member text not null references moim_members on delete cascade, t text not null, at timestamptz not null default now(), flags text[] not null default '{}');
create index if not exists moim_talks_meet on moim_talks (meet, id);
create table if not exists moim_reviews (meet text references moim_meets on delete cascade, member text references moim_members on delete cascade, mark text not null, t text not null default '', at timestamptz not null default now(), primary key (meet, member));
create table if not exists moim_reports (id bigint generated always as identity primary key, meet text, member text, kind text not null, t text not null default '', at timestamptz not null default now(), done_at timestamptz);
create table if not exists moim_applies (member text primary key references moim_members on delete cascade, ig text not null, code text not null, at timestamptz not null default now());
create table if not exists moim_acts (id bigint generated always as identity primary key, key text not null, kind text not null, why text not null, at timestamptz not null default now(), until timestamptz);
-- 동의했다는 기록: 탈퇴한 뒤 3년까지 둔다
create table if not exists moim_consents (id bigint generated always as identity primary key, key text not null, kind text not null, ver text not null, meet text, at timestamptz not null default now());

do $$ declare t text; begin
  foreach t in array array['moim_members','moim_blocks','moim_meets','moim_joins','moim_outs','moim_talks','moim_reviews','moim_reports','moim_applies','moim_acts','moim_consents'] loop
    execute format('alter table %I enable row level security', t);
    if exists (select 1 from pg_roles where rolname='anon') then execute format('revoke all on %I from anon, authenticated', t); end if;
    if exists (select 1 from pg_roles where rolname='service_role') then execute format('grant all on %I to service_role', t); end if;
  end loop; end $$;

create or replace function moim_ends(m moim_meets) returns timestamptz language sql immutable as $$ select m.starts + make_interval(hours => m.hours) $$;
create or replace function moim_blocked(p_key text) returns jsonb language sql stable as $$ select jsonb_build_object('until', until, 'why', why) from moim_blocks where key = p_key and (until is null or until > now()) $$;

-- 모임 하나를 화면에 줄 모양으로. 자세한 장소와 오는 사람은 참석한 사람과 운영자만
create or replace function moim_card(m moim_meets, me text, boss boolean) returns jsonb language plpgsql stable as $$
declare h moim_members; j boolean; inn boolean; begin
  select * into h from moim_members where id = m.host;
  j := exists (select 1 from moim_joins where meet = m.id and member = me); inn := j or boss;
  return jsonb_build_object('id', m.id, 'kind', m.kind, 'title', m.title, 'desc', m.descr, 'starts', m.starts, 'ends', moim_ends(m), 'area', m.area, 'seats', m.seats, 'fee', m.fee, 'steps', m.steps, 'st', m.st,
    'n', (select count(*) from moim_joins where meet = m.id), 'me', j, 'mine', m.host = me,
    'host', jsonb_build_object('name', h.name, 'checked', h.ig_at, 'ig', case when me is not null then h.ig end, 'held', (select count(*) from moim_meets x where x.host = h.id and x.st <> 'off' and moim_ends(x) < now())))
    || case when inn then jsonb_build_object('addr', m.addr, 'last', (select max(id) from moim_talks where meet = m.id),
      'people', (select jsonb_agg(jsonb_build_object('id', p.id, 'name', p.name, 'host', p.id = m.host, 'me', p.id = me, 'absent', x.absent) order by x.at) from moim_joins x join moim_members p on p.id = x.member where x.meet = m.id)) else '{}' end;
end $$;

create or replace function moim_list(p jsonb) returns jsonb language sql stable as $$
  select jsonb_build_object('meets', coalesce(jsonb_agg(moim_card(m, p->>'me', false) order by m.starts), '[]')) from moim_meets m where m.st <> 'off' and moim_ends(m) > now() $$;

create or replace function moim_open(p jsonb) returns jsonb language plpgsql stable as $$
declare m moim_meets; begin
  select * into m from moim_meets where id = p->>'id'; if not found then return '{"error":"not_found"}'; end if;
  return jsonb_build_object('meet', moim_card(m, p->>'me', (p->>'boss')::boolean),
    'reviews', (select coalesce(jsonb_agg(jsonb_build_object('name', q.name, 'mark', q.mark, 't', q.t, 'title', q.title)), '[]') from (select u.name, r.mark, r.t, x.title from moim_reviews r join moim_meets x on x.id = r.meet join moim_members u on u.id = r.member where x.host = m.host order by r.at desc limit 10) q));
end $$;

create or replace function moim_me(p jsonb) returns jsonb language plpgsql stable as $$
declare u moim_members; begin
  select * into u from moim_members where key = any (array(select jsonb_array_elements_text(p->'keys')));
  if not found then return jsonb_build_object('member', null, 'blocked', (select moim_blocked(k) from jsonb_array_elements_text(p->'keys') k where moim_blocked(k) is not null limit 1)); end if;
  return jsonb_build_object('member', jsonb_build_object('id', u.id, 'key', u.key, 'name', u.name, 'role', u.role, 'ig', u.ig, 'ver', u.agreed_ver, 'fresh', u.fresh), 'blocked', moim_blocked(u.key),
    'warns', (select count(*) from moim_acts where key = u.key and kind = 'warn' and at > now() - interval '6 months'), 'apply', (select jsonb_build_object('ig', ig, 'code', code) from moim_applies where member = u.id),
    'came', (select count(*) from moim_joins j join moim_meets m on m.id = j.meet where j.member = u.id and not j.absent and m.st <> 'off' and moim_ends(m) < now()),
    'meets', (select coalesce(jsonb_agg(moim_card(m, u.id, false) || jsonb_build_object('reviewed', exists (select 1 from moim_reviews r where r.meet = m.id and r.member = u.id), 'preview', (select t from moim_talks where meet = m.id order by id desc limit 1)) order by m.starts desc), '[]') from moim_joins j join moim_meets m on m.id = j.meet where j.member = u.id and (m.st <> 'off' or moim_ends(m) > now()) and m.starts > now() - interval '180 days'));
end $$;

create or replace function moim_signup(p jsonb) returns jsonb language plpgsql as $$
declare k text := p->'keys'->>0; begin
  if exists (select 1 from jsonb_array_elements_text(p->'keys') x where moim_blocked(x) is not null) then return '{"error":"blocked"}'; end if;
  if exists (select 1 from moim_members where key = any (array(select jsonb_array_elements_text(p->'keys')))) then return '{"error":"already"}'; end if;
  insert into moim_members (id, key, name, agreed_ver, fresh) values (p->>'id', k, p->>'name', p->>'ver', coalesce((p->>'fresh')::boolean, false));
  insert into moim_consents (key, kind, ver) values (k, 'age', p->>'ver'), (k, 'terms', p->>'ver'), (k, 'privacy', p->>'ver');
  return '{"ok":true}';
exception when unique_violation then return '{"error":"already"}'; end $$;

create or replace function moim_make(p jsonb) returns jsonb language plpgsql as $$
declare n int; begin
  select count(*) into n from moim_meets where host = p->>'me' and st <> 'off' and starts > now(); if n >= (p->>'max')::int then return '{"error":"too_many"}'; end if;
  insert into moim_meets (id, host, kind, title, descr, starts, hours, area, addr, seats, fee, steps) values (p->>'id', p->>'me', p->>'kind', p->>'title', p->>'desc', (p->>'starts')::timestamptz, (p->>'hours')::int, p->>'area', p->>'addr', (p->>'seats')::int, p->>'fee', p->'steps');
  insert into moim_joins (meet, member) values (p->>'id', p->>'me');
  return jsonb_build_object('ok', true, 'id', p->>'id');
end $$;

-- 자리: 모임 줄을 잠그고 세므로 동시에 눌러도 넘치지 않는다
create or replace function moim_join(p jsonb) returns jsonb language plpgsql as $$
declare m moim_meets; begin
  select * into m from moim_meets where id = p->>'id' for update; if not found or m.st = 'off' then return '{"error":"not_found"}'; end if;
  if exists (select 1 from moim_joins where meet = m.id and member = p->>'me') then return '{"ok":true}'; end if;
  if exists (select 1 from moim_outs where meet = m.id and member = p->>'me') then return '{"error":"out"}'; end if;
  if m.starts < now() then return '{"error":"past"}'; end if;
  if m.st <> 'on' then return '{"error":"closed"}'; end if;
  if m.kind = '운동' and not (p->'pledged' ? 'body') then return '{"error":"pledge"}'; end if;
  if (select count(*) from moim_joins where meet = m.id) >= m.seats then return '{"error":"full"}'; end if;
  insert into moim_joins (meet, member, pledged) values (m.id, p->>'me', p->'pledged');
  insert into moim_consents (key, kind, ver, meet) select key, 'pledge', p->>'ver', m.id from moim_members where id = p->>'me';
  return '{"ok":true}';
end $$;

create or replace function moim_leave(p jsonb) returns jsonb language plpgsql as $$
declare m moim_meets; begin
  select * into m from moim_meets where id = p->>'id'; if not found then return '{"error":"not_found"}'; end if;
  if m.host = p->>'me' then return '{"error":"host"}'; end if; if m.starts < now() then return '{"error":"past"}'; end if;
  delete from moim_joins where meet = m.id and member = p->>'me'; return '{"ok":true}';
end $$;

create or replace function moim_act(p_key text, p_kind text, p_why text) returns void language plpgsql as $$
declare t timestamptz; begin
  t := case p_kind when 'stop' then now() + interval '30 days' end;
  insert into moim_acts (key, kind, why, until) values (p_key, p_kind, p_why, t);
  if p_kind = 'warn' and (select count(*) from moim_acts where key = p_key and kind = 'warn' and at > now() - interval '6 months' and at > coalesce((select max(at) from moim_acts where key = p_key and kind = 'stop'), '-infinity')) >= 2 then perform moim_act(p_key, 'stop', '경고 두 번'); return; end if;
  if p_kind = 'clear' then delete from moim_blocks where key = p_key; end if;
  if p_kind in ('stop','ban') then
    insert into moim_blocks (key, until, why) values (p_key, t, p_why) on conflict (key) do update set until = case when moim_blocks.until is null and moim_blocks.keep_to is null then null else excluded.until end, why = excluded.why, at = now();
    -- 앞으로의 모임에서 자리를 비우고, 모임장이면 자격을 거두고 연 모임을 닫는다
    delete from moim_joins j using moim_meets m, moim_members u where j.meet = m.id and j.member = u.id and u.key = p_key and m.starts > now() and m.host <> u.id;
    update moim_meets m set st = 'off' from moim_members u where m.host = u.id and u.key = p_key and m.starts > now();
    if p_kind = 'ban' then update moim_members set role = 'member', ig_at = null where key = p_key; end if;
  end if;
end $$;

-- 모임장이 하는 일: 모집 멈추기·다시 받기·취소, 내보내기, 안 온 사람 표시(경고)
create or replace function moim_run(p jsonb) returns jsonb language plpgsql as $$
declare m moim_meets; w moim_members; begin
  select * into m from moim_meets where id = p->>'id' for update; if not found then return '{"error":"not_found"}'; end if;
  if m.host <> p->>'me' and not (p->>'boss')::boolean then return '{"error":"forbidden"}'; end if;
  if p->>'do' in ('on','closed','off') then update moim_meets set st = p->>'do' where id = m.id; return '{"ok":true}'; end if;
  select * into w from moim_members where id = p->>'who'; if not found or w.id = m.host or not exists (select 1 from moim_joins where meet = m.id and member = w.id) then return '{"error":"not_found"}'; end if;
  if p->>'do' = 'out' then delete from moim_joins where meet = m.id and member = w.id; insert into moim_outs values (m.id, w.id) on conflict do nothing; return '{"ok":true}'; end if;
  if p->>'do' = 'absent' then
    if moim_ends(m) > now() then return '{"error":"not_yet"}'; end if;
    update moim_joins set absent = true where meet = m.id and member = w.id and not absent; if found then perform moim_act(w.key, 'warn', '말없이 오지 않음: ' || m.title); end if; return '{"ok":true}';
  end if;
  return '{"error":"bad"}';
end $$;

create or replace function moim_talk(p jsonb) returns jsonb language plpgsql as $$
declare m moim_meets; begin
  select * into m from moim_meets where id = p->>'id'; if not found then return '{"error":"not_found"}'; end if;
  if not exists (select 1 from moim_joins where meet = m.id and member = p->>'me') and not (p->>'boss')::boolean then return '{"error":"forbidden"}'; end if;
  if p ? 't' then
    if (select count(*) from moim_talks where member = p->>'me' and at > now() - interval '10 minutes') >= 30 then return '{"error":"slow"}'; end if;
    insert into moim_talks (meet, member, t) values (m.id, p->>'me', p->>'t');
  elsif p ? 'erase' then delete from moim_talks where id = (p->>'erase')::bigint and meet = m.id and (member = p->>'me' or m.host = p->>'me' or (p->>'boss')::boolean);
  elsif p ? 'flag' then update moim_talks set flags = array_append(flags, p->>'me') where id = (p->>'flag')::bigint and meet = m.id and member <> p->>'me' and not (p->>'me' = any (flags));
  end if;
  return jsonb_build_object('title', m.title, 'n', (select count(*) from moim_joins where meet = m.id), 'talks', (select coalesce(jsonb_agg(jsonb_build_object('i', q.id, 'n', q.name, 't', q.t, 'at', q.at, 'me', q.member = p->>'me', 'host', q.member = m.host) order by q.id), '[]') from (select k.*, u.name from moim_talks k join moim_members u on u.id = k.member where k.meet = m.id and (cardinality(k.flags) < 2 or (p->>'boss')::boolean) order by k.id desc limit 200) q));
end $$;

create or replace function moim_review(p jsonb) returns jsonb language plpgsql as $$
declare m moim_meets; begin
  select * into m from moim_meets where id = p->>'id'; if not found or m.st = 'off' then return '{"error":"not_found"}'; end if;
  if not exists (select 1 from moim_joins where meet = m.id and member = p->>'me' and not absent) or m.host = p->>'me' then return '{"error":"forbidden"}'; end if;
  if moim_ends(m) > now() then return '{"error":"not_yet"}'; end if;
  insert into moim_reviews (meet, member, mark, t) values (m.id, p->>'me', p->>'mark', p->>'t') on conflict (meet, member) do update set mark = excluded.mark, t = excluded.t, at = now(); return '{"ok":true}';
end $$;

create or replace function moim_report(p jsonb) returns jsonb language plpgsql as $$ begin
  if (select count(*) from moim_reports where member = p->>'me' and at > now() - interval '1 day') >= 10 then return '{"error":"slow"}'; end if;
  insert into moim_reports (meet, member, kind, t) values (p->>'id', p->>'me', p->>'kind', p->>'t'); return '{"ok":true}'; end $$;

create or replace function moim_apply(p jsonb) returns jsonb language plpgsql as $$ begin
  insert into moim_applies (member, ig, code) values (p->>'me', p->>'ig', p->>'code') on conflict (member) do update set ig = excluded.ig, at = now();
  return (select jsonb_build_object('ok', true, 'code', code) from moim_applies where member = p->>'me'); end $$;

create or replace function moim_name(p jsonb) returns jsonb language plpgsql as $$ begin update moim_members set name = p->>'name' where id = p->>'me'; return '{"ok":true}'; end $$;
create or replace function moim_agree(p jsonb) returns jsonb language plpgsql as $$ begin
  update moim_members set agreed_ver = p->>'ver', agreed_at = now() where id = p->>'me'; insert into moim_consents (key, kind, ver) select key, 'terms', p->>'ver' from moim_members where id = p->>'me'; return '{"ok":true}'; end $$;

-- 탈퇴: 이름·참석·대화·한마디·연 모임을 지운다. 정지 중이면 알아볼 수 없는 key 만 남긴다(영구 정지는 탈퇴 뒤 1년)
create or replace function moim_quit(p jsonb) returns jsonb language plpgsql as $$
declare k text; begin
  select key into k from moim_members where id = p->>'me';
  update moim_blocks set keep_to = coalesce(until, now() + interval '1 year') where key = k;
  update moim_reports set member = null where member = p->>'me';
  delete from moim_members where id = p->>'me'; return '{"ok":true}'; end $$;

create or replace function moim_admin(p jsonb) returns jsonb language plpgsql as $$
declare u moim_members; begin
  if p ? 'apply' then
    select * into u from moim_members where id = p->>'apply'; if not found then return '{"error":"not_found"}'; end if;
    if (p->>'ok')::boolean then update moim_members set role = 'host', ig = (select ig from moim_applies where member = u.id), ig_at = now() where id = u.id; end if;
    delete from moim_applies where member = u.id;
  elsif p ? 'act' then
    select * into u from moim_members where id = p->>'who'; if not found then return '{"error":"not_found"}'; end if;
    perform moim_act(u.key, p->>'act', p->>'why');
  elsif p ? 'done' then update moim_reports set done_at = now() where id = (p->>'done')::bigint;
  end if;
  return jsonb_build_object('applies', (select coalesce(jsonb_agg(jsonb_build_object('id', x.id, 'name', x.name, 'ig', a.ig, 'code', a.code, 'came', (select count(*) from moim_joins j join moim_meets m on m.id = j.meet where j.member = x.id and not j.absent and moim_ends(m) < now()), 'warns', (select count(*) from moim_acts c where c.key = x.key and c.kind = 'warn')) order by a.at), '[]') from moim_applies a join moim_members x on x.id = a.member),
    'reports', (select coalesce(jsonb_agg(jsonb_build_object('id', r.id, 'kind', r.kind, 't', r.t, 'at', r.at, 'title', m.title, 'by', x.name, 'people', (select coalesce(jsonb_agg(jsonb_build_object('id', y.id, 'name', y.name)), '[]') from moim_joins j join moim_members y on y.id = j.member where j.meet = r.meet)) order by r.at), '[]') from moim_reports r left join moim_meets m on m.id = r.meet left join moim_members x on x.id = r.member where r.done_at is null),
    'members', (select count(*) from moim_members));
end $$;

-- 보관 기간이 끝난 것 지우기(하루 한 번)
create or replace function moim_clean(p jsonb) returns jsonb language plpgsql as $$ begin
  delete from moim_blocks where keep_to < now() or (until < now()); delete from moim_reports where done_at < now() - interval '3 years';
  delete from moim_consents c where at < now() - interval '3 years' and not exists (select 1 from moim_members m where m.key = c.key);
  delete from moim_acts a where at < now() - interval '1 year' and not exists (select 1 from moim_members m where m.key = a.key); return '{"ok":true}'; end $$;

do $$ declare f record; begin
  for f in select oid::regprocedure s from pg_proc where proname like 'moim\_%' and pronamespace = 'public'::regnamespace loop
    execute format('revoke all on function %s from public', f.s);
    if exists (select 1 from pg_roles where rolname='anon') then execute format('revoke all on function %s from anon, authenticated', f.s); end if;
    if exists (select 1 from pg_roles where rolname='service_role') then execute format('grant execute on function %s to service_role', f.s); end if;
  end loop; end $$;
