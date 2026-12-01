-- Ejecuta este script una sola vez en Supabase → SQL Editor.
-- Crea la tabla de biblioteca personal y protege cada fila con Row Level Security (RLS).

create table if not exists public.user_library (
  user_id uuid primary key references auth.users(id) on delete cascade,
  saved_books jsonb not null default '[]'::jsonb,
  reading_marks jsonb not null default '{}'::jsonb,
  book_states jsonb not null default '{}'::jsonb,
  reading_routes jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

alter table public.user_library enable row level security;

drop policy if exists "Users can read own library" on public.user_library;
create policy "Users can read own library"
  on public.user_library for select
  using (auth.uid() = user_id);

drop policy if exists "Users can insert own library" on public.user_library;
create policy "Users can insert own library"
  on public.user_library for insert
  with check (auth.uid() = user_id);

drop policy if exists "Users can update own library" on public.user_library;
create policy "Users can update own library"
  on public.user_library for update
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);
