# ChocoOrchard — Demo E-commerce App (Training)

A demo online store for fruit-shaped chocolates, built for **learning and training only**.
No real payments are taken and no real emails are sent.

- **UI:** Streamlit
- **Database, sign-in, file storage:** Supabase
- **Hosting example:** Streamlit Community Cloud

> Status: Home, Shop, session cart and no-payment checkout are built (guest checkout for now). Sign-in, saved emails and the Owner area come next.

---

## Folder Structure

```
chocoorchard-streamlit/
├── streamlit_app.py            # Entry point Streamlit runs; calls app/streamlit_app.py
├── requirements.txt            # App packages (pinned)
├── requirements-dev.txt        # Developer tools: pytest, Ruff, pip-audit, pre-commit
├── pyproject.toml              # Ruff and pytest settings
├── .pre-commit-config.yaml     # Checks run on every commit (secret scan, Ruff)
├── .github/workflows/checks.yml  # Same checks on every pull request
├── .env.example                # Template for local environment variables
├── .gitignore                  # Keeps secrets and junk out of Git
├── .streamlit/
│   ├── config.toml             # Theme (cream, chocolate — doc 02 §3.2) and app settings
│   └── secrets.toml.example    # Template for Streamlit secrets
├── app/
│   ├── streamlit_app.py        # Page setup, theme, top navigation, footer
│   ├── routes.py               # The st.Page objects, shared by navigation and links
│   ├── views/                  # One file per screen (render() function): home, shop, cart, checkout, order_confirmation
│   ├── components/             # Reusable UI pieces: header, product card, cart line, forms
│   ├── services/               # Talks to Supabase: auth, products, cart, orders, storage, outbox emails
│   ├── models/                 # Data shapes: Product, User, Order, OrderItem
│   ├── utils/                  # Helpers: formatting, validation, session state
│   └── config/                 # Settings loader (reads secrets / .env)
├── assets/
│   ├── images/                 # Logo, banners, placeholder product images
│   └── styles/                 # Custom CSS
├── docs/
│   ├── requirements/           # Product & user stories, UI/UX, non-functional requirements
│   ├── architecture/           # Diagrams, data model, design decisions
│   ├── deployment/             # How to deploy to Streamlit Community Cloud
│   └── planning/               # Backlog, sprint plans, task lists
├── supabase/
│   ├── migrations/             # SQL to create tables, policies (RLS) and storage buckets
│   └── seed/                   # Demo data: 13 products, categories
├── tests/
│   ├── unit/                   # Tests for single functions (cart totals, validation)
│   └── integration/            # Tests that use Supabase (checkout, stock deduction)
└── scripts/                    # Helper scripts (seed database, reset demo data)
```

Empty folders contain a `.gitkeep` file so Git keeps them.

### Where things go

| I want to… | Put it in |
|---|---|
| Add a new screen | `app/views/` (then register it in `app/routes.py`) |
| Make a reusable UI widget | `app/components/` |
| Read or write Supabase data | `app/services/` |
| Describe a table/record in Python | `app/models/` |
| Change a database table | new SQL file in `supabase/migrations/` |
| Add demo data | `supabase/seed/` |

---

## Getting Started (local)

1. Install Python **3.11+** (the pinned Streamlit and Supabase packages need it).
2. Create a virtual environment and install packages:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
   pip install -r requirements-dev.txt     # app packages + developer tools
   pre-commit install                      # turn on the commit checks
   ```
3. Copy the secret templates and fill in your Supabase values:
   ```bash
   cp .env.example .env
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```
4. Run the app:
   ```bash
   streamlit run streamlit_app.py
   ```

## Secrets — important

| File | Commit to Git? |
|---|---|
| `.env.example`, `.streamlit/secrets.toml.example` | Yes (empty templates) |
| `.env`, `.streamlit/secrets.toml` | **Never** (blocked by `.gitignore`) |

- The app uses only the Supabase **publishable key** (`sb_publishable_…`), protected by Row Level Security.
- The **secret key** (`sb_secret_…`) is for the teacher's local seed/reset scripts only. Never put it in the app or on Streamlit Cloud.
- A secret scanner (gitleaks) runs on every commit and pull request. If a key ever leaks, follow the steps in the deployment guide (§8).

## Demo Data: Seed and Reset

The scripts are written in build step 1 (doc 00 §13). They read `SUPABASE_URL` and `SUPABASE_SECRET_KEY` from your local `.env` and are run by the teacher only.

```bash
# Database setup, in this order (or paste each file into the Supabase SQL Editor):
psql "$DATABASE_URL" -f supabase/migrations/20261203000100_catalog_categories_products.sql
psql "$DATABASE_URL" -f supabase/migrations/20261203000200_orders_place_order.sql   # orders + place_order()
# Catalog seed (7 categories, 13 chocolates). Safe to run again; it also resets stock.
psql "$DATABASE_URL" -f supabase/seed/01_catalog.sql    # or paste it into the Supabase SQL Editor

# Coming later:
python scripts/seed.py         # first setup: categories, 13 products, demo accounts
python scripts/reset_demo.py   # before/after class: deletes learner data and restores seed data (asks to confirm)
```

Demo account passwords come from `.env` values (see `.env.example` once the scripts exist). They are never written in the repo.

## Checks and Tests

```bash
ruff check .                     # lint
ruff format .                    # format
python -m pytest tests/unit -q   # unit tests (no database needed)
python -m pytest tests/integration -q   # needs a separate TEST Supabase project in .env — never the class demo project
psql "$TEST_DATABASE_URL" -v ON_ERROR_STOP=1 -f supabase/tests/catalog_rls_test.sql   # security rules (TEST database only)
psql "$TEST_DATABASE_URL" -v ON_ERROR_STOP=1 -f supabase/tests/orders_place_order_test.sql  # orders + stock deduction (TEST database only)
pip-audit -r requirements.txt    # known vulnerabilities in packages
pre-commit run --all-files       # secret scan + Ruff, same as on commit
```

The same checks run on every pull request (`.github/workflows/checks.yml`).

## Deploying

See [docs/deployment/streamlit-community-cloud.md](docs/deployment/streamlit-community-cloud.md).

## Notes for builders

- Screens live in `app/views/` as `render()` functions. `app/routes.py` wraps them in `st.Page`, and `app/streamlit_app.py` registers them with `st.navigation`.
- Streamlit Cloud's file system is temporary. Order confirmation emails are saved in the Supabase **`outbox` table** by `place_order`; the local `emails/` folder is for development only.

## Requirements

Start with [docs/requirements/00-consolidated-requirements.md](docs/requirements/00-consolidated-requirements.md).
