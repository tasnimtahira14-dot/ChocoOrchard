# Deploying to Streamlit Community Cloud

> Training example. Uses a free Supabase project and a free Streamlit Community Cloud account.
> Requirements: doc 03 §10 (deployment) and §2 (security). Free-tier limits change — check them before each course.

## 1. Before you start
- A GitHub account with this project pushed to a repository
- A Supabase project (database, sign-in and storage)
- A Streamlit Community Cloud account, signed in with GitHub
- GitHub **secret scanning and push protection** turned on for the repository (Settings → Code security)

## 2. Prepare Supabase
1. Create a project at supabase.com.
2. Apply the SQL files in `supabase/migrations/` in order (Supabase CLI `supabase db push`, or the SQL Editor).
3. Load demo data with the seed script (see the README). It uses the **secret key** from your local `.env` — never from the app.
4. **Storage:** create the `product-images` bucket with **public read**, and storage policies that allow upload, update and delete **only for the owner** (NFR-SEC-14).
5. **Auth settings:**
   - Turn **email confirmation off** — the demo never sends emails (NFR-AUTH-11). This is a documented exception; a real app keeps it on.
   - Password rules: at least 8 characters, letters and digits (NFR-AUTH-02).
   - Keep the built-in **rate limits** on (NFR-AUTH-10).
   - Set **Site URL** and redirect URLs to the deployed app address once you have it (§4) (NFR-DEP-08).
6. **Security check:** open the **Security Advisor** and confirm there are no "RLS disabled" or function `search_path` warnings (NFR-SEC-07, NFR-SEC-12).
7. Copy the **Project URL** and the **publishable key** (starts with `sb_publishable_`) from the project's API keys page. Supabase may rename menus; look for "API Keys".

## 3. Check the repository
- `streamlit_app.py` is at the repository root.
- `requirements.txt` pins exact versions (developer tools live in `requirements-dev.txt`).
- `.env` and `.streamlit/secrets.toml` are **not** committed: `git check-ignore .env .streamlit/secrets.toml` prints both.
- `pre-commit run --all-files` passes (includes the gitleaks secret scan).

## 4. Deploy
1. In Community Cloud, click **Create app** → deploy from GitHub.
2. Choose the repository and the `main` branch; set **Main file path** to `streamlit_app.py`.
3. Open **Advanced settings**, choose **Python 3.11** or later, and paste into **Secrets**:
   ```toml
   [supabase]
   url = "https://YOUR-PROJECT.supabase.co"
   publishable_key = "sb_publishable_..."
   storage_bucket = "product-images"
   ```
4. Click **Deploy**, then go back to Supabase Auth settings and set the **Site URL** to the app address.

> **Never** paste the secret key (`sb_secret_...`) into the app's secrets. The app works with the publishable key only; Row Level Security does the protecting.

## 5. After deploying
- Pushing to `main` redeploys the app automatically. Merge to `main` only after the `checks` workflow passes.
- Change secrets anytime in *App → Settings → Secrets*.

## 6. Things to know
- The app's file system is **temporary**: files written at runtime are lost on restart. That's why confirmation emails are saved in the **`outbox` table** by `place_order` (US-20). The local `emails/` folder is for development only.
- Free apps go to sleep when unused; free Supabase projects can be **paused** after a period of inactivity. Both wake up again — see the checklist below.

## 7. Teacher checklist (NFR-DEP-07, NFR-PRIV-12)

**Before class**
1. Open the Supabase dashboard; resume the project if it is paused.
2. Open the app URL and wait until the home page loads (wakes the app).
3. Run the reset script so everyone starts from fresh seed data.
4. Sign in once as the owner and once as `jane@example.com` to confirm both work.

**After class**
1. Run the reset script to delete everything learners entered.
2. If any secret was shown on screen or shared by mistake, follow §8.

## 8. If a key leaks (NFR-SEC-05)
1. **Rotate it immediately** in Supabase (create a new key, then revoke the old one).
2. Update the new value in `.env` and/or Streamlit Cloud secrets.
3. Remove the key from Git history (e.g. `git filter-repo`), then force-push — deleting the file in a new commit is **not** enough, because old commits still contain it.
4. Tell the class what happened: it's a useful lesson.
