# 01 — Product Features & User Stories

> **Classroom demo only.** No real payments are taken and no real emails are sent.
> **Stack:** Streamlit (UI) · Supabase (Postgres database, Auth, Storage).
> **Linked documents:** [00 Consolidated](00-consolidated-requirements.md) · [02 UI/UX](02-ui-ux-requirements.md) · [03 Non-Functional](03-non-functional-requirements.md)

| | |
|---|---|
| Version | 2.0 — December 2026 |
| Stories | `US-01` … `US-37` (shop and owner) and `US-G1` … `US-G6` (Flavor Passport) |

---

## 1. Product Overview

ChocoOrchard sells **peach-sized chocolates shaped like fruit**. Each piece has three layers:

1. **Crunchy hard chocolate shell**, shaped and colored like the fruit
2. **Soft chocolate mousse**
3. **Fruit purée / jam center** that matches the flavor

**Promise:** *"It looks like the fruit — and tastes like the fruit."* It is a treat made with real fruit purée, not a health food (see doc 02 §4).

### 1.1 Flavors and categories

| Category | Flavors |
|---|---|
| Berries | Strawberry, Raspberry, Blueberry |
| Tropical | Mango, Coconut, Banana |
| Orchard | Peach, Cherry, Green Apple |
| Citrus | Orange |
| Melons | Watermelon |
| Vine | Grapes |
| Exotic | Dragon Fruit |

### 1.2 Seed catalog

| SKU | Name | Category | Price (USD, demo) | Stock |
|---|---|---|---|---|
| CO-MAN | Mango Delight | Tropical | 6.99 | 50 |
| CO-STR | Strawberry Kiss | Berries | 5.99 | 60 |
| CO-PEA | Peach Blossom | Orchard | 6.49 | 50 |
| CO-ORA | Orange Zest | Citrus | 5.99 | 45 |
| CO-COC | Coconut Cloud | Tropical | 6.99 | 40 |
| CO-RAS | Raspberry Ruby | Berries | 6.49 | 40 |
| CO-BAN | Banana Bliss | Tropical | 5.49 | 55 |
| CO-WAT | Watermelon Splash | Melons | 6.99 | 35 |
| CO-CHE | Cherry Charm | Orchard | 6.49 | 50 |
| CO-BLU | Blueberry Burst | Berries | 6.49 | 45 |
| CO-GRA | Grape Gem | Vine | 5.99 | 45 |
| CO-DRA | Dragon Fruit Dream | Exotic | 7.99 | 8 |
| CO-GAP | Green Apple Crisp | Orchard | 5.99 | 0 |

Dragon Fruit (8, low stock) and Green Apple (0, out of stock) are seeded on purpose so the class can see those states.

### 1.3 Product fields

| Field | Required | Notes |
|---|---|---|
| id, sku (unique), name, flavor, category | Yes | |
| short_description, long_description | Yes | No health claims (doc 02 §4.3) |
| price | Yes | `numeric(10,2)`, > 0 |
| stock_quantity | Yes | Integer ≥ 0 |
| image_path, image_alt | Yes | Main image (path inside the `product-images` bucket) + alt text |
| cutaway_image_path, cutaway_alt | No | "What's inside" image |
| ingredients, allergens | Yes | Allergens as a list |
| nutrition per piece: energy_kcal, sugar_g, fat_g, sat_fat_g, protein_g | Yes | Labelled "demo values" if invented |
| weight_grams, fruit_content_text, storage_text | Yes | Fruit content only if true |
| fruit_story | No | Short fruit facts for the Flavor Passport |
| is_staff_pick | Yes | Owner-chosen "Staff pick" (default false) |
| is_active | Yes | Inactive products are hidden from shoppers |

---

## 2. Roles

| Role | Who | Can do |
|---|---|---|
| **Guest** | Not signed in | Browse, search, view products, use a session cart, try the Flavor Passport |
| **Customer** | Registered, signed in | Everything a guest can, plus checkout, order history, saved emails, saved Passport stamps |
| **Owner** | Store administrator | Everything a customer can, plus the Owner area: products, stock, orders, customers, saved emails |

New sign-ups are always **customers**. Owner accounts are created only by the seed script.

---

## 3. Epics

| Epic | Feature | Priority |
|---|---|---|
| E1 | Browse (home, categories, all products, sort) | Must |
| E2 | Search | Must |
| E3 | Product detail (incl. honest product information) | Must |
| E4 | Cart | Must |
| E5 | Checkout (no credit card) | Must |
| E6 | Order and inventory | Must |
| E7 | Confirmation email (saved, not sent) | Must |
| E8 | Customer account | Must |
| E9 | Owner: products and inventory | Must |
| E10 | Owner: orders, customers, account | Must / Should |
| E11 | Flavor Passport (ethical gamification) | Should |

