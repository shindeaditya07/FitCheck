# FitCheck: Render setup (staging first, then production)

Repo: <https://github.com/shindeaditya07/FitCheck>
Written 2026-12-17; updated 2026-12-22 for the one-release model (OQ-03, PR 9): nothing is deployed until after Phase 3, then a single `v1.0.0` release. Sources: `docs/branching-and-environments.md` (sections 3, 4, 5), `docs/build-plan.md` (1.8, Deployment Architecture, CI/CD Pipeline Detail), `AGENTS.md`, `docs/integration-contracts.md`, `docs/plans/split-overview.md`, and Render's free-tier page (fetched today). Do [github-settings.md](github-settings.md) first.
Owner of this guide: **Mrunmayee**. Production and staging run on **her** Render account; Aditya writes the Dockerfiles and workflows and pairs on the first deploy.

Confidence tags: **[Certain]** = a project doc, or Render's page fetched today. **[Likely]** = strong inference. **[Guessing]** = check before relying on it.

---

## Where the repo stands (2026-12-22)

- `develop` is the default branch. Rulesets `protect-main-develop` and `protect-release-tags` are active; the old "no PR can merge" lockout is fixed (no required status checks, 0 approvals). The `staging` and `production` GitHub environments should exist; not verifiable through the API, see [github-settings.md](github-settings.md) "Status and to-do".
- Merged on `develop`: docs, plans, guides, the uv project layout and the BRD lock check (PR 8). **Still no Dockerfile, no `.github/workflows/` and no deployable app.** Aditya's skeleton PR (compose, Dockerfiles, Makefile, `ci.yml`) comes next.
- **Release model (OQ-03, decided 2026-12-22): one release.** Phases 1 to 3 run locally with `make up`; nothing is deployed until after Phase 3. The first deploy (1.8, `feature/p1-auth-deploy`) is the **final stage**, tagged `v1.0.0`; the 30-item test runs on it.
- **What you can do now:** accept the collaborator invite (github-settings.md section 2) and Part 1 (account). Parts 2 to 4 wait for the final stage.
- **Staging database (resolved by this guide, not by a new decision):** staging uses Render's **free** Postgres (one free per workspace) and production uses a **paid** one, so two environments are possible. Create the staging database only at the final stage, because the free one expires 30 days after creation.
- Your order of work: (1) accept the invite, (2) Part 1, (3) read `docs/plans/plan-mrunmayee.md` for what 1.8 expects of you, (4) at the final stage, pair with Aditya for Parts 2 to 4.

---

## Read this first

- **[Certain] You can do almost nothing on Render until after Phase 3.** Part 1 (account) is all that's possible now. Everything else waits for deliverable 1.8 (`feature/p1-auth-deploy`), the final stage of the one-release plan, which is also when `/healthz` and `/readyz` are deployed. Phases 1 to 3 run locally.
- **[Certain] The free tier will lose the user's data.** Render's free Postgres has 1 GB, one per workspace, **expires 30 days after creation**, gets a 14-day grace period and is then deleted, with **no backups**. Free web services sleep after 15 minutes idle (about a minute to wake), lose local files on every spin-down, redeploy or restart, and have **no persistent disk**. 750 free instance hours per workspace per month; all free web services stop when they run out.
  - **Staging** (synthetic closets only) can sit on all of that.
  - **Production holds the user's real closet, comfort answers and feedback** (branching doc section 3). It must **not** use the free Postgres, or the 30-item test (BRD risk 1, the real critical path) and the feedback that tunes comfort would vanish after 6 weeks. Budget a paid Postgres instance for production before Phase 1 ends. I haven't read Render's paid prices (the free page doesn't show them): read them on the create form or on Render's **Compute plans** and **Postgres pricing** pages and put the figure in `docs/adr/0003-hosting.md`.
  - The same applies to the web service: `AGENTS.md`-level thinking says the user shouldn't wait a minute for the app to wake on a phone. [Likely] A paid always-on instance for production is worth the cost; this is a decision for Aditya and Mrunmayee, recorded in ADR 0003.
