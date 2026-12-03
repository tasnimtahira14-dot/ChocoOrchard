# 03 — Non-Functional Requirements

> **Classroom demo only.** No real payments are taken and no real emails are sent.
> Targets are kept **small** (one class, one store), but security practices are **real**, so learners see how production apps should be built.
> **Stack:** Streamlit (UI) · Supabase (Postgres database, Auth, Storage) · Streamlit Community Cloud (hosting example).
> **Linked documents:** [00 Consolidated](00-consolidated-requirements.md) · [01 Product Features & User Stories](01-product-features-user-stories.md) · [02 UI/UX Requirements](02-ui-ux-requirements.md)

| | |
|---|---|
| Version | 2.0 — December 2026 |
| Applies to | Storefront, customer account, Flavor Passport, Owner area, database, deployment |
| Story references | `US-01` … `US-37` and `US-G1` … `US-G6`, all from doc 01 |

---

## How to Read This Document

- Every requirement has an **ID** (`NFR-<AREA>-<NN>`), a **priority** and, where useful, **how to verify** it.
- **Must** = required for the demo to be accepted · **Should** = expected, build if time allows · **Could** = stretch goal for advanced learners.
- 🎓 **Why** notes explain the reason behind a rule, for teaching.

| Area code | Section |
|---|---|
| AUTH | 1. Authentication |
| SEC | 2. Security (incl. Row Level Security and secrets) |
| PRIV | 3. Privacy and child safety |
| DATA | 4. Data integrity |
| PERF | 5. Performance |
| UX | 6. Usability and accessibility |
| REL | 7. Reliability and error handling |
| MAINT | 8. Maintainability and code quality |
| LOG | 9. Logging |
| DEP | 10. Deployment and environments |
| SCALE | 11. Scalability limits |
| CON | 12. Constraints and assumptions |

---

## 1. Authentication

Sign-in uses **Supabase Auth** (email + password). The app never stores or checks passwords itself.

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-AUTH-01 | Customers sign in with **email and password** through Supabase Auth. The app never stores, hashes or compares passwords itself. | Must | No `password` column in any app table. |
| NFR-AUTH-02 | Password rules: **at least 8 characters**, at least one letter and one number. Set in Supabase Auth settings **and** checked in the form for a friendly message. | Must | Register with `abc12` → rejected. |
| NFR-AUTH-03 | Sign-in errors are **generic**: "Email or password is incorrect." The app never says whether the email exists. | Must | Wrong email and wrong password show the same text. |
| NFR-AUTH-04 | Register asks for the password twice and shows clear rules before submit (US-22). | Must | Manual test. |
| NFR-AUTH-05 | New accounts always get the **customer** role. Nobody can choose or change their own role from the app (see NFR-SEC-08). | Must | Try to send `role=owner` at sign-up → ignored. |
| NFR-AUTH-06 | Owner accounts are created only by the **seed script** — never by public sign-up or from inside the app. | Must | Review seed script and policies. |
| NFR-AUTH-07 | Session tokens are kept **only in `st.session_state`** for that browser session. Never in the URL, query parameters, logs or `st.cache_data`. | Must | Code review; search for token in logs. |
| NFR-AUTH-08 | **Sign out** calls Supabase `sign_out()` and clears `st.session_state` (US-23). | Must | After sign-out, Back button doesn't show account data. |
| NFR-AUTH-09 | Expired sessions are refreshed by the Supabase client; if refresh fails, the user is signed out with a friendly message (doc 02, S16). | Should | Wait past token expiry; reload. |
| NFR-AUTH-10 | Supabase Auth **built-in rate limits** stay switched on to slow down password guessing. | Should | Check Auth → Rate Limits in dashboard. |
| NFR-AUTH-11 | Because no emails are sent, **email confirmation is turned off** for the demo project. This is a **documented exception** — in a real app it must be on. | Must | Setting recorded in `docs/deployment`. |
| NFR-AUTH-12 | Password reset (if built) writes the reset link to the **outbox table**, not to a real inbox. | Could | Reset → row in `outbox`. |
| NFR-AUTH-13 | No social sign-in or multi-factor authentication in this demo (out of scope). | Must | — |

