-- =============================================================================
-- Migration: orders, order items and the place_order() function
-- Stories:   US-16 Stock re-check, US-17 Place order, US-18 Deduct inventory,
--            US-19 Order confirmation (doc 01)
-- Rules:     NFR-SEC-07 (RLS on every table), NFR-SEC-09 (least privilege),
--            NFR-SEC-12 (search_path), NFR-DATA-01 (stock >= 0),
--            NFR-DATA-07 (idempotent order placement), NFR-DATA-12 (money is numeric)
--
-- Run AFTER 20261203000100_catalog_categories_products.sql.
--
-- How it works
--   The app never writes to these tables directly. It calls ONE function,
--   public.place_order(), which in a single transaction:
--     1. locks the product rows being bought (so two shoppers can't both take
--        the last Mango),
--     2. re-checks stock and reads the CURRENT prices from the database,
--     3. inserts the order and its items, and
--     4. deducts the stock.
--   If anything fails, nothing is saved (US-18 AC2).
--
-- Not in this migration yet (later stories add NEW migrations):
--   * Sign-in before checkout (US-14 AC1). Until auth is built, guests (anon) may
--     call place_order. When sign-in arrives: revoke execute from anon.
--   * Email, phone, city, postal code fields (US-14 AC2) — this checkout collects
--     name, delivery address and special instructions only.
--   * Saved confirmation email in an outbox table (US-20).
--   * Owner read/update access to orders (US-32, US-33) and customer order
--     history (US-24).
-- =============================================================================


-- -----------------------------------------------------------------------------
-- 1. Orders
-- -----------------------------------------------------------------------------
-- Order numbers look like CO-20261203-0001 (US-17 AC1). The 4-digit part comes
-- from this sequence, so numbers are unique even when two orders arrive together.
create sequence public.order_number_seq;

create table public.orders (
  id                   bigint generated always as identity primary key,
  order_number         text not null unique
                       check (order_number ~ '^CO-[0-9]{8}-[0-9]{4,}$'),
  -- The signed-in user who placed the order; null for guest orders (for now).
  user_id              uuid references auth.users (id) on delete set null,
  customer_name        text not null
                       check (char_length(btrim(customer_name)) between 2 and 80),
  delivery_address     text not null
                       check (char_length(btrim(delivery_address)) between 5 and 300),
  special_instructions text
                       check (special_instructions is null
                              or char_length(special_instructions) <= 500),
  status               text not null default 'placed'
                       check (status in ('placed', 'packed', 'shipped', 'delivered', 'cancelled')),
  -- Calculated inside place_order from current prices (US-17 AC4).
  total                numeric(10, 2) not null check (total > 0),
  -- Sent by the app once per checkout attempt. A second call with the same key
  -- returns the first order instead of creating another one (US-17 AC3).
  idempotency_key      uuid not null unique,
  created_at           timestamptz not null default now(),
  updated_at           timestamptz not null default now()
);

comment on table public.orders is
  'Customer orders. Written only by place_order(); no direct API access (RLS, no policies).';

create trigger orders_set_updated_at
  before update on public.orders
  for each row execute function public.set_updated_at();

create index orders_user_id_idx on public.orders (user_id) where user_id is not null;


-- -----------------------------------------------------------------------------
-- 2. Order items
-- -----------------------------------------------------------------------------
create table public.order_items (
  id            bigint generated always as identity primary key,
  order_id      bigint not null references public.orders (id) on delete cascade,
  -- restrict: a product that has been ordered can't be deleted, only hidden (US-29 AC2)
  product_id    bigint not null references public.products (id) on delete restrict,
  -- Name and price are copied at the time of the order, so later edits to the
  -- product never change past orders (US-28 AC1).
  product_name  text not null,
  unit_price    numeric(10, 2) not null check (unit_price > 0),
  quantity      integer not null check (quantity between 1 and 10),
  line_total    numeric(10, 2) not null check (line_total > 0),
  constraint order_items_one_line_per_product unique (order_id, product_id),
  constraint order_items_line_total_matches check (line_total = unit_price * quantity)
);

comment on table public.order_items is
  'Lines of an order, with the name and price paid at the time of the order.';

-- Postgres does not index foreign keys automatically.
create index order_items_order_id_idx   on public.order_items (order_id);
create index order_items_product_id_idx on public.order_items (product_id);


-- -----------------------------------------------------------------------------
-- 3. Row Level Security and privileges
-- -----------------------------------------------------------------------------
-- RLS on, and NO policies: through the API nobody can read or write these
-- tables directly. place_order() runs as its owner (security definer) and is the
-- only way in. Read policies arrive with order history (US-24) and owner
-- screens (US-32).
alter table public.orders      enable row level security;
alter table public.order_items enable row level security;

