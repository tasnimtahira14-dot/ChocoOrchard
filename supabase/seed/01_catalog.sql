-- =============================================================================
-- Seed: catalog — 7 categories and 13 fruit-shaped chocolates (doc 01 §1.1, §1.2)
-- Run AFTER the migration 20261203000100_catalog_categories_products.sql.
--
-- Safe to run again: "on conflict ... do update" resets each row to these values
-- (handy for the before/after-class reset). It never deletes rows.
--
-- All prices, stock levels and descriptions are DEMO values. Descriptions follow
-- doc 02 §4.3: no health claims, only true statements about the product.
-- Images: upload files with these paths to the 'product-images' bucket. Until
-- then the app shows a placeholder.
-- =============================================================================

begin;

-- -----------------------------------------------------------------------------
-- Categories
-- -----------------------------------------------------------------------------
insert into public.categories (slug, name, sort_order, image_path, image_alt)
values
  ('berries',  'Berries',  1, 'categories/berries.webp',  'Strawberry, raspberry and blueberry chocolates'),
  ('tropical', 'Tropical', 2, 'categories/tropical.webp', 'Mango, coconut and banana chocolates'),
  ('orchard',  'Orchard',  3, 'categories/orchard.webp',  'Peach, cherry and green apple chocolates'),
  ('citrus',   'Citrus',   4, 'categories/citrus.webp',   'Orange-shaped chocolate'),
  ('melons',   'Melons',   5, 'categories/melons.webp',   'Watermelon-shaped chocolate'),
  ('vine',     'Vine',     6, 'categories/vine.webp',     'Grape-shaped chocolate'),
  ('exotic',   'Exotic',   7, 'categories/exotic.webp',   'Dragon fruit-shaped chocolate')
on conflict (slug) do update set
  name       = excluded.name,
  sort_order = excluded.sort_order,
  image_path = excluded.image_path,
  image_alt  = excluded.image_alt;

-- -----------------------------------------------------------------------------
-- Products
-- -----------------------------------------------------------------------------
-- category_id is looked up by slug, so this file doesn't depend on generated ids.
-- Dragon Fruit (8 = low stock) and Green Apple (0 = out of stock) are on purpose,
-- so the class can see those states.
insert into public.products
  (sku, name, flavor, category_id, short_description, price, stock_quantity,
   image_path, image_alt, allergens, is_staff_pick, is_active)
select
  v.sku, v.name, v.flavor, c.id, v.short_description, v.price, v.stock_quantity,
  v.image_path, v.image_alt, v.allergens, v.is_staff_pick, true
from (values
  ('CO-MAN', 'Mango Delight',      'Mango',        'tropical',
   'Mango-shaped chocolate shell, soft chocolate mousse and a mango purée center.',
   6.99, 50, 'products/mango.webp',
   'Mango-shaped chocolate with a yellow-orange shell',              array['Milk','Soy'],            true),
  ('CO-STR', 'Strawberry Kiss',    'Strawberry',   'berries',
   'Strawberry-shaped chocolate shell, soft chocolate mousse and a strawberry jam center.',
   5.99, 60, 'products/strawberry.webp',
   'Strawberry-shaped chocolate with a red shell and green top',     array['Milk','Soy'],            true),
  ('CO-PEA', 'Peach Blossom',      'Peach',        'orchard',
   'Peach-shaped chocolate shell, soft chocolate mousse and a peach purée center.',
   6.49, 50, 'products/peach.webp',
   'Peach-shaped chocolate with a blush-orange shell',               array['Milk','Soy'],            true),
  ('CO-ORA', 'Orange Zest',        'Orange',       'citrus',
   'Orange-shaped chocolate shell, soft chocolate mousse and an orange purée center.',
   5.99, 45, 'products/orange.webp',
   'Orange-shaped chocolate with a dimpled orange shell',            array['Milk','Soy'],            false),
  ('CO-COC', 'Coconut Cloud',      'Coconut',      'tropical',
   'Coconut-shaped chocolate shell, soft chocolate mousse and a coconut cream center.',
   6.99, 40, 'products/coconut.webp',
   'Coconut-shaped chocolate with a brown shell',                    array['Milk','Soy','Coconut'],  false),
  ('CO-RAS', 'Raspberry Ruby',     'Raspberry',    'berries',
   'Raspberry-shaped chocolate shell, soft chocolate mousse and a raspberry jam center.',
   6.49, 40, 'products/raspberry.webp',
   'Raspberry-shaped chocolate with a deep pink shell',              array['Milk','Soy'],            false),
  ('CO-BAN', 'Banana Bliss',       'Banana',       'tropical',
   'Banana-shaped chocolate shell, soft chocolate mousse and a banana purée center.',
   5.49, 55, 'products/banana.webp',
   'Banana-shaped chocolate with a yellow shell',                    array['Milk','Soy'],            false),
  ('CO-WAT', 'Watermelon Splash',  'Watermelon',   'melons',
   'Mini watermelon-shaped chocolate shell, soft chocolate mousse and a watermelon purée center.',
   6.99, 35, 'products/watermelon.webp',
   'Round chocolate with a striped green shell like a small watermelon', array['Milk','Soy'],        false),
  ('CO-CHE', 'Cherry Charm',       'Cherry',       'orchard',
   'Cherry-pair-shaped chocolate shell, soft chocolate mousse and a cherry jam center.',
   6.49, 50, 'products/cherry.webp',
   'Two cherry-shaped chocolates joined by a stem, with dark red shells', array['Milk','Soy'],       true),
  ('CO-BLU', 'Blueberry Burst',    'Blueberry',    'berries',
   'Blueberry-cluster-shaped chocolate shell, soft chocolate mousse and a blueberry jam center.',
   6.49, 45, 'products/blueberry.webp',
   'Chocolate shaped like a cluster of blueberries, with a blue shell', array['Milk','Soy'],         false),
  ('CO-GRA', 'Grape Gem',          'Grape',        'vine',
   'Grape-bunch-shaped chocolate shell, soft chocolate mousse and a grape purée center.',
   5.99, 45, 'products/grape.webp',
   'Chocolate shaped like a bunch of purple grapes',                 array['Milk','Soy'],            false),
  ('CO-DRA', 'Dragon Fruit Dream', 'Dragon fruit', 'exotic',
   'Dragon fruit-shaped chocolate shell, soft chocolate mousse and a dragon fruit purée center.',
   7.99,  8, 'products/dragon-fruit.webp',
   'Dragon fruit-shaped chocolate with a pink shell and green tips', array['Milk','Soy'],            false),
  ('CO-GAP', 'Green Apple Crisp',  'Green apple',  'orchard',
   'Green apple-shaped chocolate shell, soft chocolate mousse and a green apple purée center.',
   5.99,  0, 'products/green-apple.webp',
   'Green apple-shaped chocolate with a bright green shell',         array['Milk','Soy'],            false)
) as v(sku, name, flavor, category_slug, short_description, price, stock_quantity,
       image_path, image_alt, allergens, is_staff_pick)
join public.categories c on c.slug = v.category_slug
on conflict (sku) do update set
  name              = excluded.name,
  flavor            = excluded.flavor,
  category_id       = excluded.category_id,
  short_description = excluded.short_description,
  price             = excluded.price,
  stock_quantity    = excluded.stock_quantity,
  image_path        = excluded.image_path,
  image_alt         = excluded.image_alt,
  allergens         = excluded.allergens,
  is_staff_pick     = excluded.is_staff_pick,
  is_active         = true;

commit;