- **[Certain] Hosting is Render "or equivalent"** and OQ-22 (confirm PostgreSQL, an S3-compatible private bucket and Render) is still **Open**. If either of you changes your mind, say so before Part 2.
- **[Certain] Open-Meteo's free tier is per IP address**, and Render's IPs are shared (integration-contracts section 3). The 30-minute forecast cache and last-success fallback cover this.
- **Same region for everything.** [Likely] Singapore is nearest to India. [Guessing] Render's free page doesn't list regions; confirm **Singapore** appears in the region dropdown. A service's internal database URL works only inside the same region.

| Part | What | When | Cost |
|---|---|---|---|
| 1 | Account | Now | Free |
| 2 | Staging API service, deploy hook, GitHub wiring | Final stage, once 1.8's first image has built | Free (sleeps) |
| 3 | Staging Postgres | Final stage, when the hosted API first needs a database | Free for 30 days |
| 4 | Production API, Postgres and static frontend | After staging checks pass, before the 30-item test | **Paid Postgres** |
| 5 | Variables and services that arrive later (photo bucket, model key) | By phase | n/a |
| 6 | Uptime monitor (optional) | After 1.8 | Free plan |

**[Certain] What is hosted** (build plan Deployment Architecture): a **static frontend** (CDN), a **FastAPI API service** (Docker), **PostgreSQL**, and from Phase 3 a **private S3-compatible bucket** plus the model provider (outbound only). Phase 1 has no photos, so no bucket yet (build plan 1.8).

---

## Part 1. Now: account (Mrunmayee)

1. <https://render.com> → **Get Started** → **GitHub** → authorize.
2. Keep the default workspace. [Likely] Render's GitHub authorization lets it see repos; give it access only to `shindeaditya07/FitCheck` if it asks. She can only see the repo if Aditya has made her a collaborator (github-settings.md section 2).
3. [Likely] Optional: **+ New** → **Project** → name `FitCheck` → two environments, `staging` and `production`. This only groups services in the dashboard.
4. Add Aditya as a team member **only if** you want him to operate it (pairing sessions are fine over a screen share). [Guessing] Adding members on free workspaces may not be allowed or may cost; check the Team settings page.

Nothing else is possible until an image exists.

---

## Part 2. Staging API service (after the first `staging.yml` run)

**Start condition:** `feature/p1-auth-deploy` work has a Dockerfile and `staging.yml`, and the image-build job has run green once (Actions tab). [Certain] The deploy job after it will fail that first time because the hook secret doesn't exist yet. That's expected; you fix it in 2.6.

### 2.0 Where does the image live?
`branching-and-build-sequence.md` leaves this to the workflow. Two options; decide before the pairing session:
- **GitHub Container Registry (`ghcr.io`), public package.** No credentials on Render; images contain code and no secrets (AGENTS.md: keys server-side only). The package must be public: **your profile → Packages → the API image → Package settings → Danger Zone → Change visibility → Public**. [Likely] New packages start private. Also check **Manage Actions access** lists `FitCheck` with **Write**.
- **Render builds from the repo.** Simpler but needs the repo connected and bypasses the "exact image tag" idea in branching doc section 5.
[Likely] This guide assumes ghcr.io; if Aditya's workflow differs, follow it.

### 2.1 Find the image tag
GitHub → Packages → the API image → copy the newest tag (build plan: images are tagged by branch and SHA). The URL has the form `ghcr.io/shindeaditya07/<path as shown>:<tag>`. [Guessing] The exact path depends on `staging.yml`; **copy it from the package page**. You enter it once; later deploys replace the image through the hook.

