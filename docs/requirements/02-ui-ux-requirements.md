# 02 — UI/UX Requirements (Designer Brief)

> **Demo and training app only.** No real payments are taken and no real emails are sent.
> **Audience:** the UI/UX designer who will create wireframes, the style guide and mockups.
> **Stack the designs must fit:** Streamlit (UI) + Supabase (data, sign-in, images). See §10.
> **Linked documents:** [00 Consolidated](00-consolidated-requirements.md) · [01 Product Features & User Stories](01-product-features-user-stories.md) · [03 Non-Functional Requirements](03-non-functional-requirements.md)

| | |
|---|---|
| Product | ChocoOrchard — peach-sized, fruit-shaped chocolates with a crunchy shell, chocolate mousse and a fruit purée center (13 flavors, 7 categories) |
| Vision | **"Professional, yet gamified. It should create interest to buy the product and make the product look healthy."** |
| Version | 2.0 — December 2026 |
| Story IDs | `US-01` … `US-37` and the Flavor Passport stories `US-G1` … `US-G6` all come from doc 01. |

---

## Contents

1. [Vision, word by word](#1-vision-word-by-word)
2. [Design principles](#2-design-principles)
3. [Visual direction](#3-visual-direction)
4. [How the chocolates appear in the UI (honest presentation)](#4-how-the-chocolates-appear-in-the-ui-honest-presentation)
5. [Sitemap and navigation](#5-sitemap-and-navigation)
6. [Key user flows](#6-key-user-flows)
7. [Screen-by-screen requirements (S1–S16)](#7-screen-by-screen-requirements)
8. [Accessibility and mobile](#8-accessibility-and-mobile)
9. [Content and tone](#9-content-and-tone)
10. [What Streamlit can and cannot do](#10-what-streamlit-can-and-cannot-do)
11. [Designer deliverables](#11-designer-deliverables)
12. [Traceability: screens ↔ user stories](#12-traceability-screens--user-stories)

---

## 1. Vision, Word by Word

The vision has three parts. Each part pulls in a different direction, so the designer must balance them. The table below says what each word **means** for the design and what it **does not mean**.

| Word / phrase | What it MEANS for the design | What it does NOT mean |
|---|---|---|
| **Professional** | A calm, trustworthy shop. Clear grid, consistent spacing, one primary button per screen, real prices and stock always visible, tidy owner screens that look like a business tool. | Not cold, corporate or grey. Not dense with text. Not stock-photo "business people". |
| **yet** | Professional is the base layer; game elements sit **on top** and never get in the way of shopping or checkout. | Not a 50/50 mix where the checkout feels like a game level. |
| **Gamified** | Light, optional discovery play: a **Flavor Passport** with 13 stamps, category collections, a "What's inside" layer explorer, a short **Flavor Match** quiz. Rewards are for **exploring and learning about the fruit**, shown with progress bars and friendly badges. | **Not** rewards for spending or eating more. No points per dollar, no "buy 3 to unlock", no streaks, countdowns, spin-to-win, loot boxes, leaderboards of buyers, or nagging pop-ups. Never blocks or slows a purchase. |
| **Create interest** | Make people **curious**: big appetizing product images, the "crunch → mousse → fruit" story, flavor colors, "explore" journeys, related flavors. Curiosity leads naturally to a purchase. | **Not** pressure. No fake urgency ("Only 2 left!" when it isn't true), no "12 people are viewing this", no pre-ticked upsells, no hidden costs, no guilt-trip wording on exit. |
| **to buy the product** | Every product view has a clear, easy **Add to Cart**. Short path to checkout (≤ 3 clicks from Home to cart). Price and availability always honest. | Not tricking people into buying. Not making it hard to remove items or leave. |
| **Make the product look** | Presentation: lighting, layout, color, real photography, clean white space. | Not changing what the product **is**. Looks must match reality. |
| **Healthy** | Make the product look **fresh, natural and honest**: real fruit next to the chocolate, light airy layout, green "fresh" accents, clear ingredients, **visible nutrition and sugar per piece**, "made with real fruit purée" only because the filling really is fruit purée, a gentle **sharing-size** note (a peach-sized piece is large). | **Not** health claims. Never say or imply "healthy snack", "guilt-free", "good for you", "superfood", "vitamin-rich", "counts as fruit", "low sugar" (unless true and stated with numbers). No fitness/diet imagery. No hiding sugar or allergens. It is a treat and is presented as a treat made with real fruit. |

### 1.1 One-sentence design goal

> *A clean, trustworthy chocolate shop where real fruit and honest information make the product look fresh, and a light, optional "Flavor Passport" makes exploring the 13 flavors fun — without ever pushing anyone to buy or eat more.*

### 1.2 Tensions and how to resolve them

| Tension | Resolution |
|---|---|
| Gamified vs. Professional | Game elements use the same grid, fonts and colors as the shop. Gamification lives in its own area (Passport) plus small, quiet badges on product pages. |
| Create interest vs. Ethical | Interest comes from **curiosity and beauty**, not pressure. Every "stock left" or "best seller" label must come from real data. |
| Look healthy vs. Honest | "Healthy look" is achieved with **freshness and transparency**, not claims. Nutrition and sugar are shown as clearly as the price. |
| Audience includes young learners (training org) | Gamification rewards learning about fruit, not buying candy. No targeting children with purchase pressure. Friendly, age-appropriate wording everywhere. |

---

## 2. Design Principles

| # | Principle | In practice |
|---|---|---|
| P1 | **Product first, real product** | The chocolate photo is the largest element on product screens. What you see is what is sold. |
| P2 | **Fresh, light, honest** | Lots of light background, fruit imagery, green freshness accents; ingredients, allergens and nutrition always one tap away (or visible). |
| P3 | **Play is optional** | All game elements can be hidden with one setting. Shopping works fully without them. |
| P4 | **Reward curiosity, never spending** | Stamps and badges come from exploring and learning, not from order value or quantity. |
| P5 | **No dark patterns** | No fake scarcity, fake timers, confirm-shaming, hidden fees, sneaky add-ons or forced sign-up before browsing. |
| P6 | **Short path to purchase** | Home → product → cart in ≤ 3 clicks. One clear primary action per screen. |
| P7 | **Consistent & professional** | One design system for shop, Passport and Owner area. Same components everywhere. |
| P8 | **Accessible to everyone** | WCAG 2.1 AA, readable on phones, never rely on color alone. |
| P9 | **Buildable in Streamlit** | Use the component patterns in §10. Anything outside them must be flagged as "custom" in the handoff. |

---

## 3. Visual Direction

### 3.1 Mood

**"A sunny fruit market meets a boutique chocolatier."**

- Light cream backgrounds with lots of space (fresh, clean).
- Rich chocolate brown for headings and primary buttons (premium, professional).
- Leaf green as the "fresh / real fruit / information" accent.
- Each flavor brings its own fruit color — used on images, flavor tags and Passport stamps only.
- Game elements use a warm honey-gold so they read as "reward", distinct from shopping actions.

Mood board keywords: *morning light · fresh-cut fruit · cocoa · clean shelves · paper stamps · botanical illustration · crisp*.
Avoid: *neon arcade · casino · dark moody luxury · diet/fitness · cartoon mascots*.

### 3.2 Color tokens (suggested)

These tokens are applied in `.streamlit/config.toml`. They replaced the earlier beige `#F5EBDD`, lightening the background to support the "healthy/fresh" goal. The designer may adjust values but must keep contrast ratios.

| Token | Hex | Use | Contrast note |
|---|---|---|---|
| `color.bg.page` | `#FBF7F0` | Page background (light cream) | — |
| `color.bg.surface` | `#FFFFFF` | Cards, forms | — |
| `color.bg.subtle` | `#F3EADD` | Sidebar, section bands (warm beige) | — |
| `color.primary` | `#4A2C1A` | Primary buttons, headings, links | ≈ 12:1 on page bg ✅ |
| `color.primary.hover` | `#6B4129` | Hover/pressed | ✅ |
| `color.text` | `#2B1D14` | Body text | ✅ |
| `color.text.muted` | `#6E5E50` | Captions, helper text | ≈ 6:1 ✅ |
| `color.fresh` | `#2F6B3F` | Leaf green: "Real fruit purée", ingredient/nutrition headings, success | ≈ 6:1 ✅ |
| `color.fresh.tint` | `#E6F2E8` | Background for fresh/info panels | — |
| `color.reward` | `#B7791F` | Honey gold: Passport, stamps, badges (large text/icons only) | check: use dark text on tint |
| `color.reward.tint` | `#FCF1DC` | Background for game panels | — |
| `color.border` | `#E5D9C8` | Dividers, card borders (decorative only) | Too light for input borders — form fields keep Streamlit's default borders |
| `color.warning` | `#9A5B00` | Low stock (real data only) | ✅ |
| `color.error` | `#A12B2B` | Errors, out of stock | ✅ |

**Flavor colors** (tags and stamps; always with dark text `#2B1D14` unless noted): Mango `#FFB347` · Strawberry `#F4A3A3` · Peach `#FFCBA4` · Orange `#FFAD5C` · Coconut `#EFE7DA` · Raspberry `#EE8AAE` · Banana `#FFE58A` · Watermelon `#FF9AA2` · Cherry `#B3262E` (white text) · Blueberry `#9DB4E8` · Grape `#C3A6E0` · Dragon Fruit `#F48CC8` · Green Apple `#B5DD82`.

**Streamlit mapping** (`.streamlit/config.toml` → `[theme]`): `primaryColor = color.primary`, `backgroundColor = color.bg.page`, `secondaryBackgroundColor = color.bg.subtle`, `textColor = color.text`. Other tokens are applied with small custom CSS (see §10).

### 3.3 Typography

| Style | Font (suggested) | Size / line height | Weight | Use |
|---|---|---|---|---|
| Display | **Fraunces** or Playfair Display (serif) | 40/48 (mobile 30/38) | 600 | Hero headline |
| H1 | Fraunces | 32/40 | 600 | Page titles |
| H2 | Fraunces | 24/32 | 600 | Sections |
| H3 | **Inter** or Nunito Sans (sans) | 18/26 | 600 | Card titles |
| Body | Inter | 16/24 | 400 | Text |
| Small | Inter | 14/20 | 400 | Captions, nutrition table |
| Numbers (price, XP) | Inter, tabular figures | 18–20 | 700 | Prices, counts |

- Serif headings = premium/professional; sans body = clean and readable.
- Streamlit uses its own font unless custom fonts are configured (see §10). **Design so it still looks right in a plain sans-serif.**
- Minimum body size 16px; never below 14px.

### 3.4 Icons and illustration

- **Icons:** Google **Material Symbols (Rounded)** — Streamlit supports these natively with `:material/icon_name:` in labels, page links and toasts. Examples: `shopping_cart`, `search`, `nutrition`, `eco`, `verified`, `workspace_premium` (badge), `travel_explore` (Passport), `inventory_2`, `local_shipping`.
- Emoji may be used sparingly for fruit (🍓 🥭 🍑) in tags/stamps if the designer prefers; keep one style per area.
- **Passport stamps:** flat, round, hand-drawn style illustrations of each fruit, with two states: *not yet explored* (outline, muted) and *explored* (full color + date).
- **No mascots or cartoon characters** — keeps it professional and avoids appealing directly to young children for purchases.

### 3.5 Shape, spacing, elevation

- Spacing scale: 4 · 8 · 12 · 16 · 24 · 32 · 48 px.
- Radius: 8px buttons/inputs, 12px cards, full pill for tags.
- Cards: white surface + 1px `color.border`; very soft shadow at most. (Streamlit `st.container(border=True)` gives a bordered card.)
- Content width: Streamlit "wide" layout, design for a 1200px content area.

---

## 4. How the Chocolates Appear in the UI (Honest Presentation)

"Look healthy" must never become misleading. These rules are **mandatory** and apply to every screen, banner, saved email and image.

### 4.1 Imagery rules

| # | Rule |
|---|---|
| IMG-1 | Use **photos of the actual product** (or, for the demo, illustrations clearly labelled *"Illustration"* in the caption/alt text). |
| IMG-2 | Product images show the **real size** — include a size cue on the detail page (e.g., next to a real peach or a hand, plus "about 7 cm / 140 g"). |
| IMG-3 | Show fresh fruit in an image **only if that fruit is in the filling**. No extra fruits as decoration that aren't in the product (e.g., no mint leaves or nuts unless present). |
| IMG-4 | The **cut-open "What's inside" image** must show the real proportions of shell, mousse and filling — no exaggerated filling. |
| IMG-5 | No heavy filters that change the real color of the chocolate or filling. Light retouching (dust, lighting) only. |
| IMG-6 | Same background, angle and lighting for all 13 products so they compare fairly. |
| IMG-7 | Every image has alt text describing what it shows, e.g. *"Mango-shaped chocolate cut in half: chocolate shell, mousse and orange mango purée center."* |

### 4.2 Information that must be visible

| Information | Where | Rule |
|---|---|---|
| Price | Card, detail, cart, checkout | Always visible; same price everywhere; no hidden fees. Shipping shown as "Free (demo)". |
| Stock / availability | Card, detail, cart | From real stock data only. "Only N left" shown **only** when stock ≤ 10 (the same threshold as the owner's low-stock alert, US-31). |
| Ingredients | Detail page (visible tab, first after Description) | Full list, in order. |
| Allergens | Detail page **and** a small "Contains: Milk, Soy" line on the card | Bold allergen names. |
| Nutrition per piece | Detail page | Energy, sugar, fat, saturated fat, protein **per piece** and per 100 g. Sugar shown as clearly as other values. *Demo values must be labelled "demo values".* |
| Fruit content | Detail page | Only factual statements, e.g. "Filling made with fruit purée" or "Filling contains X % fruit" if X is in the product data. Never a percentage for the whole chocolate unless that's the real number. |
| Portion note | Detail page | Gentle and factual: *"A big treat — great for sharing."* |
| Storage | Detail page | From product data. |

> The product fields for nutrition, weight, fruit content and alt text are defined in doc 01 §1.3 (US-37).

### 4.3 Wording rules

| ✅ Allowed | ❌ Not allowed |
|---|---|
| "Made with real mango purée" (true) | "Healthy", "guilt-free", "good for you", "superfood" |
| "Fresh fruit flavor" | "One of your 5-a-day", "full of vitamins" |
| "Crunchy shell, soft mousse, fruity center" | "Low sugar" / "Natural" without proof |
| "Only 3 left" (when stock really is 3) | "Hurry! Selling fast!" / fake countdowns |
| "Staff pick" (owner-set tag) | "#1 in the world", invented reviews or testimonials |
| "A big treat — great for sharing" | Diet or fitness messaging |

### 4.4 Attention to detail checklist (per product)

- [ ] Name, flavor, image and filling all match (Mango looks like mango, contains mango purée).
- [ ] Price, stock and allergens match the database.
- [ ] Nutrition present and labelled "demo values" if invented for training.
- [ ] Image alt text written.
- [ ] Cut-open image proportions realistic.
- [ ] No claims from the ❌ list anywhere (card, detail, saved email, banners, Passport text).

---

## 5. Sitemap and Navigation

### 5.1 Sitemap

```
ChocoOrchard
├── S1  Home
├── S2  Shop (All products / Category filter)
├── S3  Search results
├── S4  Product detail
│        └── "What's inside" layer explorer (part of S4)
├── S5  Cart
├── S6  Checkout (no payment)
├── S7  Order confirmation
├── S8  Sign in / Register
├── S9  My Account  (Profile · Orders · Saved emails · Game settings)
├── S10 Flavor Passport  (stamps · collections · Flavor Match quiz)
│
├── Owner area (owner role only)
│   ├── S11 Owner dashboard
│   ├── S12 Products list
│   ├── S13 Add / Edit product
│   ├── S14 Inventory
│   └── S15 Orders · Customers · Saved emails · Owner account
│
└── S16 System states (404, no access, empty, loading, errors, session expired)
```

### 5.2 Navigation model

| Element | Contents | Streamlit pattern |
|---|---|---|
| **Top navigation** (desktop) | Logo · Home · Shop · Flavor Passport · (Owner — only for owner) | `st.navigation(..., position="top")` with `st.logo` |
| **Header actions** | Search box · Cart (count) · Account (Sign in / name menu) | `st.columns` row at top of each page; cart as `st.page_link` with count in label; account as `st.popover` |
| **Mobile navigation** | Hamburger/sidebar menu with the same items | Streamlit collapses navigation automatically on narrow screens |
| **Owner navigation** | Section inside nav: Dashboard · Products · Inventory · Orders · Customers · Emails · Account | Grouped pages in `st.navigation({"Shop": [...], "Owner": [...]})` |
| **Footer** | About · How it's made · Allergen info · "Demo project — no real payments or emails" | `st.divider` + `st.caption` |
| **Breadcrumb** | Shop › Berries › Strawberry Kiss | `st.caption` with `st.page_link` items |

Rules:
- Guests can browse everything except checkout, My Account and Owner pages.
- The Owner section is **not shown at all** to non-owners (US-26).
- The Flavor Passport item is hidden when the user turns game elements off (US-G6).

---

## 6. Key User Flows

Designers should deliver each flow as a diagram plus the wireframes it passes through.

**F1 — Discover and buy (main flow)** · US-01, US-03, US-07, US-10, US-11, US-14, US-15, US-17, US-19, US-20
```
S1 Home → S2 Shop (or category tile) → S4 Product detail
 → Add to Cart (toast) → S5 Cart → Checkout
 → [guest?] S8 Sign in / Register → back to S6 Checkout
 → Place order (server re-checks stock, deducts stock, saves the email to the outbox)
 → S7 Confirmation
```

**F2 — Search** · US-05, US-06
```
Header search "berry" → S3 Results (3) → S4 → Add to Cart
Header search "kiwi" → S3 Empty state → suggestions / "Browse all" → S2
```

**F3 — Explore with the Flavor Passport** · US-G1, US-G2, US-G3, US-G4
```
S10 Passport (0/13 stamps) → tap a stamp → S4 Product detail
 → open "What's inside" + "Fruit story" → stamp collected (calm toast)
 → back to S10 → collection progress "Berries 1/3"
 (Add to Cart is available but never required for a stamp)
```

**F4 — Flavor Match quiz** · US-G3
```
S10 → "Find your flavor" → 3 questions (dialog) → 2–3 matching flavors with "View" links → S4
```

**F5 — Stock runs out during checkout** · US-16
```
S6 Place order → server finds "Mango: only 1 left" → error banner on S6 naming item and quantity
 → user edits cart (S5) → place order again
```

**F6 — Returning customer** · US-23, US-24
```
S8 Sign in → previous cart restored (US-13) → S9 Orders → order detail → saved email preview
```

**F7 — Owner restocks** · US-26, US-31, US-30
```
S8 Sign in (owner) → S11 Dashboard (low-stock list) → S14 Inventory → edit stock → Save → toast
```

**F8 — Owner adds a flavor** · US-27, US-37
```
S12 Products → + Add product → S13 form (incl. image, ingredients, allergens, nutrition) → preview card → Save → S12
```

**F9 — Owner updates an order** · US-32, US-33
```
S15 Orders → order detail → status Placed → Packed → Shipped (or Cancelled with confirm dialog)
```

---

## 7. Screen-by-Screen Requirements

Each screen lists: purpose, linked stories, required content (top to bottom), states, game elements (if any), and Streamlit notes. Design **desktop (1280 wide)** and **mobile (390 wide)** for every screen.

### 7.1 Flavor Passport stories (summary of doc 01, E11)

| ID | Story | Priority | Key acceptance criteria |
|---|---|---|---|
| **US-G1** | As a shopper, I want a **Flavor Passport** with 13 stamps so that exploring flavors feels fun. | Should | Stamp earned by opening a product's "What's inside" and "Fruit story" sections. **Never** earned by buying. Shows date earned. Stamps never lost. |
| **US-G2** | As a shopper, I want a **"What's inside" layer explorer** so that I understand the three layers. | Should | Switch between Shell / Mousse / Fruit center views with a short factual caption each. |
| **US-G3** | As a shopper, I want a **Flavor Match quiz** so that I can find a flavor I'll enjoy. | Could | 3 taste questions (e.g., sweet vs. tangy). Result suggests 2–3 flavors with links. No purchase prompt beyond "View". |
| **US-G4** | As a shopper, I want **collection badges** (e.g., "Berry Explorer: 3/3") so that I see my exploring progress. | Could | 7 category collections + "Orchard Master" for all 13. Rules shown openly. |
| **US-G5** | As a guest, I want to try the Passport without an account. | Could | Guest progress kept for the browser session; offered (not forced) to save by registering. |
| **US-G6** | As a user, I want to **turn game elements off** so that I can just shop. | Should | Setting in S9 hides Passport nav item, stamps and game toasts. Progress kept. |

**Gamification ethics (apply to all US-G stories, from doc 01 E11):** no rewards linked to money, order count or quantity; no streaks, timers, random rewards or leaderboards; no discounts for badges; no push/e-mail reminders; rules always visible; can be turned off; wording friendly and age-appropriate.

---

### S1 — Home
**Purpose:** Show what ChocoOrchard is in five seconds and spark curiosity.
**Stories:** US-01 · US-05 (header search) · US-10 (add from card) · US-G1 (Passport teaser)

| # | Section | Content |
|---|---|---|
| 1 | Header | Logo, nav, search, cart count, account |
| 2 | Hero | Headline: *"Real fruit flavor, wrapped in chocolate."* Sub: *"Crunchy shell · soft mousse · fruit purée center."* Buttons: **Shop all flavors** (primary), **Start your Flavor Passport** (secondary). Hero image: 3–4 real chocolates beside the real fruits. |
| 3 | "What's inside" strip | 3 steps with icons: Crunchy chocolate shell → Chocolate mousse → Fruit purée center |
| 4 | Shop by category | 7 tiles (Berries, Tropical, Orchard, Citrus, Melons, Vine, Exotic) with fruit image and count |
| 5 | Staff picks | 4 product cards with the owner-set "Staff pick" tag |
| 6 | Passport teaser | Card: *"Explore all 13 flavors and collect your stamps."* Progress if signed in (e.g., 4/13). Hidden if game off. |
| 7 | Honest info band | *"Contains milk and soy. Nutrition on every product page."* |
| 8 | Footer | Demo notice |

**States:** loading (spinner), products unavailable (friendly error + retry).
**Streamlit notes:** hero = `st.columns([3,2])` with `st.markdown` + `st.image`; category tiles = `st.columns(7)` (wraps on mobile) with `st.image` + `st.page_link`; cards = `st.container(border=True)`.

---

### S2 — Shop (All products / Category)
**Purpose:** Browse and compare all flavors.
**Stories:** US-02 · US-03 · US-04 · US-10 · US-08 (out-of-stock state)

- Title + count: "Berries · 3 flavors" or "All flavors · 13".
- Filter row: category (`st.pills`, multi-select), sort (`st.selectbox`: Price low→high, high→low, Name A→Z), "In stock only" toggle.
- Product grid: 3–4 columns desktop, 1 column mobile (Streamlit stacks columns).
- **Product card** (component, reused on S1, S3, S4 related):
  - Image (square), flavor tag (flavor color), name (H3), price, "Contains: Milk, Soy" (small), stock label only if ≤ 10 ("Only 4 left") or 0 ("Out of stock").
  - Buttons: **View** (secondary), **Add to cart** (primary; disabled when out of stock).
  - Small Passport stamp icon if explored (hidden when game off).
- **States:** empty filter result ("No flavors match. Clear filters"), loading.

---

### S3 — Search Results
**Purpose:** Find a flavor fast.
**Stories:** US-05 · US-06

- Search box pre-filled with the query; "3 results for 'berry'".
- Same grid and cards as S2.
- **Empty state:** *"No chocolates found for 'kiwi'."* Suggestions as pills: *berry · tropical · peach · citrus*; button **Browse all flavors**. Optional: *"Try the Flavor Match quiz"* link (game on).
- Search runs on Enter / button (Streamlit has no live type-ahead; see §10).

---

### S4 — Product Detail
**Purpose:** Give honest, appetizing information and an easy Add to Cart.
**Stories:** US-07 · US-08 · US-09 · US-10 · US-12 · US-G1 · US-G2 · US-37

| Area | Content |
|---|---|
| Breadcrumb | Shop › Tropical › Mango Delight |
| Left column | Main image; **"What's inside" explorer**: `st.segmented_control` Whole / Shell / Mousse / Fruit center → switches image + one factual caption. Size cue: "About 7 cm · 140 g". |
| Right column | Flavor tag · Name (H1) · Price · Availability ("In stock" / "Only 4 left" / "Out of stock") · Short description · "Made with real mango purée" (green, only if true) · Quantity (`st.number_input`, 1 to the lower of stock and 10) · **Add to cart** (primary) · Allergen line "Contains: **Milk, Soy**. May contain traces of nuts." |
| Tabs | **Description** · **Ingredients & Allergens** · **Nutrition** (per piece / per 100 g table, sugar row visible; "demo values" label) · **Storage** · **Fruit story** (short fun facts about the fruit — part of Passport) |
| Passport panel | Small reward-tint box: *"Explore 'What's inside' and the 'Fruit story' to collect the Mango stamp."* → when done: calm toast *"Mango stamp collected 🥭"*. Hidden if game off. |
| Related | "More from Tropical" — up to 4 cards (US-09) |

**States:** out of stock (button disabled + "Out of stock — check back later"; no fake restock dates), quantity above stock (US-12 message "Only 5 left"), product not found / inactive → S16.
**Must not:** "X people viewing", countdowns, pre-selected quantity > 1.

---

### S5 — Cart
**Purpose:** Review and adjust the order.
**Stories:** US-10 · US-11 · US-12 · US-13

- Line items (bordered container per line): image, name, flavor tag, unit price, quantity (`st.number_input`), line total, **Remove** (icon button).
- Summary card: Subtotal · Shipping "Free (demo)" · **Total** · **Checkout** (primary) · "Continue shopping" link.
- Info: "No payment is taken — this is a demo store."
- **States:** empty cart ("Your cart is empty" + **Shop all flavors**), stock-limit warning on a line (US-12), item became unavailable (line marked, excluded from total).
- **Must not:** pre-added items, upsell pop-ups, "Are you sure you want to miss out?" on remove.

---

### S6 — Checkout (no payment)
**Purpose:** Collect delivery details and place the order safely.
**Stories:** US-14 · US-15 · US-16 · US-17 · US-18 (behind the scenes)

- Progress indicator: Cart → Details → Confirmation (simple text steps or `st.progress`).
- Demo banner (`st.info`): *"Demo checkout — no payment or card needed."*
- Form (`st.form`): full name, email, phone, address, city, postal code (2 columns desktop, 1 mobile). Name/email pre-filled for signed-in users.
- Order summary (right column / below on mobile): items, quantities, total.
- **Place order** (primary, form submit). Shows spinner "Placing your order…"; disabled after click.
- **States:** field errors (inline under fields, plus summary at top), stock re-check failure (`st.error`: "Mango Delight: only 1 left. Please update your cart." + link to cart), guest → redirect to S8 then back.
- **No** card fields, no payment logos.

---

### S7 — Order Confirmation
**Purpose:** Confirm success clearly.
**Stories:** US-19 · US-20 · US-17

- Success icon + *"Thank you! Your order is confirmed."*
- Order number (large, copyable via `st.code`), date, items, total ("Demo — not charged"), shipping address.
- Note: *"A confirmation email has been saved (demo — not sent)."* + **View saved email** (opens preview in `st.dialog`).
- Buttons: **Continue shopping**, **View my orders**.
- Game elements: **none** (no rewards for buying). Optionally a neutral link "Explore the Flavor Passport".
- `st.balloons()` is **not** used here (avoid celebrating spending).

---

### S8 — Sign In / Register
**Purpose:** Simple, secure account access.
**Stories:** US-22 · US-23 · US-26 · (security rules in doc 03)

- Centered narrow column; tabs **Sign in** | **Create account**.
- Sign in: email, password (`type="password"`), **Sign in**, "Forgot password?" (optional, doc 03).
- Register: full name, email, password, confirm password, password hint text, **Create account**.
- Generic error: *"Email or password is incorrect."*
- Message when coming from checkout: *"Sign in to finish your order — your cart is saved."*
- Optional (game on): *"Your Passport stamps will be saved to your account."* — informational, not a condition.

---

### S9 — My Account
**Purpose:** Customer's own information and settings.
**Stories:** US-21 · US-23 · US-24 · US-25 · US-G6

- Tabs: **Profile** (name, phone, change password) · **Orders** (table: number, date, total, status pill; click → detail with items and saved email preview) · **Settings**.
- Settings: toggle **"Show Flavor Passport and stamps"** (US-G6) with explanation *"You can turn this back on any time. Your stamps are kept."*
- Sign out button.

---

### S10 — Flavor Passport (gamification hub)
**Purpose:** Fun, optional exploration of all 13 flavors.
**Stories:** US-G1 · US-G3 · US-G4 · US-G5 · US-G6

| Area | Content |
|---|---|
| Header | "Your Flavor Passport" · progress bar "6 of 13 flavors explored" (`st.progress`) |
| How it works | Always visible, 3 short lines: *"Open a flavor → explore What's inside and its Fruit story → collect the stamp. Stamps are free — you never need to buy anything."* |
| Stamp grid | 13 round stamps (4–5 per row desktop, 2 per row mobile). Explored: full color + date. Not yet: outline + "Explore" button → S4. |
| Collections | 7 category badges + "Orchard Master" (all 13). Each shows rule and progress, e.g. "Berry Explorer 2/3". |
| Flavor Match | Card "Find your flavor" → `st.dialog` with 3 questions (`st.radio`) → results: 2–3 flavor cards with **View** |
| Guest note | "Sign in to keep your stamps" (dismissible, not blocking) |

**Must not:** spending-based stamps, streaks, timers, leaderboards, rewards that unlock discounts, popup reminders.
**Celebration:** a single calm `st.toast` per stamp; optional `st.balloons()` **only** when completing all 13 (exploration milestone), and never in checkout.

---

### S11 — Owner Dashboard
**Purpose:** At-a-glance store health for the owner.
**Stories:** US-26 · US-36 · US-31

- Metric row (`st.metric`): Orders today · Orders total · Demo revenue · Active products · Low-stock items.
- Low-stock table (stock ≤ 10) with **Restock** link → S14.
- Recent orders (5) with status pills → S15.
- Optional chart: orders per day (`st.bar_chart`).
- Look: same theme, denser, professional. No game elements.

---

### S12 — Owner: Products List
**Purpose:** See and manage the catalog.
**Stories:** US-27 · US-28 · US-29

- Toolbar: search (name/SKU), category filter, **+ Add product**.
- Table (`st.dataframe` with image column): thumbnail, SKU, name, category, price, stock, active, last updated.
- Row actions: **Edit** → S13; **Deactivate/Activate**; **Delete** (confirm in `st.dialog`; products in past orders can only be deactivated).
- **States:** empty search, no products.

---

### S13 — Owner: Add / Edit Product
**Purpose:** Accurate, honest product data.
**Stories:** US-27 · US-28 · US-37

- Form sections (`st.form` + `st.expander` or headed sections):
  1. **Basics:** name, SKU, flavor, category, short description, long description, tags (Staff pick).
  2. **Price & stock:** price, stock.
  3. **Honest information:** ingredients, allergens (`st.multiselect`), nutrition per piece (energy, sugar, fat, sat. fat, protein), weight, fruit-content text, storage.
  4. **Images:** main image + cut-open image (`st.file_uploader`, JPG/PNG/WebP ≤ 2 MB) with preview; alt text fields (required).
  5. **Status:** active toggle.
- **Live card preview** beside the form (how it will look on S2).
- **Claim checker hint** (static helper text): *"Avoid health claims such as 'healthy' or 'guilt-free'. See UI/UX §4.3."*
- Validation errors inline; **Save** → toast "Product saved".

---

### S14 — Owner: Inventory
**Purpose:** Fast stock updates.
**Stories:** US-30 · US-31 · US-18

- Editable table (`st.data_editor`): name, SKU, current stock (editable, min 0), status chip (OK / Low / Out).
- **Save changes** button; confirmation toast with number of rows changed.
- Filter: "Low stock only".
- Note text: *"Stock also goes down automatically when customers place orders."*

---

### S15 — Owner: Orders, Customers, Saved Emails, Account
**Purpose:** Run the store day to day.
**Stories:** US-32 · US-33 · US-34 · US-35 · US-21

Use tabs (`st.tabs`) or separate pages:
- **Orders:** search by order number/email, status filter; table; detail view with items, address, status select (Placed → Packed → Shipped → Delivered / Cancelled — cancel confirmation dialog; note that stock is returned).
- **Customers:** table (name, email, joined, orders count, active toggle).
- **Saved emails:** list (order number, to, subject, saved time, status "Saved — not sent"); preview in dialog.
- **My account:** owner name, email, change password.

---

### S16 — System States
**Purpose:** Consistent, friendly handling of every non-happy path.
**Stories:** US-06 · US-12 · US-16 · US-23 · US-26 (plus doc 03 security/session rules)

| State | Message (example) | Action | Streamlit |
|---|---|---|---|
| Page not found / inactive product | "We couldn't find that chocolate." | Browse all flavors | `st.warning` + `st.page_link` |
| No access (non-owner on owner page) | "You don't have access to this page." | Go home | `st.error` + `st.stop()` |
| Not signed in (checkout/account) | "Please sign in to continue." | Sign in | redirect to S8 |
| Session expired | "You were signed out for safety. Please sign in again — your cart is saved." | Sign in | `st.info` |
| Loading | "Loading flavors…" | — | `st.spinner` |
| Empty (cart, search, orders, Passport) | Friendly line + one next step | Contextual | `st.info` / custom |
| Validation error | Specific, next to field | Fix field | `st.error` under field |
| Stock conflict | "Mango Delight: only 1 left." | Update cart | `st.error` |
| Server/database error | "Something went wrong on our side. Please try again." (no technical details) | Retry | `st.error` + button |
| Success | "Added to your cart" / "Product saved" | — | `st.toast` |
| Demo notice | "Demo store — no real payments or emails." | — | footer `st.caption` + `st.info` on checkout |

Designers deliver one example of each state as a reusable pattern.

---

## 8. Accessibility and Mobile

### 8.1 Accessibility (WCAG 2.1 AA)

- Text contrast ≥ 4.5:1 (large text ≥ 3:1). Honey gold `#B7791F` is for icons/large text only; use dark text on gold tints.
- Never use color alone: stock, status and flavor tags always have text labels; stamps have "Explored / Not yet" text.
- Every image has alt text (IMG-7). Decorative images marked as decorative.
- All actions reachable by keyboard; visible focus (Streamlit default focus ring must not be hidden by custom CSS).
- Form labels always visible (no placeholder-only labels). Errors described in words.
- Motion: only Streamlit's built-in toasts; balloons used once at most (S10 completion) and never essential.
- Reading level: simple sentences (around age 10–12 reading level) — suitable for all learners.

### 8.2 Mobile

- Design mobile at **390 px** wide. Streamlit stacks `st.columns` vertically on narrow screens — designs must make sense when columns stack in order (left → top).
- Put the most important column **first** (e.g., on S4 the image first, then price and Add to Cart directly below — not after long text).
- Touch targets ≥ 44 px (Streamlit buttons can be made full-width with `use_container_width=True` / `width="stretch"`).
- Product grid becomes 1 column; keep cards compact (image, name, price, button).
- Navigation moves to the collapsible menu automatically.
- Tables in owner area scroll horizontally; owner area is "desktop-first" but must still work on a phone.
- No hover-only information (phones have no hover).

---

## 9. Content and Tone

| Attribute | Do | Don't |
|---|---|---|
| Friendly | "Added to your cart!" | "Item successfully appended." |
| Clear | "Only 3 left" | "Limited availability!!!" |
| Honest | "Made with real strawberry purée." | "Healthy strawberry snack." |
| Calm (game) | "Mango stamp collected." | "AMAZING!!! Keep going or lose your streak!" |
| Respectful | "No thanks" | "No, I don't like fun" (confirm-shaming) |
| Age-appropriate | Simple words, positive | Slang, sarcasm, adult jokes |

**Product description pattern:** shape → crunch → mousse → fruit center → one fruit fact.
*Example:* "Shaped like a ripe mango. Bite through the crunchy chocolate shell into soft chocolate mousse and a center made with real mango purée. Fun fact: mangoes are related to cashews!"

**Microcopy library (starter):**

| Situation | Text |
|---|---|
| Add to cart | "Added to your cart" |
| Out of stock | "Out of stock — check back later" |
| Low stock (≤ 10, real) | "Only 4 left" |
| Checkout banner | "Demo checkout — no payment or card needed." |
| Email saved | "Confirmation email saved (demo — not sent)." |
| Stamp collected | "Mango stamp collected 🥭" |
| Passport rule | "Stamps are free — you never need to buy anything." |
| Game off | "Flavor Passport hidden. Turn it back on in Settings any time." |

---

## 10. What Streamlit Can and Cannot Do

Streamlit builds pages from ready-made Python components. Designs must use these building blocks so developers can build them. Anything else must be flagged **"custom"** in the handoff with a simpler fallback.

> The project pins **Streamlit 1.68.0** in `requirements.txt`. Top navigation and the newer theme options need 1.46 or later, so all features below are available. Confirm each one against the installed version if the pin changes.

### 10.1 Available building blocks → use them in designs

| Design need | Streamlit component |
|---|---|
| Multi-page app, top or side navigation, grouped owner pages | `st.navigation`, `st.Page`, `st.page_link`, `st.switch_page`, `st.logo` |
| Grid / columns / cards | `st.columns` (with gaps, vertical alignment), `st.container(border=True)` |
| Images | `st.image` (with caption) |
| Buttons, links | `st.button`, `st.link_button`, `st.page_link` (Material icons supported) |
| Forms | `st.form`, `st.text_input`, `st.number_input`, `st.selectbox`, `st.multiselect`, `st.radio`, `st.checkbox`, `st.toggle`, `st.file_uploader` |
| Filter chips / segmented choice | `st.pills`, `st.segmented_control` |
| Tabs, accordions, popover menus | `st.tabs`, `st.expander`, `st.popover` |
| Modal dialog | `st.dialog` (one at a time) |
| Toast / alerts | `st.toast`, `st.success`, `st.info`, `st.warning`, `st.error` |
| Progress, metrics | `st.progress`, `st.metric` |
| Tables (read / edit) | `st.dataframe` (incl. image & progress columns), `st.data_editor` |
| Charts | `st.bar_chart`, `st.line_chart` (or Altair/Plotly) |
| Loading | `st.spinner`, `st.status` |
| Celebration | `st.balloons` (use sparingly — see S10) |
| Theme | `.streamlit/config.toml` `[theme]`: primary, background, secondary background, text colors; newer versions add fonts, heading font, border radius, border color |
| Small style tweaks | Limited custom CSS via `st.markdown(..., unsafe_allow_html=True)` / `st.html` |

### 10.2 Possible, but limited (design with care)

| Design idea | Limitation | Recommended approach |
|---|---|---|
| Custom fonts (Fraunces/Inter) | Needs newer Streamlit theme font settings or CSS | Provide fallback: system sans-serif must still look good |
| Branded card styling (shadows, exact padding) | Only via CSS on Streamlit's generated classes, which may change between versions | Keep cards simple: border + radius |
| Whole card clickable | Containers aren't clickable | Use a **View** button / page link inside the card |
| Flavor-colored tags | No native colored chip in all versions | Small HTML span via `st.markdown` or `st.badge` (newer versions) |
| Stamp grid | Built from columns + images + captions | Design stamps as square images with a text label below |
| "What's inside" explorer | No animation | Switch static images with `st.segmented_control` |
| Search | No live suggestions while typing; runs on Enter | Design a search box + results page; suggestions shown as pills on empty state |
| Sticky "Add to cart" bar on mobile | No sticky footer component | Place Add to Cart directly under price; repeat at bottom of long pages |
| Header layout | No real fixed custom header | Repeat a header row at the top of each page (shared component) |

### 10.3 Not possible (do not design these)

- Hover effects, micro-animations and page transitions on standard components.
- Drag-and-drop (e.g., dragging items into the cart), swipe carousels, parallax.
- Pixel-perfect layouts or custom breakpoints — Streamlit controls responsiveness (columns stack on narrow screens).
- Mega-menus, custom dropdown designs, custom checkbox/radio shapes.
- Multiple stacked modals, or modals opened from inside other modals.
- Real-time push updates (e.g., live stock ticking down without user action).
- Custom right-click menus, keyboard shortcuts, complex custom tooltips (only simple `help=` tooltips).
- Images inside buttons.
- True skeleton loaders (use spinners instead).

### 10.4 Behaviour designers should know

- Every click **re-runs the page**; very large pages feel slow — keep screens focused.
- Each page is a single vertical flow of blocks; columns can be nested only one level deep in practice — avoid complex nested grids.
- Default spacing between blocks is set by Streamlit; design with generous, even spacing rather than tight custom gaps.

---

## 11. Designer Deliverables

| # | Deliverable | Detail | Format |
|---|---|---|---|
| D1 | **Vision & mood board** | Interpretation of §1, mood images, do/don't examples | 1–2 pages (PDF/Figma) |
| D2 | **Style guide / design tokens** | Colors with contrast checks, type scale, spacing, radius, icons, flavor colors; final values for `config.toml` | Figma + token table (JSON or Markdown) |
| D3 | **Component library** | Header, product card, flavor tag, stock label, allergen line, nutrition table, cart line, summary card, form fields, status pill, stamp (2 states), collection badge, metric card, empty state, alert/toast patterns | Figma components |
| D4 | **User flow diagrams** | F1–F9 (§6) | Figma/FigJam or PDF |
| D5 | **Low-fidelity wireframes** | S1–S16, desktop (1280) + mobile (390) | Figma |
| D6 | **High-fidelity mockups** | S1, S2, S4, S5, S6, S7, S8, S10, S11, S13 (+ key states) | Figma |
| D7 | **Clickable prototype** | F1 (buy) and F3 (Passport) | Figma prototype link |
| D8 | **Image & content specs** | Photo guidelines (angle, background, size cue, cut-open), alt-text list for 13 products, microcopy library, honesty checklist (§4.4) | PDF/Markdown |
| D9 | **Gamification spec** | Stamp rules, collections, quiz questions and flavor mapping, toast texts, game-off behaviour | Markdown table |
| D10 | **Streamlit handoff notes** | Each screen annotated with the Streamlit component used (§10); anything "custom" flagged with fallback | Figma annotations |
| D11 | **Accessibility report** | Contrast checks, focus order notes, alt text, mobile check | Checklist |
| D12 | **Story coverage check** | Table confirming every story in §12 is covered by a screen | Markdown |

**Definition of done for design:** all deliverables reviewed by the product owner; every Must story has a designed screen and state; honesty checklist passed for all 13 products; every element maps to a Streamlit component or has an approved fallback.

---

## 12. Traceability: Screens ↔ User Stories

### 12.1 By screen

| Screen | Shop & owner stories | Flavor Passport stories |
|---|---|---|
| S1 Home | US-01, US-05, US-10 | US-G1 |
| S2 Shop / Category | US-02, US-03, US-04, US-08, US-10 | US-G1 |
| S3 Search results | US-05, US-06 | US-G3 |
| S4 Product detail | US-07, US-08, US-09, US-10, US-12, US-37 | US-G1, US-G2 |
| S5 Cart | US-10, US-11, US-12, US-13 | — |
| S6 Checkout | US-14, US-15, US-16, US-17, US-18 | — |
| S7 Order confirmation | US-17, US-19, US-20 | — |
| S8 Sign in / Register | US-22, US-23, US-26 | US-G5 |
| S9 My Account | US-21, US-23, US-24, US-25 | US-G6 |
| S10 Flavor Passport | — | US-G1, US-G3, US-G4, US-G5, US-G6 |
| S11 Owner dashboard | US-26, US-31, US-36 | — |
| S12 Owner products | US-27, US-28, US-29 | — |
| S13 Owner add/edit product | US-27, US-28, US-37 | — |
| S14 Owner inventory | US-18, US-30, US-31 | — |
| S15 Owner orders/customers/emails/account | US-21, US-32, US-33, US-34, US-35 | — |
| S16 System states | US-06, US-12, US-16, US-23, US-26 | — |

### 12.2 By story (coverage check)

| Story | Screen(s) | | Story | Screen(s) |
|---|---|---|---|---|
| US-01 | S1 | | US-19 | S7 |
| US-02 | S2 | | US-20 | S7 |
| US-03 | S2 | | US-21 | S9, S15 |
| US-04 | S2 | | US-22 | S8 |
| US-05 | S1, S3 | | US-23 | S8, S9, S16 |
| US-06 | S3, S16 | | US-24 | S9 |
| US-07 | S4 | | US-25 | S9 |
| US-08 | S2, S4 | | US-26 | S8, S11, S16 |
| US-09 | S4 | | US-27 | S12, S13 |
| US-10 | S1, S2, S4, S5 | | US-28 | S12, S13 |
| US-11 | S5 | | US-29 | S12 |
| US-12 | S4, S5, S16 | | US-30 | S14 |
| US-13 | S5 | | US-31 | S11, S14 |
| US-14 | S6 | | US-32 | S15 |
| US-15 | S6 | | US-33 | S15 |
| US-16 | S6, S16 | | US-34 | S15 |
| US-17 | S6, S7 | | US-35 | S15 |
| US-18 | S6, S14 | | US-36 | S11 |
| — | — | | US-37 | S4, S13 |

All 43 stories in doc 01 are covered: US-01 – US-37 by the table above, and US-G1 – US-G6 by S1–S4 and S8–S10.

---

## 13. Open Questions for the Product Owner

| # | Question | Default if not answered |
|---|---|---|
| Q1 | Real nutrition values, or labelled demo values? | Labelled demo values |

Resolved in v2.0: `config.toml` now uses the §3.2 tokens; Flavor Passport stories moved into doc 01 (E11); customers can see their own saved emails (US-21); the home page shows owner-set **Staff picks** rather than calculated best sellers.
