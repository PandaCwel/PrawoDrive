-- PrawoDrive database schema. Run in Supabase SQL Editor.
create extension if not exists pgcrypto;
create table if not exists public.profiles (
 id uuid primary key references auth.users(id) on delete cascade,
 username text unique check (char_length(username) between 2 and 24),
 display_name text check (char_length(display_name) <= 60),
 is_public boolean not null default false,
 created_at timestamptz not null default now()
);
create table if not exists public.question_sets (
 id uuid primary key default gen_random_uuid(),
 source text not null,
 source_version text not null,
 source_url text not null,
 checksum text not null,
 imported_at timestamptz not null default now(),
 is_current boolean not null default false,
 unique(source,source_version,checksum)
);
create table if not exists public.questions (
 id text primary key,
 set_id uuid not null references public.question_sets(id) on delete cascade,
 category text not null,
 group_type text not null check(group_type in ('basic','specialist')),
 points int not null check(points between 1 and 3),
 question_text text not null,
 media_url text,
 source_media_url text,
 legal_basis text,
 explanation text,
 explanation_verified_at date,
 is_active boolean not null default true
);
create table if not exists public.answers (
 id uuid primary key default gen_random_uuid(),
 question_id text not null references public.questions(id) on delete cascade,
 answer_text text not null,
 sort_order int not null,
 is_correct boolean not null default false,
 unique(question_id,sort_order)
);
create table if not exists public.exam_attempts (
 id uuid primary key default gen_random_uuid(),
 user_id uuid not null references auth.users(id) on delete cascade,
 question_set_id uuid references public.question_sets(id),
 mode text not null check(mode in ('practice','exam')),
 score int not null default 0,
 max_score int not null,
 correct_count int not null default 0,
 question_count int not null,
 duration_seconds int,
 passed boolean,
 completed_at timestamptz not null default now()
);
create table if not exists public.attempt_answers (
 id uuid primary key default gen_random_uuid(),
 attempt_id uuid not null references public.exam_attempts(id) on delete cascade,
 question_id text not null references public.questions(id),
 answer_id uuid references public.answers(id),
 is_correct boolean not null,
 created_at timestamptz not null default now()
);
create index if not exists questions_active_group_idx on public.questions(is_active,group_type,category);
create index if not exists attempts_user_date_idx on public.exam_attempts(user_id,completed_at desc);

alter table public.profiles enable row level security;
alter table public.exam_attempts enable row level security;
alter table public.attempt_answers enable row level security;
alter table public.question_sets enable row level security;
alter table public.questions enable row level security;
alter table public.answers enable row level security;
create policy "Profiles are viewable when public or own" on public.profiles for select using (is_public or auth.uid()=id);
create policy "Users manage own profile" on public.profiles for all using (auth.uid()=id) with check (auth.uid()=id);
create policy "Question sets readable" on public.question_sets for select using (true);
create policy "Questions readable" on public.questions for select using (is_active=true);
create policy "Answers readable" on public.answers for select using (exists(select 1 from public.questions q where q.id=question_id and q.is_active=true));
create policy "Attempts own read" on public.exam_attempts for select using (auth.uid()=user_id);
create policy "Attempts own insert" on public.exam_attempts for insert with check (auth.uid()=user_id);
create policy "Attempts own update" on public.exam_attempts for update using (auth.uid()=user_id) with check (auth.uid()=user_id);
create policy "Attempt answers own read" on public.attempt_answers for select using (exists(select 1 from public.exam_attempts a where a.id=attempt_id and a.user_id=auth.uid()));
create policy "Attempt answers own insert" on public.attempt_answers for insert with check (exists(select 1 from public.exam_attempts a where a.id=attempt_id and a.user_id=auth.uid()));

create or replace function public.handle_new_user() returns trigger language plpgsql security definer set search_path=public as $$
begin insert into public.profiles(id,display_name) values(new.id, coalesce(new.raw_user_meta_data->>'display_name','Kierowca')); return new; end; $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute procedure public.handle_new_user();


-- Public leaderboard is opt-in. Only aggregate exam statistics are exposed; emails and IDs are never returned.
create or replace function public.get_public_leaderboard()
returns table (
  display_name text,
  username text,
  attempts bigint,
  avg_score numeric,
  best_score integer
)
language sql
stable
security definer
set search_path = public
as $$
  select
    coalesce(p.display_name, p.username, 'Kierowca') as display_name,
    p.username,
    count(a.id)::bigint as attempts,
    round(avg(a.score)::numeric, 1) as avg_score,
    max(a.score)::integer as best_score
  from public.profiles p
  join public.exam_attempts a on a.user_id = p.id
  where p.is_public = true
    and a.mode = 'exam'
    and a.question_count = 32
  group by p.id, p.display_name, p.username
  order by avg(a.score) desc, count(a.id) desc
  limit 50;
$$;

grant execute on function public.get_public_leaderboard() to anon, authenticated;