🎓 **Why:** letting a trusted service (Supabase Auth) handle passwords is safer than writing your own. Generic errors stop attackers learning which emails have accounts.

---

## 2. Security

### 2.1 Secrets and keys

Supabase gives two kinds of key. Learners must know the difference:

| Key | Also called | Safe to use in the app? | Bypasses RLS? |
|---|---|---|---|
| **publishable key** (`sb_publishable_…`; older projects: *anon* key) | public key | ✅ Yes — used by the Streamlit app | ❌ No — RLS applies |
| **secret key** (`sb_secret_…`; older projects: *service_role* key) | admin key | ❌ **Never** in the app or the repo — only in local admin/seed scripts | ✅ Yes — full access |

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-SEC-01 | **No keys, passwords or URLs with credentials are ever committed to Git.** | Must | Secret scan of full Git history passes. |
| NFR-SEC-02 | Secrets live in `.env` (local scripts) and `.streamlit/secrets.toml` (app). Both are listed in `.gitignore`. Only the `*.example` templates (with placeholder values) are committed. | Must | `git check-ignore .env .streamlit/secrets.toml` returns both. |
| NFR-SEC-03 | The Streamlit app uses **only the publishable key** (`SUPABASE_PUBLISHABLE_KEY`). The **secret key** (`SUPABASE_SECRET_KEY`) is used only by local scripts (seed/reset) run by the teacher, and is never put in Streamlit Cloud secrets. | Must | Search code: no `SUPABASE_SECRET_KEY` or `sb_secret_` outside `scripts/`. |
| NFR-SEC-04 | A **secret scanner** runs before commit (e.g., `gitleaks` via `pre-commit`), and GitHub **push protection / secret scanning** is turned on for the repo. | Should | Commit a fake key → blocked. |
| NFR-SEC-05 | If a key is ever committed: **rotate it immediately** in Supabase, then remove it from history. Deleting the file alone is **not** enough. Steps written in `docs/deployment`. | Must | Runbook exists. |
| NFR-SEC-06 | Demo account passwords are set from environment values by the seed script; they are **not** written in docs, code or slides. | Must | Code/doc review. |

🎓 **Why:** anything pushed to Git can be copied forever, even if deleted later. The secret key is a master key — leaking it means anyone can read and change all data.

### 2.2 Supabase Row Level Security (RLS)

RLS is the **real** security layer. Hiding a menu item is only for convenience; the database must refuse access by itself.

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-SEC-07 | **RLS is enabled on every table** in the `public` schema, with **no table left open**. New tables are created with RLS on in the same migration. | Must | Supabase Security Advisor shows no "RLS disabled" warnings. |
| NFR-SEC-08 | Roles are stored in a `profiles.role` column (or Auth `app_metadata`) that **users cannot update themselves**. Never trust `user_metadata` for roles — users can edit it. RLS controls **rows, not columns**, so the `role` column is also protected with column privileges (`revoke update (role) on profiles from authenticated`) or a trigger that rejects role changes. | Must | As a customer, try `update profiles set role='owner'` → denied. |
| NFR-SEC-09 | Policies follow **least privilege**. Minimum set: | Must | RLS tests (NFR-MAINT-07). |

| Table | Guest (anon) | Customer (own rows) | Owner |
|---|---|---|---|
| `products`, `categories` | Read **active** products | Read active products | Read/write all |
| `profiles` | — | Read/update own name, phone and game setting (not role — NFR-SEC-08) | Read all; deactivate customers (US-34) |
| `cart_items` | — (guest cart lives in session) | Read/write own; read with status via `get_cart()` | Read/write own; read all |
| `orders`, `order_items` | — | Read own; **create only through `place_order` function** | Read all; update status |
| `outbox` (saved emails) | — | Read own order's message | Read all |
| `passport_stamps` | — | Read and insert own (no update or delete) | Read and insert own; read all |
| `audit_log` | — | — | Read only (inserted by functions/triggers) |

