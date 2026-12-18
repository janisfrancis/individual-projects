-- Run in the Supabase SQL Editor to create the table and its access rules. Safe to run again: it changes no data.

create table if not exists public.books (
  id            bigint generated always as identity primary key,
  title         text not null,
  price_gbp     numeric(6,2) not null,
  rating        smallint check (rating between 1 and 5),
  availability  text,
  category      text,
  product_url   text not null unique,   -- natural key: re-running the scraper updates rows instead of duplicating
  image_url     text,
  scraped_at    timestamptz not null default now()
);

-- Index for the most common filter in the app
create index if not exists books_category_idx on public.books (category);

-- Row Level Security: the public (publishable) key may only read.
-- Writes happen with the secret key from the scraper, which bypasses RLS.
alter table public.books enable row level security;

-- Defence in depth: even without a write policy, remove write privileges from the public roles.
revoke all on public.books from anon, authenticated;
grant select on public.books to anon, authenticated;

drop policy if exists "Public read access" on public.books;
create policy "Public read access"
  on public.books for select
  to anon, authenticated
  using (true);
