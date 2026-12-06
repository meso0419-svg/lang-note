-- 언어 공부 노트 · 동기화용 설정
-- Supabase 대시보드 → SQL Editor → New query 에 전체를 붙여넣고 Run을 누르세요. 여러 번 실행해도 안전합니다.

-- 1) 단어·문장을 한 줄씩 저장하는 표
create table if not exists public.items (
  user_id    uuid        not null default auth.uid() references auth.users(id) on delete cascade,
  id         text        not null,
  kind       text        not null check (kind in ('word', 'sentence', 'meta')),
  data       jsonb       not null default '{}'::jsonb,
  updated_at bigint      not null,               -- 기기에서 마지막으로 고친 시각(ms)
  deleted    boolean     not null default false, -- 삭제 기록
  server_at  timestamptz not null default now(), -- 서버에 들어온 시각(변경분만 받아오는 데 씀)
  primary key (user_id, id)
);
create index if not exists items_user_server_at on public.items (user_id, server_at);

-- 2) 내 계정의 데이터만 읽고 쓸 수 있게 잠그기
alter table public.items enable row level security;
drop policy if exists "own rows only" on public.items;
create policy "own rows only" on public.items
  for all to authenticated
  using ((select auth.uid()) = user_id)
  with check ((select auth.uid()) = user_id);
grant select, insert, update, delete on public.items to authenticated;

-- 3) 줄이 바뀔 때마다 서버 시각 기록
create or replace function public.items_touch() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.server_at := now();
  return new;
end $$;
drop trigger if exists items_touch on public.items;
create trigger items_touch before insert or update on public.items
  for each row execute function public.items_touch();

-- 4) 여러 줄을 한 번에 올리되, 서버에 더 새로운 수정이 있으면 덮어쓰지 않기
create or replace function public.push_items(rows jsonb) returns void
language sql security invoker set search_path = '' as $$
  insert into public.items (user_id, id, kind, data, updated_at, deleted)
  select auth.uid(), r->>'id', r->>'kind', coalesce(r->'data', '{}'::jsonb),
         (r->>'updated_at')::bigint, coalesce((r->>'deleted')::boolean, false)
  from jsonb_array_elements(rows) as r
  on conflict (user_id, id) do update
    set kind = excluded.kind, data = excluded.data,
        updated_at = excluded.updated_at, deleted = excluded.deleted
    where public.items.updated_at < excluded.updated_at;
$$;
revoke execute on function public.push_items(jsonb) from public, anon;
grant execute on function public.push_items(jsonb) to authenticated;
