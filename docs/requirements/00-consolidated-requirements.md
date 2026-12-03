# 00 — Consolidated Requirements

> **Classroom demo only.** No real payments are taken and no real emails are sent.

| | |
|---|---|
| Project | ChocoOrchard — online store for fruit-shaped chocolates |
| Purpose | Training project: a complete, realistic e-commerce app that learners can study and build |
| Stack | Streamlit (UI) · Supabase (Postgres, Auth, Storage) · Streamlit Community Cloud (hosting) |
| Version | 2.0 — December 2026 |

| Document | Contents | Audience |
|---|---|---|
| **00 Consolidated** (this file) | Summary, data model, traceability, open questions | Everyone — start here |
| [01 Product Features & User Stories](01-product-features-user-stories.md) | Catalog, roles, 11 epics, 43 stories with acceptance criteria, demo accounts | Product owner, developers, testers |
| [02 UI/UX Requirements](02-ui-ux-requirements.md) | Vision analysis, honest product presentation, design tokens, sitemap, flows, screens S1–S16, Streamlit limits, designer deliverables | Designer, developers |
| [03 Non-Functional Requirements](03-non-functional-requirements.md) | 130 requirements: sign-in, security and RLS, privacy and child safety, data integrity, performance, deployment | Developers, testers, trainer |

---

## 1. Product and Vision

ChocoOrchard sells **peach-sized chocolates shaped like fruit**: a crunchy chocolate shell, a soft chocolate mousse and a fruit purée center. *It looks like the fruit and tastes like the fruit.* 13 flavors in 7 categories (Berries, Tropical, Orchard, Citrus, Melons, Vine, Exotic).

**UI vision:** *"Professional, yet gamified. It should create interest to buy the product and make the product look healthy."*

How the documents interpret it:

| Vision | Means | Does not mean |
|---|---|---|
| Professional | Clean, trustworthy shop; honest prices and stock | Cold or dense |
| Gamified | Optional **Flavor Passport**: stamps for exploring flavors and learning about fruit | Rewards for spending, streaks, timers, leaderboards |
| Create interest | Curiosity: appetizing photos, "What's inside" layers, fruit stories | Pressure, fake scarcity, fake urgency |
| Look healthy | Fresh, natural, **transparent**: real fruit, visible ingredients, nutrition and sugar | Health claims ("healthy", "guilt-free", "superfood") |

## 2. Goals

1. A full shop flow for learning: browse, search, cart, checkout without a card, inventory deduction, saved (not sent) emails, accounts and an owner area.
2. Real security practice: Supabase Auth, Row Level Security, no secrets in Git, server-side order checks.
3. Safe and suitable for mixed-age classes, including minors: fake data only, no tracking, ethical gamification, no health claims.
4. Small enough to build and deploy on free tiers in a course.

## 3. Roles

| Role | Summary |
|---|---|
| Guest | Browse, search, session cart, try the Passport |
| Customer | Plus checkout, order history, saved emails, saved stamps |
| Owner | Plus products, stock, orders, customers, saved emails (created by seed script only) |

## 4. Features Summary

| Epic | Key stories | Priority | Highlights |
|---|---|---|---|
| E1 Browse | US-01 – 04 | Must | Home, categories, all products, sort |
| E2 Search | US-05 – 06 | Must | Partial, case-insensitive; helpful empty state |
| E3 Product detail | US-07 – 09, 37 | Must | Layers view, ingredients, allergens, **nutrition and sugar per piece** |
| E4 Cart | US-10 – 13 | Must | Stock limits, live price/stock check, saved cart |
| E5 Checkout | US-14 – 16 | Must | Sign in, made-up shipping details, **no card**, stock re-check |
| E6 Order & inventory | US-17 – 19 | Must | One transaction, **no overselling, no double orders** |
| E7 Saved email | US-20 – 21 | Must / Should | Saved to `outbox` table, **never sent** |
| E8 Account | US-22 – 25 | Must / Should | Register, sign in/out, order history |
| E9 Owner: products | US-26 – 31 | Must | Protected area, product CRUD, stock, low-stock alert |
| E10 Owner: orders | US-32 – 36 | Must / Should | Order status, cancel returns stock, customers, dashboard |
| E11 Flavor Passport | US-G1 – G6 | Should / Could | 13 stamps for exploring, layer explorer, quiz, collections, can be turned off |

**Totals:** 43 stories — 27 Must, 12 Should, 4 Could.

## 5. Core Flow

```
Home → Shop / Search → Product detail → Add to cart → Cart
 → Checkout (sign in if guest; no card)
 → place_order(): re-check stock → save order + items → reduce stock → save outbox email   [one transaction]
 → Order confirmation (no game rewards for buying)
```

## 6. UI/UX Summary (→ doc 02)

- **Look:** light cream background `#FBF7F0`, chocolate `#4A2C1A` for headings and buttons, leaf green `#2F6B3F` for fresh/information, honey gold `#B7791F` for Passport elements (icons and large text only). Flavor colors only on tags and stamps.
- **Type:** serif headings (Fraunces/Playfair), sans body (Inter); must still look right in Streamlit's default font.
- **Honest presentation:** real or clearly labelled images, real size, realistic cut-open view, visible allergens and nutrition, no health claims, stock labels only from real data.
- **Screens:** S1 Home · S2 Shop · S3 Search · S4 Product · S5 Cart · S6 Checkout · S7 Confirmation · S8 Sign in · S9 My Account · S10 Flavor Passport · S11–S15 Owner · S16 System states.
- **Built with Streamlit components only**; doc 02 §10 lists what is and isn't possible.