The owner is also a shopper: wherever the Customer column says "own", the owner gets the same access to their own rows.

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-SEC-10 | Policies use `auth.uid()` to match rows to the signed-in user, e.g. `using (user_id = (select auth.uid()))`. | Must | Policy review. |
| NFR-SEC-11 | Customers **cannot insert orders or change stock directly**. Orders are created only by a database function `place_order(...)` (see §4). Direct `insert`/`update` on `orders` and `products.stock_quantity` is denied for customers. | Must | Direct insert as customer → denied. |
| NFR-SEC-12 | Any `security definer` function sets `search_path = ''`, uses fully qualified names, checks `auth.uid()` itself, and is granted only to the `authenticated` role. | Must | Function review; Security Advisor clean. |
| NFR-SEC-13 | Owner pages also check the role in Streamlit and call `st.stop()` for non-owners (US-26), **in addition to** RLS. | Must | Open owner page as customer → "You don't have access", no data loaded. |
| NFR-SEC-14 | Supabase **Storage** bucket for product images: public **read**; **upload/update/delete only for owner** via storage policies. | Must | Customer upload → denied. |

🎓 **Why:** the publishable key is public — anyone can call the database directly with it, skipping the Streamlit app. RLS makes sure they still only see and change what they are allowed to.

### 2.3 Input, output and server-side checks

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-SEC-15 | All database access goes through the Supabase client query builder or RPC. **No SQL built by joining strings** with user input. | Must | Code review. |
| NFR-SEC-16 | All input is validated (type, length, format) in the app **and** constrained in the database (`not null`, `check`, lengths). | Must | Enter 5,000-character name → rejected. |
| NFR-SEC-17 | User-entered text is never rendered with `unsafe_allow_html=True`. HTML is only used for fixed, developer-written snippets (e.g., flavor tags). | Must | Enter `<script>` in a name → shown as plain text. |
| NFR-SEC-18 | **Prices and totals are calculated on the server** (inside `place_order`) from the `products` table — never taken from the page or session state. | Must | Change price in session → order total unchanged. |
| NFR-SEC-19 | Image uploads: JPG/PNG/WebP only, max **2 MB**, file name replaced by a random UUID. | Must | Upload `.exe` or 5 MB → rejected. |
| NFR-SEC-20 | Error messages shown to users never include stack traces, SQL, keys or table names. `client.showErrorDetails = false` in `config.toml`. | Must | Force an error → friendly text only. |
| NFR-SEC-21 | Dependencies are pinned in `requirements.txt` and checked with `pip-audit`; no known **critical** vulnerabilities at release. | Should | `pip-audit` report. |
| NFR-SEC-22 | `st.cache_data` / `st.cache_resource` **never store user-specific data** (cart, orders, profile, tokens) — Streamlit caches are **shared by all users**. Only public data (active product list) may be cached. | Must | Code review; two browsers show different carts. |

🎓 **Why NFR-SEC-22:** a cache is like a shared notice board. If one user's orders are cached, the next user may see them.

---

## 3. Privacy and Child Safety

