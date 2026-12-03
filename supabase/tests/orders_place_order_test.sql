-- =============================================================================
-- Database tests: place_order(), orders and order_items (NFR-MAINT-07)
-- Stories: US-16, US-17, US-18 · Migration: 20261203000200_orders_place_order.sql
--
-- Run against a LOCAL or TEST database (never the class demo project), after both
-- migrations and the catalog seed:
--     psql "$TEST_DATABASE_URL" -v ON_ERROR_STOP=1 -f supabase/tests/orders_place_order_test.sql
-- Each check raises an error if it fails. Everything runs inside one transaction
-- that is rolled back at the end, so the data is not changed.
-- =============================================================================

begin;

-- Known starting stock for the products used below.
update public.products set stock_quantity = 50, is_active = true where sku = 'CO-MAN';
update public.products set stock_quantity = 8,  is_active = true where sku = 'CO-DRA';
update public.products set stock_quantity = 0,  is_active = true where sku = 'CO-GAP';
update public.products set stock_quantity = 40, is_active = false where sku = 'CO-RAS';

-- ---------------------------------------------------------------------------
-- 1. RLS is on, and guests can't touch the tables directly
-- ---------------------------------------------------------------------------
do $$
begin
  if exists (
    select 1 from pg_class
    where oid in ('public.orders'::regclass, 'public.order_items'::regclass)
      and not relrowsecurity
  ) then
    raise exception 'FAIL: RLS is not enabled on orders/order_items';
  end if;
  raise notice 'PASS 1: RLS on for orders and order_items';
end $$;

set local role anon;

do $$
begin
  begin
    perform 1 from public.orders;
    raise exception 'FAIL: anon could read orders';
  exception when insufficient_privilege then null;
  end;

  begin
    insert into public.orders (order_number, customer_name, delivery_address, total, idempotency_key)
    values ('CO-20261203-9999', 'Hacker', '1 Fake Street', 1, gen_random_uuid());
    raise exception 'FAIL: anon could insert an order';
  exception when insufficient_privilege then null;
  end;

  begin
    perform public.order_summary(1);
    raise exception 'FAIL: anon could call order_summary';
  exception when insufficient_privilege then null;
  end;
  raise notice 'PASS 1b: anon has no direct access to orders, items or order_summary';
end $$;

-- ---------------------------------------------------------------------------
-- 2. Happy path: 2 Mango + 1 Dragon Fruit (US-17, US-18 AC1)
-- ---------------------------------------------------------------------------
do $$
declare
  mango   bigint := (select id from public.products where sku = 'CO-MAN');
  dragon  bigint := (select id from public.products where sku = 'CO-DRA');
  key     uuid   := '00000000-0000-0000-0000-000000000001';
  result  jsonb;
  again   jsonb;
begin
  result := public.place_order(
    'Sam Demo', '1 Example Street, Demo Town', 'Leave at the door',
    jsonb_build_array(
      jsonb_build_object('product_id', mango,  'quantity', 2),
      jsonb_build_object('product_id', dragon, 'quantity', 1)
    ),
    key
  );

  if result ->> 'status' <> 'placed' then
    raise exception 'FAIL: expected placed, got %', result;
  end if;
  if (result -> 'order' ->> 'order_number') !~ '^CO-[0-9]{8}-[0-9]{4,}$' then
    raise exception 'FAIL: bad order number %', result -> 'order' ->> 'order_number';
  end if;
  -- 2 x 6.99 + 1 x 7.99 = 21.97, from database prices (US-17 AC4)
  if (result -> 'order' ->> 'total')::numeric <> 21.97 then
    raise exception 'FAIL: total should be 21.97, got %', result -> 'order' ->> 'total';
  end if;
  if jsonb_array_length(result -> 'order' -> 'items') <> 2 then
    raise exception 'FAIL: expected 2 order items';
  end if;
  if result -> 'order' ->> 'status' <> 'placed' then
    raise exception 'FAIL: new orders start as placed (US-17 AC2)';
  end if;
  raise notice 'PASS 2: order % placed, total 21.97', result -> 'order' ->> 'order_number';

  -- Same key again = same order, nothing new (US-17 AC3).
  again := public.place_order(
    'Sam Demo', '1 Example Street, Demo Town', null,
    jsonb_build_array(jsonb_build_object('product_id', mango, 'quantity', 2)),
    key
  );
  if (again ->> 'already_placed')::boolean is not true
     or again -> 'order' ->> 'order_number' <> result -> 'order' ->> 'order_number' then
    raise exception 'FAIL: repeating the key should return the first order, got %', again;
  end if;
  raise notice 'PASS 2b: repeated checkout key returns the same order';
end $$;

reset role;

