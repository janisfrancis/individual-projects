-- Run once in the Supabase SQL editor to create the table.

create table if not exists public.books (
  id            bigint generated always as identity primary key,
  title         text not null,
  price_gbp     numeric(6,2) not null,
  rating        smallint check (rating between 1 and 5),
  availability  text,
  category      text,
  product_url   text not null unique,   -- natural key: re-running the scraper updates rows instead of duplicating
  scraped_at    timestamptz not null default now()
);

-- Row Level Security: the public (publishable) key may only read.
-- Writes happen with the secret key from the scraper, which bypasses RLS.
alter table public.books enable row level security;

drop policy if exists "Public read access" on public.books;
create policy "Public read access"
  on public.books for select
  to anon, authenticated
  using (true);