Priority: **Must** = needed for the demo · **Should** = important · **Could** = nice to have.
Format: *As a … I want … so that …*, with numbered acceptance criteria (AC).

---

## 4. User Stories

### E1 — Browse

**US-01 Home page** *(Must)*
As a shopper, I want an inviting home page so that I immediately understand what ChocoOrchard sells.
- AC1: I see a hero banner, "What's inside" strip, "Shop by category" tiles, Staff picks and a footer with the demo notice.
- AC2: **Shop all flavors** takes me to All products.

**US-02 Browse by category** *(Must)*
As a shopper, I want to browse by fruit category so that I can find flavors I like.
- AC1: Choosing "Berries" shows only Strawberry, Raspberry and Blueberry.
- AC2: The page title shows the category name and product count.

**US-03 View all products** *(Must)*
As a shopper, I want to see all chocolates so that I can compare them.
- AC1: All active products appear in a grid with image, name, flavor tag, price, allergen line and **Add to cart**.
- AC2: Inactive products never appear.

**US-04 Sort products** *(Should)*
As a shopper, I want to sort by price or name so that I can find what fits my budget.
- AC1: Options: Price low→high, Price high→low, Name A→Z.

### E2 — Search

**US-05 Search by keyword** *(Must)*
As a shopper, I want to search so that I can find a flavor fast.
- AC1: Search is in the header on every storefront page and runs on Enter or the search button.
- AC2: Search is case-insensitive and partial and checks name, flavor and category: "berry" returns 3 products; "MANGO" returns Mango Delight.
- AC3: Results show "N results for '…'".

**US-06 No results** *(Must)*
As a shopper, I want helpful feedback when nothing matches so that I'm not stuck.
- AC1: I see "No chocolates found" with suggested searches and a link to All products.

### E3 — Product Detail

**US-07 View product details** *(Must)*
As a shopper, I want full product information so that I know what I'm buying.
- AC1: Page shows image, name, flavor, category, price, availability, descriptions, ingredients, allergens and storage.
- AC2: A "What's inside" view shows the 3 layers (shell → mousse → fruit center) in realistic proportions.
- AC3: An unknown or inactive product shows a "We couldn't find that chocolate" page.

**US-08 Choose quantity** *(Must)*
As a shopper, I want to pick a quantity so that I can buy more than one.
- AC1: Quantity is between 1 and the lower of available stock and 10.
- AC2: When stock = 0, "Out of stock" shows and **Add to cart** is disabled.

**US-09 Related products** *(Should)*
As a shopper, I want to see similar flavors so that I can discover more.
- AC1: Up to 4 active products from the same category, excluding the current one.

**US-37 Nutrition and fruit content** *(Must)*
As a shopper, I want nutrition, sugar and fruit content per piece so that I can make an informed choice.
- AC1: The Nutrition tab shows energy, sugar, fat, saturated fat and protein per piece and per 100 g.
- AC2: Invented values are labelled "demo values".
- AC3: Fruit content is shown only as a true statement from the product data.
- AC4: The product page shows weight and a sharing note ("A big treat — great for sharing").

### E4 — Cart

**US-10 Add to cart** *(Must)*
As a shopper, I want to add chocolates to my cart so that I can buy them together.
- AC1: **Add to cart** shows a toast and updates the header cart count.
- AC2: Adding an item already in the cart increases its quantity (within US-12 limits).

**US-11 Manage cart** *(Must)*
As a shopper, I want to change quantities or remove items so that my order is right.
- AC1: Changing quantity updates line and order totals.
- AC2: **Remove** deletes the line; an empty cart shows "Your cart is empty" and **Shop all flavors**.

**US-12 Stock limit in cart** *(Must)*
As a shopper, I want to be told if I ask for more than is available so that I'm not surprised later.
- AC1: Given stock = 5, when I try quantity 6, quantity stays 5 and a message says "Only 5 left".
- AC2: Stock and prices are re-read from the database every time the cart opens; unavailable lines are marked and left out of the total.
- AC3: Cart lines are loaded through the database function `get_cart()`, which returns each line with the product name, current price, stock and a status (`ok`, `low_stock`, `out_of_stock`, `unavailable`). This lets the cart name a product the owner has hidden, even though customers can't read inactive products directly.

**US-13 Cart remembered** *(Should)*
As a customer, I want my cart saved to my account so that it's there next time I sign in.
- AC1: A guest cart lasts for the browser session (and stays when the guest signs in during that session).
- AC2: A signed-in customer's cart is saved in the database and restored at next sign-in, merged with any session cart (quantities added, capped by US-12).

### E5 — Checkout (no credit card)

