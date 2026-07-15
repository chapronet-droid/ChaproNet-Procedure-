# Deploying the ChaproNet Estimator for Team Access

This gets the app onto a real URL your whole team can open from anywhere, with
a shared password gate and a hosted database so saved estimates survive
restarts. Everything below is free-tier. I've prepared the code and committed
it to a local git repository already (`git log` shows one commit); the
remaining steps need your own accounts, so they're manual.

## 1. Create a GitHub repository and push the code

1. Go to https://github.com and sign in (or create a free account).
2. Click **New repository**. Name it something like `chapronet-estimator`.
   Choose **Private** (this is internal business pricing data - keep it out
   of public search).
3. Do **not** check "Add a README" or ".gitignore" - this project already has
   both. Click **Create repository**.
4. GitHub will show you a remote URL like
   `https://github.com/YOUR-USERNAME/chapronet-estimator.git`. Back in your
   terminal, from the project folder, run:
   ```
   git remote add origin https://github.com/YOUR-USERNAME/chapronet-estimator.git
   git branch -M main
   git push -u origin main
   ```
   You'll be prompted to sign in to GitHub the first time (a browser window
   opens, or you'll need a Personal Access Token if prompted for a password -
   GitHub's own docs cover creating one under Settings > Developer settings >
   Personal access tokens).

## 2. Create a free hosted Postgres database (Neon)

This replaces the local SQLite file so estimates persist across redeploys.

1. Go to https://neon.tech and sign up for a free account (you can sign in
   with the same GitHub account).
2. Create a new project (any name, e.g. "chapronet-estimator").
3. On the project dashboard, find the **Connection String** (sometimes under
   "Connection Details"). It looks like:
   ```
   postgresql://user:password@ep-something.region.aws.neon.tech/dbname?sslmode=require
   ```
4. Copy it, but change the scheme prefix from `postgresql://` to
   `postgresql+psycopg2://` (SQLAlchemy needs the `+psycopg2` driver name).
   You'll paste this into Streamlit's secrets in step 4 below.

(Supabase is an equally good free alternative if you prefer it - the
connection string format is similar, just get it from Supabase's "Connection
Pooling" or "Database" settings page and apply the same `+psycopg2` prefix
change.)

## 3. Deploy on Streamlit Community Cloud

1. Go to https://share.streamlit.io and sign in with your GitHub account.
2. Click **New app**.
3. Pick your `chapronet-estimator` repository, branch `main`, and set the
   main file path to:
   ```
   app/main.py
   ```
4. Click **Deploy**. It will fail on first boot (no secrets configured yet) -
   that's expected, continue to the next step.

## 4. Configure secrets (password + database connection)

1. On the deployed app's page, click the **⋮** menu > **Settings** > **Secrets**.
2. Paste this, replacing both placeholder values with your real ones:
   ```toml
   app_password = "choose-a-real-team-password-here"

   [connections.estimates_db]
   url = "postgresql+psycopg2://user:password@ep-something.region.aws.neon.tech/dbname?sslmode=require"
   ```
3. Save. The app will automatically restart and connect to the real database.

## 5. Test it

1. Open the app's URL (shown at the top of its Streamlit Cloud page, looks
   like `https://chapronet-estimator-xxxxx.streamlit.app`).
2. Enter the team password you set in step 4.
3. Walk through the wizard, save a test estimate, then check Section 14
   (Saved Estimates) shows it.
4. Share that URL (not the password, separately) with your team - anyone with
   the URL and password can now use it from anywhere.

## Updating the app later

Any time you (or I) change the code:
```
git add -A
git commit -m "describe the change"
git push
```
Streamlit Community Cloud watches the GitHub repo and automatically
redeploys within a minute or two of a push. No manual redeploy step needed.

## Updating the shared password or database connection

Go back to the app's **Settings > Secrets** panel on Streamlit Community
Cloud and edit the values there - never put real passwords or database
credentials in the code or in git.

## Local development is unaffected

Your local `.streamlit/secrets.toml` (already created, gitignored) still
points at the local SQLite file, so running the app locally on your own
machine works exactly as before, completely separate from the deployed
team version.