revoke all on table public.orders      from anon, authenticated;
revoke all on table public.order_items from anon, authenticated;
revoke all on sequence public.order_number_seq from anon, authenticated;


-- -----------------------------------------------------------------------------
-- 4. place_order(): the one safe way to create an order
-- -----------------------------------------------------------------------------
-- Input
--   p_customer_name, p_delivery_address, p_special_instructions : form fields
--   p_items           : JSON array like [{"product_id": 1, "quantity": 2}, ...]
--   p_idempotency_key : one UUID per checkout attempt (US-17 AC3)
--
-- Output (jsonb), one of:
--   {"status": "placed", "order": {...}, "already_placed": false|true}
--   {"status": "stock_problem", "problems": [{"product_id", "name", "requested",
--      "available", "reason": "short" | "unavailable"}]}      -- nothing saved (US-16)
--
-- Bad input (empty cart, quantity 0, name too short...) raises an error with
-- SQLSTATE 22023 (invalid_parameter_value) and nothing is saved.
create or replace function public.place_order(
  p_customer_name        text,
  p_delivery_address     text,
  p_special_instructions text,
  p_items                jsonb,
  p_idempotency_key      uuid
)
returns jsonb
language plpgsql
security definer          -- runs as the owner, so it can write orders and stock
set search_path = ''      -- NFR-SEC-12: every name below is schema-qualified
as $$
declare
  v_name         text := btrim(coalesce(p_customer_name, ''));
  v_address      text := btrim(coalesce(p_delivery_address, ''));
  v_instructions text := nullif(btrim(coalesce(p_special_instructions, '')), '');
  v_order_id     bigint;
  v_total        numeric(10, 2);
  v_problems     jsonb;
  v_line_count   integer;
begin
  -- 1. Same key as an order that already exists? Return that order (double click,
  --    page refresh, or a lost network reply). Nothing new is created.
  select o.id into v_order_id
  from public.orders o
  where o.idempotency_key = p_idempotency_key;
  if found then
    return jsonb_build_object(
      'status', 'placed',
      'already_placed', true,
      'order', public.order_summary(v_order_id)
    );
  end if;

  -- 2. Check the form fields (the app checks too, but the database must not trust it).
  if p_idempotency_key is null then
    raise exception 'A checkout key is required.' using errcode = '22023';
  end if;
  if char_length(v_name) not between 2 and 80 then
    raise exception 'Please enter a name between 2 and 80 characters.' using errcode = '22023';
  end if;
  if char_length(v_address) not between 5 and 300 then
    raise exception 'Please enter a delivery address between 5 and 300 characters.'
      using errcode = '22023';
  end if;
  if v_instructions is not null and char_length(v_instructions) > 500 then
    raise exception 'Special instructions can be at most 500 characters.' using errcode = '22023';
  end if;

  -- 3. Check the cart lines.
  if p_items is null or jsonb_typeof(p_items) <> 'array' then
    raise exception 'The cart must be a list of items.' using errcode = '22023';
  end if;

  -- Read the lines into a temporary table. "on commit drop" cleans it up; the
  -- check avoids a "relation already exists" notice on a second call in one transaction.
  if to_regclass('pg_temp.checkout_lines') is null then
    create temporary table checkout_lines (
      product_id bigint primary key,   -- primary key: the same product can't appear twice
      quantity   integer not null
    ) on commit drop;
  end if;
  truncate pg_temp.checkout_lines;

  begin
    insert into pg_temp.checkout_lines (product_id, quantity)
    select (item ->> 'product_id')::bigint, (item ->> 'quantity')::integer
    from jsonb_array_elements(p_items) as item;
  exception
    when unique_violation then
      raise exception 'Each product may appear only once in the cart.' using errcode = '22023';
    when invalid_text_representation or not_null_violation or numeric_value_out_of_range then
      raise exception 'Each cart item needs a product_id and a whole-number quantity.'
        using errcode = '22023';
  end;

  select count(*) into v_line_count from pg_temp.checkout_lines;
  if v_line_count = 0 then
    raise exception 'Your cart is empty.' using errcode = '22023';
  end if;
  if v_line_count > 20 then
    raise exception 'A cart can have at most 20 different products.' using errcode = '22023';
  end if;
  if exists (select 1 from pg_temp.checkout_lines where quantity not between 1 and 10) then
    raise exception 'Each quantity must be between 1 and 10.' using errcode = '22023';
  end if;

  -- 4. Lock the products being bought, in id order (a fixed order avoids
  --    deadlocks when two checkouts lock the same products). Another checkout
  --    for the same product waits here until this one finishes (US-18 AC3).
  perform 1
  from public.products p
  where p.id in (select l.product_id from pg_temp.checkout_lines l)
  order by p.id
  for update;

  -- 5. Re-check stock with the rows locked (US-16). Hidden or deleted products
  --    are "unavailable".
  select jsonb_agg(
           jsonb_build_object(
             'product_id', l.product_id,
             'name',       p.name,
             'requested',  l.quantity,
             'available',  coalesce(p.stock_quantity, 0),
             'reason',     case when p.id is null or not p.is_active
                                then 'unavailable' else 'short' end
           )
           order by l.product_id
         )
  into v_problems
  from pg_temp.checkout_lines l
  left join public.products p on p.id = l.product_id
  where p.id is null
     or not p.is_active
     or p.stock_quantity < l.quantity;

  if v_problems is not null then
    -- Nothing has been written yet, so returning here saves nothing (US-16 AC1).
    return jsonb_build_object('status', 'stock_problem', 'problems', v_problems);
  end if;

  -- 6. Total from CURRENT database prices, never from the app (US-17 AC4).
  select sum(p.price * l.quantity)
  into v_total
  from pg_temp.checkout_lines l
  join public.products p on p.id = l.product_id;

  -- 7. Create the order. If another call with the same key won the race between
  --    step 1 and here, the unique key stops a second order; return the first.
  begin
    insert into public.orders (
      order_number, user_id, customer_name, delivery_address,
      special_instructions, total, idempotency_key
    )
    values (
      'CO-' || to_char(now() at time zone 'utc', 'YYYYMMDD') || '-'
            || lpad(nextval('public.order_number_seq')::text, 4, '0'),
      auth.uid(),   -- null for guests
      v_name, v_address, v_instructions, v_total, p_idempotency_key
    )
    returning id into v_order_id;
  exception when unique_violation then
    select o.id into v_order_id
    from public.orders o
    where o.idempotency_key = p_idempotency_key;
    return jsonb_build_object(
      'status', 'placed',
      'already_placed', true,
      'order', public.order_summary(v_order_id)
    );
  end;

  insert into public.order_items (order_id, product_id, product_name, unit_price, quantity, line_total)
  select v_order_id, p.id, p.name, p.price, l.quantity, p.price * l.quantity
  from pg_temp.checkout_lines l
  join public.products p on p.id = l.product_id;

  -- 8. Deduct stock (US-18 AC1). The check constraint stock_quantity >= 0 is a
  --    second safety net: if it ever failed, the whole order would roll back.
  update public.products p
  set stock_quantity = p.stock_quantity - l.quantity
  from pg_temp.checkout_lines l
  where p.id = l.product_id;

  return jsonb_build_object(
    'status', 'placed',
    'already_placed', false,
    'order', public.order_summary(v_order_id)
  );