**US-14 Sign in and enter shipping details** *(Must)*
As a shopper, I want to enter my delivery details so that my order can be shipped.
- AC1: A guest who clicks **Checkout** is asked to sign in or register, then returns to checkout with the same cart (the session cart is kept; this does not depend on US-13).
- AC2: Fields: full name, email, phone, address, city, postal code — all required. A note asks learners to use made-up details.
- AC3: Invalid email or empty fields show inline errors; the order is not placed.
- AC4: Name and email are pre-filled for signed-in customers.

**US-15 No payment needed** *(Must)*
As a learner using the demo, I want to check out without a card so that no real payment data is used.
- AC1: No card or payment fields exist anywhere.
- AC2: A banner says "Demo checkout — no payment or card needed."

**US-16 Stock re-check** *(Must)*
As a shopper, I want stock confirmed when I place the order so that I don't order something sold out.
- AC1: If another order took the last items, I see which item is short and how many remain, and no order is created.

### E6 — Order and Inventory

**US-17 Place order** *(Must)*
As a shopper, I want to place my order so that I get my chocolates.
- AC1: A unique order number is created, e.g. `CO-20261203-0001`.
- AC2: Order status starts as **Placed**; the cart is emptied only after success.
- AC3: Double-clicking or refreshing **Place order** creates only one order (idempotency key, NFR-DATA-07).
- AC4: Prices and totals are calculated in the database from current product prices.

**US-18 Deduct inventory** *(Must)*
As the owner, I want stock reduced automatically when orders are placed so that inventory is always correct.
- AC1: Given Mango stock = 50, when an order for 2 Mango is placed, stock = 48.
- AC2: Order, order items, stock deduction and the saved email are written together or not at all (one database function, `place_order`).
- AC3: Stock never goes below 0, even when two people order the last item at the same moment.

**US-19 Order confirmation page** *(Must)*
As a shopper, I want a confirmation so that I know my order worked.
- AC1: Shows success message, order number, date, items, total ("Demo — not charged"), shipping address, **Continue shopping** and **View my orders**.
- AC2: No game rewards or celebrations are given for buying.

### E7 — Confirmation Email (saved, not sent)

**US-20 Save confirmation email** *(Must)*
As the owner, I want the confirmation email saved but not sent so that the demo shows email content safely.
- AC1: `place_order` writes one row to the `outbox` table: to, from, subject, plain-text body, HTML body, order number, created time, status "Saved — not sent".
- AC2: The email lists greeting, order number, items, quantities, prices, total, shipping address and a demo notice.
- AC3: No email service, SMTP server or Supabase auth email is ever used.
- AC4 (local development only, optional): the same email may also be written to `emails/order-<orderNumber>.eml`. If that file write fails, the order still stands. The folder is git-ignored. (Cloud file systems are temporary — NFR-REL-04.)

**US-21 View saved emails** *(Should)*
As a user, I want to read saved confirmation emails in the app so that I can see what would have been sent.
- AC1: A customer sees the saved email for their own orders from Order history (US-24).
- AC2: The owner sees all saved emails in the Owner area.

### E8 — Customer Account

**US-22 Register** *(Must)*
As a shopper, I want to create an account so that I can check out and track orders.
- AC1: Fields: full name, email, password, confirm password.
- AC2: Email must be unique; password at least 8 characters with a letter and a number (NFR-AUTH-02).
- AC3: New accounts are always customers. Email confirmation is off for the demo.
- AC4: After registering, I am signed in and returned to where I was.

**US-23 Sign in / Sign out** *(Must)*
As a customer, I want to sign in and out so that my account is private.
- AC1: A wrong email or password shows one message: "Email or password is incorrect."
- AC2: **Sign out** is in the account menu on every page and clears the session.

**US-24 Order history** *(Should)*
As a customer, I want to see my past orders so that I can remember what I liked.
- AC1: List shows order number, date, total and status, newest first; clicking opens details and the saved email (US-21).

**US-25 Edit profile** *(Could)*
As a customer, I want to update my name, phone and password.
- AC1: Changing the password requires the current password.

### E9 — Owner: Products and Inventory

**US-26 Owner area access** *(Must)*
As the owner, I want a protected Owner area so that only I can manage the store.
- AC1: Owner pages appear in navigation only for the owner role.
- AC2: Opening an owner page directly as anyone else shows "You don't have access" and loads no data.
- AC3: Database Row Level Security enforces the same rule (NFR-SEC-07 – 11).

**US-27 Add product** *(Must)*
As the owner, I want to add a new flavor so that I can grow the catalog.
- AC1: All required fields in §1.3 are validated (unique SKU, price > 0, stock ≥ 0, image + alt text, allergens, nutrition).
- AC2: Images: JPG/PNG/WebP, ≤ 2 MB, stored in Supabase Storage.
- AC3: A new active product appears in the shop after saving.

