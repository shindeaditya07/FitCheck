# FitCheck: Branching and Environments

**Version:** 1.0 (2026-12-08)
**Status:** Active. Defines the Git workflow, the branch plan, environments, configuration and promotion path.

**Difference from the reference project:** no `release/*` branches and no non-prod environment. FitCheck has one user, four phases and no release rehearsal to stage, so those add ceremony without catching anything staging does not.

---

## 1. Branch Model

| Branch | Purpose | Deploys to |
|---|---|---|
| `main` | Production-ready. Only receives merges from `develop` at a phase end, or hotfixes. Protected | Production (on `v*` tag) |
| `develop` | Integration branch. All feature branches merge here. Protected | Staging (automatic) |
| `feature/p<phase>-<slug>` | One branch per build-plan deliverable group | CI only |
| `hotfix/<slug>` | Urgent fix from `main`; merged to `main` and `develop` | Production after tag |

Rules:
- Branch from `develop`; merge by pull request with CI green. Squash merge. Delete the branch after merge.
- Commits follow Conventional Commits and cite requirement or rule IDs where relevant (`feat(rules): require waterproof outer above 40% rain [ELIG-02, FR-07]`).
- A branch merges only when its validation command (below) passes and `make brd-check` and `make copy-check` are green.
- Changing `rules_table.yaml` thresholds is its own branch (`feature/rules-<slug>`): `rules_version` bump, updated rules cases, and the reason (usually feedback data).
- Replacing the BRD PDF is its own branch (`feature/brd-<version>`): new PDF, `.brd_lock` update, and a list of affected docs, code and tests.
- Never force-push `develop` or `main`.

---

## 2. Branch Plan

### `feature/p1-foundation`
- **Contains:** 1.1 repo, 1.2 data contract, BRD lock and copy check, 1.3 DB schema
- **Merges into:** `develop`
- **Depends on:** nothing
- **Validation:** `make lint && make test && make brd-check && make copy-check`

### `feature/p1-weather-rules`
- **Contains:** 1.4 location and forecast, 1.5 rules table and engine, 1.6 composition and pre-score
- **Merges into:** `develop`
- **Depends on:** `feature/p1-foundation`
- **Validation:** `make test && make eval-smoke` (100% rules cases)

### `feature/p1-closet-today`
- **Contains:** 1.7 manual closet and Today page
- **Merges into:** `develop`
- **Depends on:** `feature/p1-weather-rules`
- **Validation:** `make test && make check-types`; manual check at 375 px

### `feature/p1-auth-deploy`
- **Contains:** 1.8 user auth and private deploy
- **Merges into:** `develop`, then `main` with tag `v1.0.0`
- **Depends on:** all Phase 1, 2 and 3 branches merged (one release, deployed once at the end; OQ-03, 2026-12-22)
- **Validation:** `make test`; staging synthetic check green
- **Then:** 1.9 thirty-item test runs on production. Not a branch; later changes ship as further releases.

### `feature/p2-comfort-feedback`
- **Contains:** 2.1 setup flow, 2.3 feedback, 2.6 retention sweep
- **Merges into:** `develop`
- **Depends on:** Phase 1 branches merged to `develop`
- **Validation:** `make test && make eval-smoke && make brd-check`

### `feature/p2-style-metrics`
- **Contains:** 2.2 style seed, 2.4 style term in pre-score, 2.5 metrics page
- **Merges into:** `develop`
- **Depends on:** `feature/p2-comfort-feedback`
- **Validation:** `make test && make eval-smoke && make copy-check`

### `feature/p3-ranking`
- **Contains:** 3.1 model client, 3.2 validators and fallback, 3.3 ranking prompt and eval
- **Merges into:** `develop`
- **Depends on:** Phase 2 branches merged to `develop`
- **Validation:** `make test && make eval-smoke && make eval MAX_COST_INR=50`

### `feature/p3-photos`
- **Contains:** 3.4 private photo storage, 3.5 photo tagging with confirmation
- **Merges into:** `develop`
- **Depends on:** `feature/p3-ranking` (model client); OQ-01 and OQ-02 answered
- **Validation:** `make test && make eval-tags MAX_COST_INR=50`

### `feature/p3-gaps-hardening`
- **Contains:** 3.6 gap analysis, 3.7 injection fixtures, 3.8 runbook and README
- **Merges into:** `develop`
- **Depends on:** `feature/p3-ranking`, `feature/p3-photos`
- **Validation:** `make test && make eval-smoke && make eval MAX_COST_INR=50 && make brd-check`