The training organisation teaches learners of all ages, **including minors**. The app is designed so that no learner needs to share real personal information, and so that nothing in it is unsuitable for young people.

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-PRIV-01 | **Fake data only.** Demo accounts and test data use `example.com` addresses and invented names/addresses. Learners are told not to enter real details. | Must | Seed data review; notice on register page. |
| NFR-PRIV-02 | A visible note on Register and Checkout: *"Demo store — please use made-up details. Don't enter your real address or phone."* | Must | UI check. |
| NFR-PRIV-03 | **No payment or card data** is collected anywhere (US-15). | Must | No payment fields or columns. |
| NFR-PRIV-04 | Collect only the minimum fields needed for the demo (name, email, phone, address, city, postal code). No date of birth, gender, photos or location. | Must | Schema review. |
| NFR-PRIV-05 | **No user-generated public content**: no reviews, comments, chat, public profiles or leaderboards. Users never see other users' data. | Must | Feature list review. |
| NFR-PRIV-06 | **No tracking**: no analytics, ad pixels, third-party trackers or marketing cookies. Streamlit usage stats turned off (`browser.gatherUsageStats = false`). | Must | Network check; `config.toml`. |
| NFR-PRIV-07 | **No emails, SMS or push messages** are sent — confirmations go to the `outbox` table only (US-20). | Must | No mail library or SMTP settings in the project. |
| NFR-PRIV-08 | All content is **age-appropriate**: friendly language, no adult themes, no mascots or messages aimed at pressuring children to buy. | Must | Content review against doc 02 §9. |
| NFR-PRIV-09 | **Ethical gamification** (doc 01 E11): no rewards for spending, no streaks, timers, random rewards or leaderboards; game elements can be turned off. | Must | Rules review; US-G6 test. |
| NFR-PRIV-10 | **No health claims** for the chocolates; nutrition, sugar and allergens are shown clearly (doc 02 §4). | Must | Content review. |
| NFR-PRIV-11 | Customers can see only their own orders, saved emails and Passport stamps (enforced by RLS, §2.2). | Must | RLS tests. |
| NFR-PRIV-12 | Demo data is **reset after each class** (NFR-DEP-07), so nothing entered by learners is kept longer than needed. | Should | Reset script run log. |
| NFR-PRIV-13 | A customer can delete their own account; orders are kept without personal details. | Could | Delete test. |
| NFR-PRIV-14 | A short **privacy note** page explains what is stored, why, and that it is deleted at reset. | Should | Page exists. |

---

## 4. Data Integrity

The two classic e-commerce bugs — **selling more than you have** and **creating the same order twice** — must be impossible, not just unlikely.