**US-28 Edit product** *(Must)*
As the owner, I want to change price, description, image or nutrition so that information stays accurate.
- AC1: Changing a price does not change past orders (order items store the price paid).

**US-29 Deactivate / delete product** *(Must)*
As the owner, I want to hide or remove a product so that unavailable flavors aren't sold.
- AC1: Deactivate hides it from shoppers; carts show it by name as "No longer available" (via `get_cart()`, US-12 AC3); past orders are unchanged.
- AC2: Delete is only allowed if the product has no orders, and asks for confirmation.

**US-30 Update stock** *(Must)*
As the owner, I want to set stock levels so that new deliveries are reflected.
- AC1: Stock can't be set below 0; each change is recorded in the audit log.

**US-31 Low-stock alert** *(Should)*
As the owner, I want to see products with stock ≤ 10 on my dashboard so that I can restock in time.

### E10 — Owner: Orders, Customers, Account

**US-32 View orders** *(Must)*
As the owner, I want to see all orders and search by order number or email.

**US-33 Update order status** *(Should)*
As the owner, I want to move orders through Placed → Packed → Shipped → Delivered, or Cancel.
- AC1: Cancelling asks for confirmation and returns the items to stock in the same transaction, once only.
- AC2: Cancelling has no effect on Flavor Passport stamps (stamps are never linked to buying).

**US-34 View customers** *(Should)*
As the owner, I want a list of customers and the ability to deactivate an account.

**US-35 Manage owner account** *(Must)*
As the owner, I want to update my name, email and password.

**US-36 Dashboard** *(Should)*
As the owner, I want totals for orders, demo revenue, active products and low-stock items at a glance.

### E11 — Flavor Passport (ethical gamification)

**Rules for every E11 story:** stamps and badges reward **exploring and learning about the fruit**, never buying, order value, quantity or daily visits. No streaks, timers, random rewards, leaderboards, discounts or reminders. Rules are always visible. Stamps are never lost. Game elements can be turned off.

**US-G1 Flavor Passport** *(Should)*
As a shopper, I want a passport with 13 flavor stamps so that exploring flavors feels fun.
- AC1: A flavor's stamp is collected when I open both its "What's inside" view and its "Fruit story" tab.
- AC2: The Passport shows explored stamps (with date) and not-yet-explored stamps (with an **Explore** link).
- AC3: A calm toast confirms "Mango stamp collected". Buying is never required.

**US-G2 "What's inside" explorer** *(Should)*
As a shopper, I want to switch between Whole / Shell / Mousse / Fruit center so that I understand the layers.
- AC1: Each view shows an image and one factual caption.

**US-G3 Flavor Match quiz** *(Could)*
As a shopper, I want a short taste quiz so that I can find a flavor I'll enjoy.
- AC1: 3 questions (e.g. sweet or tangy); the result suggests 2–3 flavors with **View** links only.

**US-G4 Collection badges** *(Could)*
As a shopper, I want category collections (e.g. "Berry Explorer 2/3") so that I see my exploring progress.
- AC1: 7 category badges plus "Orchard Master" for all 13; each shows its rule and progress.

**US-G5 Passport for guests** *(Could)*
As a guest, I want to try the Passport without an account.
- AC1: Guest stamps last for the browser session; I'm offered, not forced, to save them by registering.
- AC2: When the guest registers or signs in during the same session, their session stamps are copied to the account (keeping the original collected time; stamps the account already has are skipped).

**US-G6 Turn game elements off** *(Should)*
As a user, I want to hide the Passport so that I can just shop.
- AC1: A setting in My Account hides the Passport page, stamps and game toasts; progress is kept.

---

## 5. Story Summary

| Priority | Stories | Count |
|---|---|---|
| Must | US-01–03, 05–08, 10–12, 14–20, 22–23, 26–30, 32, 35, 37 | 27 |
| Should | US-04, 09, 13, 21, 24, 31, 33, 34, 36, G1, G2, G6 | 12 |
| Could | US-25, G3, G4, G5 | 4 |
| **Total** | | **43** |

## 6. Demo Accounts

| Email | Role | State |
|---|---|---|
| owner@example.com | Owner | — |
| jane@example.com | Customer | One past order, 4 Passport stamps |
| sam@example.com | Customer | New, no orders |

Passwords are set by the seed script from local environment values. They are never written in the repo, docs or slides (NFR-SEC-06). All addresses use `example.com`, which never receives mail.

## 7. Out of Scope

Real payments, sending real emails, taxes and shipping calculation, discount codes, reviews and ratings, staff accounts, social sign-in, multi-factor authentication, multiple languages and currencies.