end;
$$;

comment on function public.place_order(text, text, text, jsonb, uuid) is
  'Creates an order, re-checks stock and deducts it, all in one transaction (US-16 to US-18).';


-- -----------------------------------------------------------------------------
-- 5. order_summary(): the confirmation data returned by place_order
-- -----------------------------------------------------------------------------
-- Internal helper only. It is NOT callable through the API, because it would let
-- anyone read any order by guessing ids.
create or replace function public.order_summary(p_order_id bigint)
returns jsonb
language sql
stable
security definer
set search_path = ''
as $$
  select jsonb_build_object(
    'id',                   o.id,
    'order_number',         o.order_number,
    'created_at',           o.created_at,
    'status',               o.status,
    'customer_name',        o.customer_name,
    'delivery_address',     o.delivery_address,
    'special_instructions', o.special_instructions,
    'total',                o.total,
    'items', (
      select coalesce(jsonb_agg(
               jsonb_build_object(
                 'product_id',   i.product_id,
                 'product_name', i.product_name,
                 'unit_price',   i.unit_price,
                 'quantity',     i.quantity,
                 'line_total',   i.line_total
               )
               order by i.id
             ), '[]'::jsonb)
      from public.order_items i
      where i.order_id = o.id
    )
  )
  from public.orders o
  where o.id = p_order_id;
$$;


-- -----------------------------------------------------------------------------
-- 6. Who may call what
-- -----------------------------------------------------------------------------
-- Postgres lets everyone (PUBLIC) execute new functions by default. Remove that,
-- then allow only what the app needs.
revoke execute on function public.order_summary(bigint) from public, anon, authenticated;
revoke execute on function public.place_order(text, text, text, jsonb, uuid)
  from public, anon, authenticated;

-- TEMPORARY: anon is allowed until sign-in exists (see the header). Then remove anon.
grant execute on function public.place_order(text, text, text, jsonb, uuid)
  to anon, authenticated;
