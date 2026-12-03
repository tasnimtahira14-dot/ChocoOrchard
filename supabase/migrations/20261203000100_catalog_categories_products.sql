-- =============================================================================
-- Migration: catalog — categories and products
-- Stories:   US-01 Home page, US-02 Browse by category (doc 01)
-- Rules:     NFR-SEC-07 (RLS on every table), NFR-SEC-09 (least privilege),
--            NFR-DATA-01/12/14 (constraints), NFR-PERF-07 (indexes)  (doc 03)
--
-- What this migration does NOT do yet (later stories add NEW migrations):
--   * Owner write access (US-26, US-27): no insert/update/delete policies exist,
--     so through the API nobody can change the catalog. The teacher's seed script
--     uses the secret key, which bypasses RLS.
--   * Product detail fields: long description, ingredients, nutrition, cutaway
--     image, fruit story (US-07, US-37).
-- =============================================================================


-- -----------------------------------------------------------------------------
-- 1. Helper: keep updated_at current
-- -----------------------------------------------------------------------------
-- search_path = '' is a security habit: the function can't be tricked into using
-- a look-alike object from another schema (NFR-SEC-12).
create or replace function public.set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;


-- -----------------------------------------------------------------------------
-- 2. Categories (Berries, Tropical, Orchard, ...)
-- -----------------------------------------------------------------------------
create table public.categories (
  id          bigint generated always as identity primary key,
  -- slug is the stable, URL-friendly name the app uses, e.g. 'berries'
  slug        text not null unique
              check (slug ~ '^[a-z][a-z0-9-]{1,39}$'),
  name        text not null
              check (char_length(name) between 2 and 40),
  sort_order  integer not null default 0,
  -- path of the tile image inside the 'product-images' storage bucket (optional)
  image_path  text check (image_path is null or char_length(image_path) <= 200),
  image_alt   text check (image_alt is null or char_length(image_alt) <= 200),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  -- an image without alt text would break the accessibility rule (doc 02 IMG-7)
  constraint categories_image_needs_alt
    check (image_path is null or image_alt is not null)
);

comment on table public.categories is
  'Fruit categories shown as tiles on the home page (US-01) and as filters (US-02).';

create trigger categories_set_updated_at
  before update on public.categories
  for each row execute function public.set_updated_at();


-- -----------------------------------------------------------------------------
-- 3. Products (the 13 fruit-shaped chocolates)
-- -----------------------------------------------------------------------------
create table public.products (
  id                bigint generated always as identity primary key,
  sku               text not null unique
                    check (sku ~ '^CO-[A-Z]{3}$'),            -- e.g. CO-MAN
  name              text not null
                    check (char_length(name) between 2 and 60),
  flavor            text not null
                    check (char_length(flavor) between 2 and 40),
  -- on delete restrict: a category that still has products can't be deleted
  category_id       bigint not null
                    references public.categories (id) on delete restrict,
  short_description text not null
                    check (char_length(short_description) between 10 and 200),
  -- money is numeric, never float (NFR-DATA-12)
  price             numeric(10, 2) not null
                    check (price > 0 and price < 1000),
  -- stock can never go below zero, even if application code has a bug (NFR-DATA-01)
  stock_quantity    integer not null default 0
                    check (stock_quantity >= 0),
  -- path of the main image inside the 'product-images' storage bucket
  image_path        text not null
                    check (char_length(image_path) between 1 and 200),
  image_alt         text not null
                    check (char_length(image_alt) between 10 and 200),
  allergens         text[] not null
                    check (cardinality(allergens) > 0),
  -- owner-chosen "Staff pick" shown on the home page (doc 02 S1)
  is_staff_pick     boolean not null default false,
  -- inactive products are hidden from shoppers (US-03 AC2, US-29)
  is_active         boolean not null default true,
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);

comment on table public.products is
  'Fruit-shaped chocolates. Shoppers can only read active rows (RLS).';
comment on column public.products.image_path is
  'Path inside the product-images bucket, e.g. products/mango.webp. The app builds the public URL.';

create trigger products_set_updated_at
  before update on public.products
  for each row execute function public.set_updated_at();


-- -----------------------------------------------------------------------------
-- 4. Indexes
-- -----------------------------------------------------------------------------
-- Postgres does not index foreign keys automatically. This one serves both the
-- category filter (US-02) and "on delete restrict" checks. It is partial because
-- shoppers only ever ask for active products.
create index products_active_category_idx
  on public.products (category_id)
  where is_active;

-- Plain FK index too, for owner screens that will also list inactive products.
create index products_category_id_idx
  on public.products (category_id);

-- Home page "Staff picks" (US-01): a tiny partial index.
create index products_active_staff_pick_idx
  on public.products (name)
  where is_active and is_staff_pick;


-- -----------------------------------------------------------------------------
-- 5. Row Level Security (NFR-SEC-07, NFR-SEC-09)
-- -----------------------------------------------------------------------------
-- RLS is the real lock. The publishable key is public, so anyone could call the
-- API directly; these policies decide what they get back.
alter table public.categories enable row level security;
alter table public.products   enable row level security;

-- Everyone (guests and signed-in users) may read the category list.
create policy "Categories are readable by everyone"
  on public.categories
  for select
  to anon, authenticated
  using (true);

-- Everyone may read ACTIVE products only. Hidden products are invisible.
create policy "Active products are readable by everyone"
  on public.products
  for select
  to anon, authenticated
  using (is_active);

-- No insert / update / delete policies: with RLS on, those actions are denied
-- for anon and authenticated. Owner policies arrive with US-26/US-27.


-- -----------------------------------------------------------------------------
-- 6. Table privileges (defence in depth)
-- -----------------------------------------------------------------------------
-- Supabase grants broad table privileges to anon/authenticated by default and
-- relies on RLS. We also remove write privileges, so a future policy mistake
-- can't accidentally open writes.
revoke all on table public.categories from anon, authenticated;
revoke all on table public.products   from anon, authenticated;
grant select on table public.categories to anon, authenticated;
grant select on table public.products   to anon, authenticated;

-- The trigger helper is not meant to be called through the API.
revoke execute on function public.set_updated_at() from public, anon, authenticated;


-- -----------------------------------------------------------------------------
-- 7. View: categories with their number of active products (US-01 tiles, US-02 title)
-- -----------------------------------------------------------------------------
-- security_invoker = on makes the view run with the CALLER's permissions, so the
-- RLS policies above still apply. Without it, a view runs as its owner and would
-- skip RLS — a classic Supabase security mistake.
create view public.category_summaries
  with (security_invoker = on)
as
select
  c.id,
  c.slug,
  c.name,
  c.sort_order,
  c.image_path,
  c.image_alt,
  count(p.id)::integer as product_count   -- RLS already hides inactive products
from public.categories c
left join public.products p on p.category_id = c.id
group by c.id;

comment on view public.category_summaries is
  'Categories plus the number of products the caller can see (active products for shoppers).';

revoke all on table public.category_summaries from anon, authenticated;
grant select on table public.category_summaries to anon, authenticated;
