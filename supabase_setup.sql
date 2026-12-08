-- Run once in Supabase Dashboard > SQL Editor.
-- The app uses a SERVER-ONLY secret key for inserts. Public roles
-- get NO grants or row access. Never put secret keys in code or JS.
create table if not exists public.date_invitations (
  id uuid primary key,
  date date not null,
  time time not null,
  course text not null check (char_length(course) between 1 and 100),
  message text not null default '' check (char_length(message) <= 500),
  created_at timestamptz not null default now()
);

alter table public.date_invitations enable row level security;
revoke all on table public.date_invitations from anon, authenticated;
-- Secret key is used server-side only and bypasses RLS.
-- Inspect saved rows in Supabase > Table Editor > date_invitations.