### Dependency graph

```
p1-foundation ─> p1-weather-rules ─> p1-closet-today ─> p2-comfort-feedback ─> p2-style-metrics
                                                                              │
                                                  p3-ranking ─┬─> p3-photos ──┤
                                                              └───────────────┴─> p3-gaps-hardening
                                                                                          │
                                                       p1-auth-deploy ─> v1.0.0 ─> [30-item test]
```

`p3-photos` cannot start until the user has agreed to photograph their wardrobe and photo hosting is decided (BRD section 14).

---

## 3. Environments

| Environment | Branch / trigger | Hosting | Data | Model provider | Purpose |
|---|---|---|---|---|---|
| Local | any | Docker Compose (db, minio, api, web) | Synthetic reference closets | Fake client; live only for evals | Development |
| CI | every PR | GitHub Actions | Fixtures only | Fake client only. Zero live calls; Open-Meteo replayed | Gates |
| Staging | `develop` merge | Render | Synthetic reference closets only | Live, low daily budget | Integration, synthetic check |
| Production | `v*` tag, approval | Render | The user's real closet, photos and feedback | Live | The app |

**The user's real data exists only in production.** It is never copied to staging or local, never used as an eval fixture, and never committed (NFR-01). Debugging a production problem uses aggregate metrics, logs without content, and reproduction on staging with a synthetic closet.

---

## 4. Configuration

All differences between environments are environment variables, read through one typed `Settings` object. `.env.example` lists every variable with a comment; `.env` is gitignored.

| Variable | Notes |
|---|---|
| `ENVIRONMENT` | local, ci, staging, production |
| `DATABASE_URL` | PostgreSQL |
| `SECRET_KEY` | Signs sessions and CSRF tokens. Distinct per environment |
| `USER_EMAIL`, `USER_PASSWORD_HASH` | The single user. Generate the hash with `make user-hash` |
| `ADMIN_TOKEN_HASH` | For the aggregate metrics endpoint (DR-10) |
| `TRUSTED_PROXY_HOPS` | Number of trusted proxies for client IP |
| `CORS_ALLOWED_ORIGINS`, `BASE_URL` | Exact origins |
| `STORAGE_ENDPOINT`, `STORAGE_BUCKET`, `STORAGE_ACCESS_KEY`, `STORAGE_SECRET_KEY` | Private bucket; MinIO locally |
| `UPLOAD_MAX_BYTES` | Default 10485760 |
| `OPEN_METEO_BASE_URL`, `OPEN_METEO_GEOCODING_URL`, `OPEN_METEO_API_KEY` | Key empty on the free tier; set for a commercial plan |
| `FORECAST_CACHE_MINUTES` | Default 30 |
| `MODEL_PROVIDER`, `RANK_MODEL`, `VISION_MODEL`, `MODEL_API_KEY` | Provider adapter and models |
| `*_PRICE_INR_PER_1M` | Input and output prices per model; zero prices block live evals |
| `LLM_DAILY_BUDGET_INR` | DR-04 |
| `RANK_TIMEOUT_SECONDS` | Default 6 |
| `PRESCORE_WEIGHTS` | JSON; recorded per recommendation |
| `WEATHER_RETENTION_DAYS` | Default 30 (BRD section 8) |

Rules thresholds are **not** environment variables. They live in `rules_table.yaml`, versioned with the code, so every environment runs the same rules for the same commit.

Secrets live in the hosting provider's secret store or GitHub Actions secrets, never in the repository, an image or the browser bundle.

---

## 5. Promotion Path

1. `feature/*` PR into `develop`; CI green; squash merge.
2. `staging.yml` deploys `develop`; seeds a synthetic closet; runs the synthetic check (one recommendation per occasion, valid and under 10 s).
3. Once, when all three phases are done (one release, OQ-03): merge `develop` into `main`; tag `v1.0.0`; later refinements get `v1.x.0`; `release.yml` requires CI green on the tagged commit, deploys after approval and runs the production smoke check: `/readyz` 200 and a forecast for a fixed test city. It never calls a route that reads the user's data.
4. Merge `main` back into `develop` if a hotfix landed.

Rollback: redeploy the previous tag. Migrations are backward compatible for one release so a rollback does not need a downgrade.
