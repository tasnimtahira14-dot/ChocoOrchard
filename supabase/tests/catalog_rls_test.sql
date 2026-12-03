-- =============================================================================
-- Database tests: catalog security rules and constraints (NFR-MAINT-07)
-- Stories: US-01, US-02 · Migration: 20261203000100_catalog_categories_products.sql
--
-- Run against a LOCAL or TEST database (never the class demo project), after the
-- migration and seed:
--     psql "$TEST_DATABASE_URL" -v ON_ERROR_STOP=1 -f supabase/tests/catalog_rls_test.sql
-- Each check raises an error if it fails. Everything runs inside one transaction
-- that is rolled back at the end, so the data is not changed.
-- =============================================================================

begin;

-- ---------------------------------------------------------------------------
-- 1. RLS is switched on, and the view respects it
-- ---------------------------------------------------------------------------
do $$
begin
  if exists (
    select 1 from pg_class
    where oid in ('public.categories'::regclass, 'public.products'::regclass)
      and not relrowsecurity
  ) then
    raise exception 'FAIL: RLS is not enabled on categories/products';
  end if;

  if not exists (
    select 1 from pg_class
    where oid = 'public.category_summaries'::regclass
      and 'security_invoker=on' = any (reloptions)
  ) then
    raise exception 'FAIL: category_summaries must be security_invoker';
  end if;
  raise notice 'PASS 1: RLS on, view is security_invoker';
end $$;

-- ---------------------------------------------------------------------------
-- 2. Hide one product (as the database owner) to test what shoppers see
-- ---------------------------------------------------------------------------
update public.products set is_active = false where sku = 'CO-RAS';

-- ---------------------------------------------------------------------------
-- 3. Guest (anon): reads active products only
-- ---------------------------------------------------------------------------
set local role anon;

do $$
declare
  visible integer;
  berries integer;
begin
  select count(*) into visible from public.products;
  if visible <> 12 then
    raise exception 'FAIL: anon should see 12 active products, saw %', visible;
  end if;

  if exists (select 1 from public.products where sku = 'CO-RAS') then
    raise exception 'FAIL: anon can see a hidden product';
  end if;

  select product_count into berries from public.category_summaries where slug = 'berries';
  if berries <> 2 then
    raise exception 'FAIL: Berries count should be 2 for anon, got %', berries;
  end if;

  if (select count(*) from public.categories) <> 7 then
    raise exception 'FAIL: anon should see all 7 categories';
  end if;
  raise notice 'PASS 3: anon sees only active products; counts follow RLS';
end $$;

-- Guests can't write. Each attempt must fail with "permission denied" (42501).
do $$
begin
  begin
    insert into public.products (sku, name, flavor, category_id, short_description,
                                 price, image_path, image_alt, allergens)
    values ('CO-HAX', 'Hacked', 'Hack', 1, 'Should never be saved.', 1, 'x', 'xxxxxxxxxx', array['Milk']);
    raise exception 'FAIL: anon could insert a product';
  exception when insufficient_privilege then null;
  end;

  begin
    update public.products set price = 0.01 where sku = 'CO-MAN';
    raise exception 'FAIL: anon could update a product';
  exception when insufficient_privilege then null;
  end;

  begin
    delete from public.categories where slug = 'vine';
    raise exception 'FAIL: anon could delete a category';
  exception when insufficient_privilege then null;
  end;
  raise notice 'PASS 3b: anon cannot insert, update or delete';
end $$;

reset role;

-- ---------------------------------------------------------------------------
-- 4. Signed-in user (authenticated): same read rules, still no writes
-- ---------------------------------------------------------------------------
set local role authenticated;

do $$
begin
  if (select count(*) from public.products) <> 12 then
    raise exception 'FAIL: authenticated should see 12 active products';
  end if;

  begin
    update public.products set stock_quantity = 999 where sku = 'CO-MAN';
    raise exception 'FAIL: authenticated could change stock';
  exception when insufficient_privilege then null;
  end;
  raise notice 'PASS 4: authenticated reads active only and cannot change stock';
end $$;

reset role;

-- ---------------------------------------------------------------------------
-- 5. Constraints protect the data even for the database owner
-- ---------------------------------------------------------------------------
do $$
begin
  begin
    update public.products set stock_quantity = -1 where sku = 'CO-MAN';
    raise exception 'FAIL: stock went below zero';
  exception when check_violation then null;
  end;

  begin
    update public.products set price = 0 where sku = 'CO-MAN';
    raise exception 'FAIL: price of 0 was accepted';
  exception when check_violation then null;
  end;

  begin
    update public.products set sku = 'mango' where sku = 'CO-MAN';
    raise exception 'FAIL: badly formatted SKU was accepted';
  exception when check_violation then null;
  end;

  begin
    delete from public.categories where slug = 'tropical';
    raise exception 'FAIL: a category with products was deleted';
  exception when foreign_key_violation then null;
  end;
  raise notice 'PASS 5: constraints block bad stock, price, SKU and orphaned products';
end $$;

rollback;