### 2.2 Create the service
1. Dashboard → **+ New** → **Web Service** → **Existing Image**.
2. Image URL from 2.1. Credential: none (public). → **Connect**.
3. **Name**: `fitcheck-api-staging`. **Region**: Singapore. **Instance Type**: **Free**.
4. **Environment Variables** (for `SECRET_KEY`, click **Generate**, don't type):

   | Key | Value |
   |---|---|
   | `PORT` | the port the image listens on (read the Dockerfile) |
   | `ENVIRONMENT` | `staging` |
   | `SECRET_KEY` | **Generate** (distinct per environment, branching doc section 4) |
   | `BASE_URL` | `https://fitcheck-api-staging.onrender.com` (fix in 2.4 if Render shows a different URL) |
   | `CORS_ALLOWED_ORIGINS` | the staging frontend's exact origin (Part 2b); until it exists, `BASE_URL` |
   | `TRUSTED_PROXY_HOPS` | `1` [Likely: Render puts one proxy in front] |
   | `OPEN_METEO_BASE_URL`, `OPEN_METEO_GEOCODING_URL` | the defaults in `.env.example` (no key needed) |
   | `FORECAST_CACHE_MINUTES` | `30` |
   | `MODEL_PROVIDER` | the **fake client** until Phase 3 (llm-keys-setup.md) |
   | `LLM_DAILY_BUDGET_INR` | a low number, set deliberately once a live provider is configured |
   | `USER_EMAIL`, `USER_PASSWORD_HASH` | a **test** account for staging, not the real user's (branching doc section 3). Hash from `make user-hash` run by Aditya; paste with no quotes |
   | `ADMIN_TOKEN_HASH` | a test value |

   Don't add `DATABASE_URL` or `STORAGE_*` yet.
   [Likely] **Confirm every name against `.env.example`** once it exists; if it differs, it wins.
5. **Advanced**:
   - **Health Check Path**: `/healthz`. [Guessing: 1.8 defines `/healthz` and `/readyz`; the reference project's contract was that `/healthz` never touches the database and `/readyz` returns 503 while it's down. Check FitCheck's `spec.md` section 14 and AGENTS.md when the endpoints exist.] Don't point Render at `/readyz`, or a healthy service could be restarted while the database is down.
   - **Docker Command**: leave empty. If Render refuses an empty command, paste the exact `CMD` from the Dockerfile. **Don't add migration commands**: migrations are a separate step, never during API startup. [Likely: same rule as the reference project; check ADR and Makefile.]
6. **Deploy Web Service**. Wait for **Live** (2 to 5 minutes the first time).
7. Open `<URL>/healthz` → OK.

### 2.2b Static frontend (staging)
1. **+ New** → **Static Site** → connect `shindeaditya07/FitCheck`, branch `develop`.
2. **Root directory** `apps/web`. **Build command** the one in `package.json` [Guessing: `npm ci && npm run build`]. **Publish directory** the build output [Guessing: `dist`, or `build`; Vite and Create React App differ]. Aditya tells you.
3. **Environment variables**: only the API's public URL, if the frontend needs it at build time. [Certain] **Nothing secret** may go here: anything in the frontend bundle is public (AGENTS.md).
4. [Likely] Add a rewrite so any path serves `index.html`, which a single-page app needs for deep links (Redirects/Rewrites → `/*` to `/index.html`, action Rewrite).
5. Copy its URL into the API's `CORS_ALLOWED_ORIGINS`.
[Likely] Static sites are free and don't sleep. Confirm the build path and cookie behaviour with Aditya: session cookies across two different `onrender.com` subdomains may need a shared parent domain or a proxy. This is a **design question for 1.8**, not something a settings page can fix; raise it early.

### 2.3 Turn off Render's own auto-deploy for the API
**Settings** → **Auto-Deploy** → **Off**. **Only GitHub Actions deploys**, through the hook, with an exact image tag (branching doc section 5).

### 2.4 Check the real URL
Render only gives `fitcheck-api-staging.onrender.com` if the name is free; otherwise it adds a suffix. Use the URL shown at the top of the service page. If it differs: **Environment** → edit `BASE_URL` and `CORS_ALLOWED_ORIGINS` → **Save, rebuild, and deploy**. [Certain] URLs the app builds come from `BASE_URL`, never request headers, so a wrong value here breaks things.

### 2.5 Copy the deploy hook
**Settings** → **Deploy Hook** → copy `https://api.render.com/deploy/srv-…?key=…`. Treat it like a password: anyone with the URL can redeploy. If it leaks, **Regenerate** on the same screen and update GitHub.

### 2.6 Put it in GitHub and run
1. Add the secret `RENDER_STAGING_API_DEPLOY_HOOK` and the variable `STAGING_API_URL` (no trailing slash) in the GitHub `staging` environment: github-settings.md section 12. **Note:** only a repo admin (Aditya) can add environment secrets; do it together, reading the value from your Render screen. Never paste it into chat.
2. GitHub → **Actions** → the failed **Staging deploy** run (name may differ) → **Re-run all jobs**.
3. Expected (build plan `staging.yml`): CI jobs ✓ → image pushed ✓ → hook called ✓ → synthetic check: seed a synthetic closet, request a recommendation for each occasion, expect a valid response in under 10 s. [Likely] The synthetic check can't pass until Part 3 is done, so expect failures until then.

**If it fails**
- *A configuration-check step fails*: a secret or variable name is misspelled, or it was added at repository level instead of the `staging` environment.
- *"unauthorized" or "not found" pulling the image*: the package is private or the path in 2.1 is wrong.
- *"No open ports detected" / never Live*: `PORT` is missing or doesn't match the container.
- *"Staging did not become ready"*: a sleeping free instance takes about a minute to wake. Re-run once, then read **Logs**.

---

## Part 3. Staging Postgres

Create this **at the final stage, when the hosted API needs a database**, not before: the free one expires 30 days after creation. **Set a calendar reminder for day 25** and write the date in `docs/runbook.md`. Keep a scratch file for the two URLs; delete it afterwards. Never paste a URL or password into chat.

1. **+ New** → **Postgres**. **Name** `fitcheck-staging-db`, **Database** `fitcheck`, **User** `fitcheck`. **Region**: same as the API. **Version**: newest offered. **Instance Type**: **Free**. **Create Database**; wait for **Available**.
2. Open it → **Connect**: **Internal** tab (used by the API on Render) and **External** tab (used from your laptop). [Likely] The app uses SQLAlchemy 2 async, so each URL starts `postgresql+asyncpg://`; **confirm the driver prefix against `.env.example`** (AGENTS.md: SQLAlchemy 2, Alembic).
3. API service → **Environment** → add `DATABASE_URL` = the **Internal** URL → **Save, rebuild, and deploy**.
4. Migrations (from the laptop, PowerShell, one line at a time). Migrations are a separate step, never at startup:
   ```powershell
   cd C:\Aditya_Personal\Portfolio\FitCheck
   ```
   ```powershell
   git checkout develop
   ```
   ```powershell
   git pull
   ```
   ```powershell
   uv sync
   ```
   ```powershell
   $env:DATABASE_URL="<External URL with the driver prefix from step 2>"
   ```
   ```powershell
   make migrate
   ```
   Replace everything in `< >`, brackets included. The variable lasts for that window only. [Guessing] The Makefile target name may differ; use what `make help` or the Makefile shows. `connection refused` or a timeout usually means the Internal URL was used; use External.
5. [Likely] FitCheck's schema (build plan 1.3) has no vector columns, so you don't need `CREATE EXTENSION vector` as in the reference project. If a migration asks for an extension, the migration should create it; tell Aditya.
6. Check readiness: open `<API URL>/readyz`. [Guessing] It should report database and migrations at head; 503 naming the failing component otherwise. Check the spec for what `/readyz` verifies once 1.8 exists.

Re-run `make migrate` against each environment after any release that adds a migration. Migrations are backward compatible for one release so a rollback needs no downgrade (branching doc section 5).

---

## Part 4. Production (before the 30-item test)

Production differs from staging in these ways; everything else repeats Parts 2 to 3 with the names below.

| Setting | Production |
|---|---|
| Services | `fitcheck-api-production`, `fitcheck-web-production` (static), `fitcheck-db-production` |
| Image | The tagged image (`v1.0.0`, later `v1.x.0`), deployed by `release.yml` after Aditya approves in the GitHub `production` environment |
| `ENVIRONMENT` | `production` |
| `SECRET_KEY` | A **different** generated value |
| `USER_EMAIL`, `USER_PASSWORD_HASH` | The **real user's**, set by Mrunmayee only; Aditya never needs the hash value |
| Postgres plan | **Paid.** Never the free one (see "Read this first") |
| Instance type | [Likely] Paid and always on; confirm in ADR 0003 |
| Auto-deploy | Off; deploys only via `release.yml` and the production hook |

1. Create the production hook secret `RENDER_PRODUCTION_API_DEPLOY_HOOK` and variable `PRODUCTION_API_URL` in the GitHub `production` environment (github-settings.md section 12).
2. [Certain] Build plan: the production smoke check is `/readyz` 200 plus a forecast for a fixed test city. It never calls a route that reads the user's data.
3. [Certain] **The user's data never copies to staging or local, and never goes into an eval fixture** (branching doc section 3; NFR-01). To debug a production problem, use aggregate metrics, content-free logs and a synthetic closet on staging.
4. Tell the user plainly who operates the storage (OQ-02, C10): Mrunmayee holds the Render account and can technically read the database. Record it in `docs/open-questions.md` OQ-02.
5. **Releases and rollback** (branching doc section 5): Mrunmayee merges `develop` into `main` with a merge commit, tags `v1.0.0` (one release; later refinements `v1.x.0`), Aditya approves the deploy, the smoke check runs. Rollback is redeploying the previous tag. Practise a rollback on staging before the first production tag.

---

## Part 5. Arrives later

| When | What |
|---|---|
| 3.1 | `MODEL_PROVIDER` (changed from the fake), `MODEL_API_KEY`, `RANK_MODEL`, `VISION_MODEL`, `*_PRICE_INR_PER_1M`, `LLM_DAILY_BUDGET_INR`. See llm-keys-setup.md. Use separate staging and production keys. |
| 3.4 | **Photo bucket.** Render has no object storage in the pieces this guide uses; the build plan wants a private S3-compatible bucket with no public access, photos streamed only through the API after an ownership check, and no presigned or public URLs (AGENTS.md). Choosing the bucket host is OQ-22 and `docs/adr/0001-database-and-storage.md`. Then set `STORAGE_ENDPOINT`, `STORAGE_BUCKET`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY` on the API only, with a bucket-scoped key. I haven't compared hosts or prices; do that when 3.4 starts. |
| Any phase | `UPLOAD_MAX_BYTES`, `WEATHER_RETENTION_DAYS` (default 30), `PRESCORE_WEIGHTS`, `RANK_TIMEOUT_SECONDS`, from `.env.example` |

**Never** put these values in GitHub (except deploy hooks) or in an image.

**Cost warning:** once the provider is no longer the fake client, anyone who can log in can spend your money. The only brake is `LLM_DAILY_BUDGET_INR`, after which the app falls back to the deterministic ranking (integration-contracts section 5). Keep it low on staging.

## Part 6. Uptime monitor (optional)

[Likely] UptimeRobot's free plan: <https://uptimerobot.com> → **+ New monitor** → HTTP(s) → `<production API URL>/readyz` → email alert. **Don't point it at free staging**: pinging every few minutes keeps a free service awake and burns the 750 free hours.

---

## Doc conflicts and gaps affecting Render

1. **Free Postgres and sleeping instances versus real data**: production needs paid Postgres (above). ADR 0003 should record this.
2. **Photo bucket host** is undecided (OQ-22, ADR 0001). Phase 3 only.
3. **Squash versus merge commits** and **GitHub secrets for application keys**: see github-settings.md sections 3 and 13.
4. **Deploy command names**: build plan lists `make deploy-staging` / `make deploy-prod`, while branching doc section 5 deploys through `staging.yml` and `release.yml`. Both can coexist; this guide uses the workflow-and-hook path.
5. **Frontend hosting and cookies across two domains** (static site and API on different `onrender.com` subdomains) is a 1.8 design question for the two of you.