do $$
begin
  if (select stock_quantity from public.products where sku = 'CO-MAN') <> 48 then
    raise exception 'FAIL: Mango stock should be 48 after ordering 2 (US-18 AC1)';
  end if;
  if (select stock_quantity from public.products where sku = 'CO-DRA') <> 7 then
    raise exception 'FAIL: Dragon Fruit stock should be 7';
  end if;
  if (select count(*) from public.orders) <> 1 then
    raise exception 'FAIL: exactly one order should exist after the repeated key';
  end if;
  raise notice 'PASS 3: stock deducted once (Mango 50 -> 48, Dragon Fruit 8 -> 7)';
end $$;

-- ---------------------------------------------------------------------------
-- 4. Stock problems: nothing saved, every short line named (US-16 AC1)
-- ---------------------------------------------------------------------------
set local role anon;

do $$
declare
  mango  bigint := (select id from public.products where sku = 'CO-MAN');
  dragon bigint := (select id from public.products where sku = 'CO-DRA');
  apple  bigint := (select id from public.products where sku = 'CO-GAP');
  result jsonb;
begin
  result := public.place_order(
    'Sam Demo', '1 Example Street, Demo Town', null,
    jsonb_build_array(
      jsonb_build_object('product_id', mango,  'quantity', 1),
      jsonb_build_object('product_id', dragon, 'quantity', 9),   -- only 7 left
      jsonb_build_object('product_id', apple,  'quantity', 1)    -- out of stock
    ),
    '00000000-0000-0000-0000-000000000002'
  );
  if result ->> 'status' <> 'stock_problem' then
    raise exception 'FAIL: expected stock_problem, got %', result;
  end if;
  if jsonb_array_length(result -> 'problems') <> 2 then
    raise exception 'FAIL: expected 2 problem lines, got %', result -> 'problems';
  end if;
  if not (result -> 'problems' @> '[{"name": "Dragon Fruit Dream", "available": 7, "reason": "short"}]') then
    raise exception 'FAIL: Dragon Fruit should be reported with 7 available: %', result -> 'problems';
  end if;
  raise notice 'PASS 4: short lines reported, order refused';
end $$;

-- Hidden products are "unavailable", even though anon can't read them directly.
do $$
declare
  result jsonb;
begin
  result := public.place_order(
    'Sam Demo', '1 Example Street, Demo Town', null,
    jsonb_build_array(jsonb_build_object(
      'product_id', 999999, 'quantity', 1)),
    '00000000-0000-0000-0000-000000000003'
  );
  if result -> 'problems' -> 0 ->> 'reason' <> 'unavailable' then
    raise exception 'FAIL: unknown product should be unavailable, got %', result;
  end if;
  raise notice 'PASS 4b: unknown product reported as unavailable';
end $$;

reset role;

do $$
begin
  if (select count(*) from public.orders) <> 1 then
    raise exception 'FAIL: refused orders must not be saved';
  end if;
  if (select stock_quantity from public.products where sku = 'CO-MAN') <> 48 then
    raise exception 'FAIL: refused order changed Mango stock';
  end if;
  raise notice 'PASS 5: refused orders saved nothing and changed no stock';
end $$;

-- ---------------------------------------------------------------------------
-- 6. Bad input is rejected with SQLSTATE 22023
-- ---------------------------------------------------------------------------
do $$
declare
  mango bigint := (select id from public.products where sku = 'CO-MAN');
  cases jsonb[] := array[
    jsonb_build_object('name', 'A',        'items', jsonb_build_array(jsonb_build_object('product_id', mango, 'quantity', 1))),
    jsonb_build_object('name', 'Sam Demo', 'items', '[]'::jsonb),
    jsonb_build_object('name', 'Sam Demo', 'items', jsonb_build_array(jsonb_build_object('product_id', mango, 'quantity', 0))),
    jsonb_build_object('name', 'Sam Demo', 'items', jsonb_build_array(jsonb_build_object('product_id', mango, 'quantity', 11))),
    jsonb_build_object('name', 'Sam Demo', 'items', jsonb_build_array(jsonb_build_object('product_id', mango, 'quantity', 'two'))),
    jsonb_build_object('name', 'Sam Demo', 'items', jsonb_build_array(
        jsonb_build_object('product_id', mango, 'quantity', 1),
        jsonb_build_object('product_id', mango, 'quantity', 1)))
  ];
  c jsonb;
begin
  foreach c in array cases loop
    begin
      perform public.place_order(c ->> 'name', '1 Example Street, Demo Town', null,
                                 c -> 'items', gen_random_uuid());
      raise exception 'FAIL: bad input was accepted: %', c;
    exception when invalid_parameter_value then null;
    end;
  end loop;
  raise notice 'PASS 6: % kinds of bad input rejected', array_length(cases, 1);
end $$;

rollback;