### 4.1 No overselling

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-DATA-01 | `products.stock_quantity` has a database constraint `check (stock_quantity >= 0)`. | Must | Try `update ... set stock_quantity = -1` → error. |
| NFR-DATA-02 | Orders are created by **one Postgres function** `place_order(cart_items, shipping, idempotency_key)` that runs as a **single transaction**: check stock → insert order + items → reduce stock → insert outbox message. If any step fails, **nothing is saved** (US-18). | Must | Force failure mid-way → no order, stock unchanged. |
| NFR-DATA-03 | Stock is reduced with a **conditional update** that cannot go negative, e.g. `update products set stock_quantity = stock_quantity - :qty where id = :id and stock_quantity >= :qty` — and the function checks that exactly one row was updated (or locks rows with `select … for update`). | Must | Concurrency test (NFR-DATA-04). |
| NFR-DATA-04 | **Race test:** two customers order the **last** item at the same moment → exactly **one** order succeeds; the other gets "Mango Delight: only 0 left" (US-16). | Must | Automated test with two parallel calls. |
| NFR-DATA-05 | The cart is re-checked against live stock on the Cart page and again inside `place_order` (US-12, US-16). The page check is for friendliness; the function check is the real one. The Cart page reads lines through `get_cart()` (`security definer`, returns only the caller's own lines) so hidden products still show their name with status `unavailable` (US-12 AC3, US-29). | Must | Lower stock while item in cart → warning + blocked order. |
| NFR-DATA-06 | Cancelling an order returns its items to stock **in the same transaction** as the status change (US-33). | Should | Cancel → stock restored once only. |

### 4.2 No double orders

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-DATA-07 | Each checkout gets an **idempotency key** (a UUID created when the checkout page opens and kept in `st.session_state`). `orders.idempotency_key` has a **unique** constraint. Calling `place_order` again with the same key returns the **existing** order instead of creating a new one. | Must | Double-click / refresh Place order → one order. |
| NFR-DATA-08 | The **Place order** button is disabled while the order is being placed (doc 02, S6). This is a UX helper; NFR-DATA-07 is the real protection. | Must | Manual test. |
| NFR-DATA-09 | Order numbers are unique (`unique` constraint), format `CO-YYYYMMDD-NNNN`, generated in the database (sequence), not in Python. | Must | Constraint exists. |
| NFR-DATA-10 | The cart is cleared only after `place_order` succeeds. | Must | Failed order → cart still there. |

### 4.3 General integrity

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-DATA-11 | Foreign keys on all relations (order_items → orders, products; orders → profiles). | Must | Schema review. |
| NFR-DATA-12 | Money stored as `numeric(10,2)` (never float). Order items store the **price at time of order**, so later price changes don't alter old orders. | Must | Change price → old order total unchanged. |
| NFR-DATA-13 | Products that appear in orders can be **deactivated** but not deleted (US-29) — enforced by foreign key `on delete restrict`. | Must | Delete ordered product → blocked with friendly message. |
| NFR-DATA-14 | `check` constraints: price > 0, quantity between 1 and 10 (US-08), SKU unique, email format on profile. | Must | Constraint tests. |
| NFR-DATA-15 | Passport stamps: unique per (user, flavor) — a stamp can't be earned twice; stamps are never deleted by game logic (US-G1). | Should | Constraint exists. |
| NFR-DATA-16 | All timestamps stored in UTC (`timestamptz`); displayed in the user's local time. | Should | Schema review. |

🎓 **Why:** checks in Python can be skipped by two users clicking at the same time or by someone calling the API directly. Constraints and transactions in the database cannot.

---

## 5. Performance

Targets are for **one classroom** on normal school Wi-Fi using free hosting tiers.

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-PERF-01 | Pages show first content within **3 seconds** and finish loading within **5 seconds** (after the app is awake). | Should | Stopwatch / browser dev tools on 5 pages. |
| NFR-PERF-02 | Common actions (Add to cart, filter, search) respond within **2 seconds**. | Should | Manual timing. |
| NFR-PERF-03 | `place_order` completes within **3 seconds**. | Should | Timing in logs. |
| NFR-PERF-04 | Supports **30 simultaneous users** (one class) without errors. | Should | Class test or simple load script. |
| NFR-PERF-05 | The **public** active-product list is cached with `st.cache_data(ttl=60)`; it is cleared when the owner saves a product. (Never cache per-user data — NFR-SEC-22.) | Should | Code review. |
| NFR-PERF-06 | Product images are WebP or compressed JPG, **≤ 300 KB**, about 800×800 px. | Should | Storage listing. |
| NFR-PERF-07 | Queries select only needed columns and use indexes on foreign keys and on `products(category, is_active)`. | Should | Schema review. |
| NFR-PERF-08 | The first load after the app has been asleep may take longer (free hosting "cold start"). This is accepted; the teacher opens the app before class. | Must (accepted) | — |

---

## 6. Usability and Accessibility

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-UX-01 | Meets **WCAG 2.1 AA** for contrast, labels, keyboard use and alt text, as far as Streamlit allows (doc 02 §8). | Should | Lighthouse/axe check: no critical issues. |
| NFR-UX-02 | Every form field has a visible label; errors are written in words next to the field. | Must | UI review. |
| NFR-UX-03 | Status, stock and stamps never rely on color alone. | Must | Grayscale screenshot check. |
| NFR-UX-04 | All product images have meaningful alt text/captions. | Must | Content check. |
| NFR-UX-05 | Works in the latest versions of Chrome, Edge, Firefox and Safari, on screens from **360 px** wide. | Must | Test on phone + laptop. |
| NFR-UX-06 | A new user can find a flavor and place an order in **under 3 minutes** without help. | Should | Classroom usability test with 3 learners. |
| NFR-UX-07 | Language is simple and age-appropriate (doc 02 §9). | Must | Content review. |
| NFR-UX-08 | Demo notice ("no real payments or emails") is visible in the footer and on checkout. | Must | UI check. |
| NFR-UX-09 | No dark patterns: no fake scarcity, timers, pre-ticked boxes or confirm-shaming (doc 02 §1, §2). | Must | Review against doc 02 checklist. |

---

## 7. Reliability and Error Handling

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-REL-01 | Every call to Supabase is wrapped in error handling in the `services/` layer; pages show a friendly message (doc 02, S16) and a **Try again** option. The app never shows a raw traceback. | Must | Turn off network → friendly error. |
| NFR-REL-02 | If the database is unreachable, browsing pages show "We can't load the shop right now" and checkout is disabled — no partial orders. | Must | Wrong URL in secrets → message. |
| NFR-REL-03 | Saving the confirmation email (outbox) happens inside `place_order`. If a later, optional step fails (e.g., awarding a stamp), the **order still stands** and the error is logged. | Must | Simulated failure test. |
| NFR-REL-04 | Confirmation "email files" are saved in the **Supabase `outbox` table** (subject, to, body, order number, created time, status "Saved — not sent"). Writing to the local `/emails/` folder is allowed **only in local development**, because files on Streamlit Community Cloud are deleted when the app restarts. | Must | Order on cloud → outbox row exists. |
| NFR-REL-05 | Session problems (expired token, missing cart) are recovered gracefully: user is asked to sign in again; guest cart kept in session state. | Should | Expire session test. |
| NFR-REL-06 | A **seed/reset script** restores all demo data (13 products, categories, demo owner and customers) in under 1 minute. | Must | Run script, check counts. |
| NFR-REL-07 | Database migrations are repeatable: a fresh Supabase project can be built from `supabase/migrations` + `supabase/seed` alone. | Must | Build a new project from scratch. |
| NFR-REL-08 | Availability target: **during class hours** only. No uptime guarantee outside class. | Must (accepted) | — |
| NFR-REL-09 | Backups: free-tier projects may have limited backups; the seed script is the recovery plan. Optional: export orders as CSV before reset. | Could | — |

---

## 8. Maintainability and Code Quality

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-MAINT-01 | Code follows the folder structure in the README: `app/pages` (screens), `app/components` (UI pieces), `app/services` (all Supabase calls), `app/models`, `app/utils`, `app/config`. **Pages never call Supabase directly.** | Must | Code review. |
| NFR-MAINT-02 | Python **3.11+** (required by the pinned Streamlit and Supabase packages), PEP 8 style, formatted and linted with **Ruff** (`ruff check` and `ruff format`). | Should | CI or pre-commit passes. |
| NFR-MAINT-03 | Type hints on all service functions; data shapes defined in `app/models` (dataclasses or Pydantic). | Should | Review. |
| NFR-MAINT-04 | Database changes only through numbered **migration files** in `supabase/migrations`; no manual changes in the dashboard that aren't also in a migration. | Must | Fresh build matches live schema. |
| NFR-MAINT-05 | **Unit tests** (pytest) for cart totals, validation, order-number format, stock messages. | Must | `pytest tests/unit` passes. |
| NFR-MAINT-06 | **Integration tests** against a test Supabase project for `place_order`: success, out-of-stock, race (NFR-DATA-04), idempotency (NFR-DATA-07). | Must | `pytest tests/integration` passes. |
| NFR-MAINT-07 | **RLS tests**: signed in as customer A, cannot read customer B's orders, cannot change own role, cannot insert orders or update stock; guest cannot read `profiles`. | Must | Tests pass. |
| NFR-MAINT-08 | Functions are small and named clearly; comments explain **why** for tricky logic (stock deduction, idempotency, RLS). | Should | Review. |
| NFR-MAINT-09 | `README.md` explains setup, secrets templates, running locally, running tests, seeding/resetting, and deploying. | Must | New learner sets up from README alone. |
| NFR-MAINT-10 | Every change goes through a **pull request** with at least one reviewer and passing checks. | Should | Repo settings. |
| NFR-MAINT-11 | GitHub Actions runs Ruff, unit tests, `pip-audit` and secret scanning on each pull request. | Could | `.github/workflows/checks.yml` exists and passes. |

---

## 9. Logging

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-LOG-01 | The app uses Python's `logging` module with levels (INFO, WARNING, ERROR) — not `print`. | Should | Code review. |
| NFR-LOG-02 | Logged events: sign-in success/failure (without password), order placed / failed (order number, reason), stock changes, product create/edit/deactivate, role changes, unexpected errors. | Should | Log sample. |
| NFR-LOG-03 | **Never log** passwords, tokens, API keys, full addresses or phone numbers. Use user ID or masked email (`j***@example.com`). | Must | Search logs for `@` / `eyJ` (token prefix). |
| NFR-LOG-04 | Owner-relevant changes (price, stock, product status, order status, roles) are also written to an `audit_log` table (who, what, old value, new value, when) by database triggers or functions. | Should | Change price → audit row. |
| NFR-LOG-05 | `audit_log` is read-only for the owner and not visible to customers (RLS). | Should | RLS test. |
| NFR-LOG-06 | Logs are kept only as long as the hosting platform keeps them; `audit_log` is cleared at demo reset. | Must (accepted) | — |

---

## 10. Deployment and Environments

| Environment | Purpose | Supabase project | Hosting | Data |
|---|---|---|---|---|
| **Local (dev)** | Each learner/developer | Personal free project (or local Supabase CLI) | `streamlit run` on laptop | Seed data |
| **Test** | Automated integration tests | Separate project, reset before tests | — | Test data only |
| **Demo (class)** | What the class uses | Dedicated project | Streamlit Community Cloud | Seed data, reset after class |

| ID | Requirement | Priority | How to verify |
|---|---|---|---|
| NFR-DEP-01 | Separate Supabase projects (or at least separate databases) for **dev/test** and **demo**. Tests never run against the demo project. | Should | Secrets point to different URLs. |
| NFR-DEP-02 | Demo app hosted on **Streamlit Community Cloud**; main file `streamlit_app.py`; Python version set in app settings. | Must | App runs from repo. |
| NFR-DEP-03 | Secrets for the cloud app are entered in the **Streamlit Cloud "Secrets" settings**, never in the repo (publishable key + project URL only — NFR-SEC-03). | Must | Repo has no secrets; app works. |
| NFR-DEP-04 | The demo deploys from the `main` branch only, after tests pass. | Should | Branch settings. |
| NFR-DEP-05 | Migrations are applied with the Supabase CLI (`supabase db push`) from the repo, in order. | Must | Migration history matches. |
| NFR-DEP-06 | `requirements.txt` pins exact versions of the app's packages (Streamlit must be 1.46 or later for doc 02 §10). Developer tools are pinned separately in `requirements-dev.txt`, so Streamlit Cloud installs only what the app needs. | Must | File review. |
| NFR-DEP-07 | **Before each class:** wake the app and the database, run the reset script. **After class:** run the reset script (NFR-PRIV-12). | Must | Teacher checklist in `docs/deployment`. |
| NFR-DEP-08 | Supabase Auth **Site URL / redirect URLs** set to the demo app URL. | Should | Auth settings. |
| NFR-DEP-09 | Free tiers can **pause or sleep** inactive projects/apps. The teacher checklist includes how to resume them. Check current free-tier limits before the course, as they change. | Must (accepted) | Checklist. |

---

## 11. Scalability Limits

This app is **deliberately small**. These limits are design assumptions, not failures.

| ID | Limit | Value | Priority |
|---|---|---|---|
| NFR-SCALE-01 | Concurrent users | **30** (one class). Not designed or tested beyond 50. | Must (accepted) |
| NFR-SCALE-02 | Products | up to **100** (13 at seed). No pagination needed below 100. | Must (accepted) |
| NFR-SCALE-03 | Orders | up to **5,000** per reset cycle. Owner order list paginated at 50 rows. | Should |
| NFR-SCALE-04 | Image storage | ≤ **100 MB** total (free tier friendly). | Should |
| NFR-SCALE-05 | Single store, single currency (USD), single language (English), one owner (plus optional extra owners). | Must (accepted) |
| NFR-SCALE-06 | No background jobs, queues, real-time updates or microservices. | Must (accepted) |

🎓 **How a real store would scale (discussion only):** paid database tier with connection pooling, a CDN for images, a proper web framework or API layer, background workers for emails, monitoring and alerts, and load testing.

---

## 12. Constraints and Assumptions

### 12.1 Constraints

| ID | Constraint | Priority |
|---|---|---|
| NFR-CON-01 | UI must be built with **Streamlit** components (doc 02 §10). | Must |
| NFR-CON-02 | Database, Auth and Storage must use **Supabase**. | Must |
| NFR-CON-03 | **Free tiers only** (Supabase Free, Streamlit Community Cloud). | Must |
| NFR-CON-04 | No real payments, card data, emails, SMS or push notifications. | Must |
| NFR-CON-05 | Code and docs suitable for **beginner to intermediate** learners; prefer clear code over clever code. | Must |
| NFR-CON-06 | All content must be **age-appropriate** for a training organisation that includes minors. | Must |
| NFR-CON-07 | The repo is assumed to be **public or shared with a class**, so it must contain nothing secret (§2.1). | Must |

### 12.2 Assumptions

| # | Assumption |
|---|---|
| A1 | The teacher owns the Supabase projects and Streamlit Cloud account and holds the secret key. |
| A2 | Learners use laptops or phones with a current browser and school Wi-Fi. |
| A3 | Product data, nutrition values and images may be **demo values**, clearly labelled as such. |
| A4 | Each class session starts from freshly reset data. |
| A5 | Supabase handles password hashing, token signing and Auth rate limiting; its defaults are kept unless this document says otherwise. |
| A6 | Free-tier limits (pausing, storage, request limits) are acceptable and checked before each course. |

---

## 13. Summary by Priority

| Area | Must | Should | Could |
|---|---|---|---|
| AUTH | 10 | 2 | 1 |
| SEC | 20 | 2 | 0 |
| PRIV | 11 | 2 | 1 |
| DATA | 13 | 3 | 0 |
| PERF | 1 | 7 | 0 |
| UX | 7 | 2 | 0 |
| REL | 7 | 1 | 1 |
| MAINT | 6 | 4 | 1 |
| LOG | 2 | 4 | 0 |
| DEP | 6 | 3 | 0 |
| SCALE | 4 | 2 | 0 |
| CON | 7 | 0 | 0 |
| **Total (130)** | **94** | **32** | **4** |

"Must (accepted)" items are counted as Must: they record limits the class accepts rather than features to build.

---

## 14. Security & Integrity Acceptance Checklist (for the class)

- [ ] `git log -p | gitleaks` (or GitHub secret scanning) finds **no keys** in history.
- [ ] `.env` and `.streamlit/secrets.toml` are ignored by Git; only `*.example` files are committed.
- [ ] The app works with the **publishable key only**; `SUPABASE_SECRET_KEY` / `sb_secret_` appear only in `scripts/`.
- [ ] Supabase Security Advisor shows **RLS enabled on all tables**.
- [ ] Signed in as Customer A, I **cannot** read Customer B's orders (via the app **or** a direct API call).
- [ ] As a customer I **cannot** change my own role, insert an order directly, or change stock.
- [ ] Two simultaneous orders for the last item → **exactly one** succeeds.
- [ ] Double-clicking **Place order** or refreshing → **one** order only.
- [ ] Changing a price in session state doesn't change the order total.
- [ ] `<script>alert(1)</script>` in a form shows as plain text.
- [ ] Errors show friendly messages — no tracebacks, SQL or keys.
- [ ] No payment fields, no emails sent; confirmation saved in `outbox`.
- [ ] No analytics/trackers; usage stats disabled.
- [ ] All data uses `example.com` / made-up details; reset script clears learner data.