## 7. Non-Functional Summary (→ doc 03)

| Area | Highlights |
|---|---|
| Authentication | Supabase Auth; 8+ characters with a letter and number; generic errors; tokens only in session state; email confirmation off (documented exception) |
| Security | Publishable key only in the app; secret key only in teacher scripts; secrets git-ignored and scanned; **RLS on every table**; role column protected; prices computed in the database; no user HTML; no per-user data in Streamlit cache |
| Privacy & child safety | Made-up details only; minimal fields; no tracking, public content or real emails; age-appropriate content; reset after class |
| Data integrity | `stock_quantity >= 0`; conditional stock update; race test; idempotency key; price snapshot on order items |
| Performance | ~30 concurrent users; pages < 3–5 s after wake-up; public catalog cached 60 s |
| Reliability | Friendly errors; outbox in the database (cloud files are temporary); seed/reset script |
| Maintainability | Pages → services → Supabase; Ruff; unit, integration and RLS tests; migrations only |
| Deployment | Local, test and demo environments; Streamlit Community Cloud; before/after-class checklist |

## 8. Data Model (logical)

| Table | Purpose | Key fields |
|---|---|---|
| `profiles` | One row per auth user | id (= auth user id), full_name, phone, role (`customer`/`owner`), show_game, is_active |
| `categories` | Fruit categories | id, name, sort_order |
| `products` | Chocolates | id, sku, name, flavor, category_id, descriptions, price, stock_quantity, images + alt text, ingredients, allergens, nutrition fields, weight_grams, fruit_content_text, storage_text, fruit_story, tags, is_active, timestamps |
| `cart_items` | Saved carts | user_id, product_id, quantity |
| `orders` | Orders | id, order_number, user_id, status, shipping fields, total, idempotency_key (unique), created_at |
| `order_items` | Order lines | order_id, product_id, name_snapshot, unit_price, quantity |
| `outbox` | Saved confirmation emails | id, order_id, user_id, to_email, subject, text_body, html_body, status, created_at |
| `passport_stamps` | Explored flavors | user_id, product_id, collected_at (unique per user + product) |
| `audit_log` | Owner changes | id, actor_id, action, entity, entity_id, before, after, created_at |

Key database functions: `place_order(cart_items, shipping, idempotency_key)` (one transaction for the whole order) and `get_cart()` (the caller's cart lines with name, current price, stock and status, including hidden products).

## 9. Key Acceptance Criteria

1. Search "berry" returns 3 products.
2. Ordering 2 Mango changes stock 50 → 48; two people ordering the last item → exactly one succeeds.
3. Double-clicking **Place order** creates one order.
4. Confirmation shows the order number; the email is saved in `outbox`; nothing is sent.
5. No card fields anywhere; checkout asks for made-up details.
6. Customer A can't see Customer B's orders, even with a direct API call; a customer can't open owner pages or change their role.
7. Every product page shows allergens, nutrition and sugar per piece; no health claims anywhere.
8. Passport stamps come from exploring, never from buying; the Passport can be turned off.
9. No keys in Git history; the app works with the publishable key only.

## 10. Traceability

| Feature | Stories (doc 01) | Screens (doc 02) | Key NFRs (doc 03) |
|---|---|---|---|
| Browse & search | US-01 – 06 | S1, S2, S3 | NFR-PERF-01, 02, 05; NFR-SEC-22 |
| Product detail | US-07 – 09, 37 | S4 | NFR-PRIV-10; NFR-UX-04 |
| Cart | US-10 – 13 | S5 | NFR-DATA-05 |
| Checkout & order | US-14 – 19 | S6, S7 | NFR-SEC-11, 18; NFR-DATA-01 – 10 |
| Saved email | US-20 – 21 | S7, S9, S15 | NFR-PRIV-07; NFR-REL-03, 04 |
| Account | US-22 – 25 | S8, S9 | NFR-AUTH-01 – 13; NFR-PRIV-01 – 04 |
| Owner area | US-26 – 36 | S11 – S15 | NFR-SEC-07 – 14, 19; NFR-LOG-04 |
| Flavor Passport | US-G1 – G6 | S1, S4, S9, S10 | NFR-PRIV-09; NFR-DATA-15 |
| System states | — | S16 | NFR-REL-01, 02; NFR-SEC-20 |

## 11. Scope

**In scope:** everything in §4, seed data (13 products, 7 categories, 3 demo accounts), deployment guide and teacher checklist.

**Out of scope:** real payments, real emails, taxes and shipping costs, discounts, reviews, staff accounts, social sign-in, MFA, multiple languages and currencies.

## 12. Open Questions

| # | Question | Default if not answered |
|---|---|---|
| Q1 | Real nutrition values, or labelled demo values? | Labelled demo values |
| Q2 | Is order cancellation (US-33) needed for the first demo? | Should; build last |

## 13. Suggested Build Order

1. Supabase schema, RLS, `place_order`, seed data.
2. Auth: register, sign in/out, owner check.
3. Browse, search, product detail.
4. Cart and checkout, confirmation, outbox.
5. Owner area.
6. Flavor Passport.
7. Tests (unit, integration, RLS), deployment and teacher checklist.
