# FitCheck: Build Plan

**Version:** 1.0 (2026-12-08)
**Spec reference:** `spec.md` v1.0
**Status:** Active. This document schedules and explains the build. The spec and the BRD are the source of truth for behaviour; this document explains rationale and order of work.

---

## Overview

FitCheck is built in the BRD's four phases (BRD section 13). Each phase has a clear deliverable and a `make` target that validates it. No phase begins until CI passes for the previous phase. The rules cases, the seeded bad-rankings corpus and the reference closets are built before the ranking model is called.

**Core principle:** build the thing that can tell you if you are right before building the thing you want to be right. The rules table and its edge-case tests come before composition; the ranking validators and fallback come before the model.

**The real critical path is not code.** It is the user logging 30 items (BRD section 11, highest risk: High likelihood, High impact). Under the one-release model (OQ-03, decided 2026-12-22) the app is built and run locally through Phases 1 to 3, deployed once, and the 30-item test runs on that release; refinements ship as later releases.

**Estimate:** Phase 1 core in a weekend is realistic only for a local build with the manual form and rules table. Auth and the private deployment (1.8) add 2 to 3 evenings and now come after Phase 3. Phase 2 about 1 to 2 weeks, Phase 3 about 2 to 3 weeks, assuming Claude Code writes most of the implementation and Aditya reviews it (estimates, not commitments). Labelling reference closets is Aditya's time: plan 4 to 6 hours.

---

## Repository Layout

```
fitcheck/
├── apps/
│   └── web/                  # React + TypeScript, mobile first (375 px)
│       ├── src/
│       │   ├── components/   # OutfitCard, ExplainDrawer, ItemForm, TagConfirm, FeedbackPrompt
│       │   ├── pages/        # Today, Closet, ItemNew, ItemPhoto, Setup, Feedback, Gaps, Settings, Metrics, Login
│       │   ├── copy/         # All UI strings (scanned by make copy-check)
│       │   ├── api/          # Generated types (openapi-typescript), client
│       │   └── hooks/        # TanStack Query hooks
│       ├── package.json
│       └── tsconfig.json
├── services/
│   └── api/                  # FastAPI backend
│       ├── alembic/          # Database migrations
│       ├── rules/            # rules_table.yaml, engine, bands, explain
│       ├── compose/          # Outfit composition, pre-score
│       ├── ranking/          # Prompt assembly, validators R1-R7, fallback
│       ├── comfort/          # Offset formula, feedback updates, style profile
│       ├── closet/           # Items, photo upload, EXIF strip, tag drafts
│       ├── gaps/             # Gap analysis
│       ├── integrations/     # open_meteo.py, model_client.py (+ fakes)
│       ├── prompts/          # ranking/<semver>.md, tag_photo/<semver>.md (hashed)
│       ├── storage/          # Private bucket client (S3 / MinIO)
│       ├── auth/             # User auth, CSRF
│       ├── models/           # Pydantic models (match docs/data-contract.md)
│       ├── settings.py       # Typed Settings (pydantic-settings)
│       └── main.py           # FastAPI app, lifespan, health endpoints
├── evals/
│   ├── datasets/             # rules_cases.jsonl, bad_rankings.jsonl, good_rankings.jsonl, closets/, scenarios/, tags/
│   ├── runner.py             # Eval runner (no live model calls in CI)
│   └── results/              # One directory per run: YYYY-MM-DD-<run-id>/
├── tests/
│   └── fixtures/             # Recorded forecasts, recorded model outputs, injection fixtures
├── docs/
│   ├── FitCheck_Business_Requirements_Document.pdf   # Highest authority (locked by SHA-256)
│   ├── claude-project-context.md
│   ├── spec.md
│   ├── data-contract.md
│   ├── integration-contracts.md
│   ├── build-plan.md         # This file
│   ├── reference-closets.md
│   ├── branching-and-environments.md
│   ├── runbook.md            # Written in Phase 3
│   ├── open-questions.md
│   └── adr/
│       ├── 0001-database-and-storage.md
│       ├── 0002-model-provider.md
│       └── 0003-hosting.md
├── scripts/                  # check_brd_sha.py, check_req_ids.py, copy_check.py, load_cities.py, user_hash.py
├── .brd_lock                 # SHA-256 and version of the BRD PDF
├── .github/workflows/        # ci.yml, staging.yml, release.yml
├── docker-compose.yml        # db, minio, api, web
├── Makefile                  # Single entry point for all dev tasks
├── AGENTS.md
├── CLAUDE.md                 # Points to AGENTS.md
├── .env.example              # Complete, commented list of all env vars
└── README.md
```

---

## Makefile Targets

| Target | What it does |
|---|---|
| `make up` / `make down` | Full local stack (db, minio, api, web) |
| `make migrate` | Run Alembic migrations (separate from startup) |
| `make seed` | Load a synthetic reference closet and recorded forecasts |
| `make load-cities` | Load GeoNames `cities15000` into the `cities` table |
| `make lint` | ruff + mypy (backend), eslint + prettier (frontend) |
| `make test` | Unit, contract-with-fakes and API tests (no live model or network) |
| `make eval-smoke` | Rules cases, ranking validators, recorded outputs, copy check (CI-safe) |
| `make eval MAX_COST_INR=50` | Live ranking on reference closets × scenarios; real money, bounded |
| `make eval-tags MAX_COST_INR=50` | Live vision tagging on the labelled photo set |
| `make test-contracts` | One real call to each Open-Meteo endpoint; validates response models |
| `make brd-check` | BRD SHA lock; cited IDs exist; current-phase FRs have tagged tests |
| `make copy-check` | No gendered words in UI strings, labels, prompts, seed metadata |
| `make generate-types` / `make check-types` | Regenerate or verify the committed OpenAPI types |
| `make user-hash` | Argon2id hash for `USER_PASSWORD_HASH` |
| `make build` | Build Docker images |
| `make audit` | `pip-audit` + `npm audit` |
| `make deploy-staging` / `make deploy-prod` | Deploy (production needs a tag and approval) |

---

## Phase 1: Location, Weather, Rules and Manual Closet (no AI)

**BRD scope:** FR-01, FR-02, FR-03, FR-07, FR-08, plus FR-05 pulled forward (C1).
**Duration:** a weekend for 1.1 to 1.7 locally; 2 to 3 evenings for 1.8 and 1.9.
**Validation:** `make lint && make test && make eval-smoke && make brd-check && make copy-check`

### Goal

Given a city, a window and an occasion, show a weather-safe outfit from a manually entered closet, with every exclusion explained. It runs locally with `make up`; nothing is deployed until the final release stage.

### Deliverables

**1.1 Repository structure**
- Layout above. `uv` with `uv.lock`; `npm` with `package-lock.json`. `docker-compose.yml` with `db`, `minio`, `api`, `web`. `.env.example` complete. Pre-commit: ruff, mypy, eslint, prettier, detect-secrets. `.gitattributes` with `* text=auto eol=lf`.

**1.2 Data contract, BRD lock and copy check**
- Pydantic models for `data-contract.md`. `.brd_lock`, `scripts/check_brd_sha.py`, `scripts/check_req_ids.py`, `make brd-check`. `scripts/copy_check.py` with the word list in `AGENTS.md`, `make copy-check`. Pytest marker `req("FR-07")`.

**1.3 Database schema**
- Alembic `0001_initial`: users, cities, items, weather snapshots, forecast cache, recommendations, outfits, exclusions, model calls. Enum checks, `NOT NULL`, foreign keys, `user_id` on every user-data table.

**1.4 Location and forecast**
- City search (Open-Meteo geocoding), `load-cities` and nearest-city lookup, default city. Forecast client with cache, window aggregation and last-success fallback (DR-07). Recorded fixtures for every scenario in `reference-closets.md`.
- Test: with the network blocked, a recommendation uses `last_success` and shows its timestamp.

**1.5 Rules table and engine (FR-07)**
- `rules_table.yaml` v1.0.0 with bands and ELIG-01 to ELIG-08 (`proposed` rules marked). Engine records every failure per item.
- `evals/datasets/rules_cases.jsonl` with 150+ cases including every threshold edge. **Written before the engine.** Target: 100%.

**1.6 Composition and pre-score (FR-08)**
- Top + bottom or one-piece, footwear, outer when required. Recency, formality fit; style term zero until Phase 2. Deterministic tie-break. Empty-slot reporting.

**1.7 Manual closet and Today page (FR-05, FR-03)**
- Item form with all fields, edit, delete. Today page: occasion, window, top 3 outfits, templated reasons, "why not" drawer (NFR-05). "I'm wearing this" (DR-02). Works at 375 px.

**1.8 User auth and private deploy**
- DR-01 (one user from env, Argon2id, cookie sessions, CSRF, login rate limit). `/healthz`, `/readyz`. Production on Render with managed PostgreSQL. No photos yet, so no bucket needed in production until Phase 3.
- **Final release stage (OQ-03, 2026-12-22):** this is built after Phase 3, not between phases. Until then everything runs locally. This stage also covers the staging deploy, `staging.yml`, `release.yml` and tag `v1.0.0`.

**1.9 Thirty-item adoption test (BRD risk 1)**
- The user logs at least 30 real items with the manual form. Record time per item and drop-off point. Runs after the single release. **Gate:** if fewer than 30 items in two weeks, stop and revisit; changes ship as a later release. Photo tagging (Phase 3) is the BRD's answer to logging effort, but it only helps if the user agrees to photograph their wardrobe (OQ-01).

**Rationale for phase ordering:** the rules engine is the safety boundary for everything the model will later do. It is built and tested to 100% before any model exists.

---

## Phase 2: Comfort Profile and Feedback Loop

**BRD scope:** FR-04, FR-10, FR-11 (FR-05 already done).
**Duration:** about 1 to 2 weeks.
**Validation:** `make lint && make test && make eval-smoke && make brd-check`

### Goal

Recommendations become personal: the comfort offset starts from three questions and moves with feedback, and the style profile starts from the seed.

### Deliverables

**2.1 Setup flow (FR-04)**
- Three questions, initial offset formula (`spec.md` section 12.1), offset history row with `cause = setup`. Tests for the formula at the clamp edges.

**2.2 Style seed (FR-11)**
- 40 flat-lay outfit cards (no people), attribute-tagged, balanced across all subcategories (OQ-09). Select 5 to 10. Style-profile initial weights. Seed metadata passes the copy check.

**2.3 Feedback (FR-10)**
- Prompt on next open after a worn outfit's window ends. `too_cold` / `just_right` / `too_warm`; `liked` / `disliked`. Offset ± 0.5, clamp ±6; style weights ± 0.1, clamp ±1. Weather summary stored with the event (C6).

**2.4 Style term in pre-score**
- Pre-score uses style-profile weights. Reference-closet check: changing a persona's profile changes the top outfit in the expected direction.

**2.5 Metrics page (user)**
- Items, just-right rate with Wilson interval, liked rate, weekly streak, offset history (`spec.md` section 18). Admin aggregate endpoint (DR-10).

**2.6 Retention sweep**
- Daily job deletes weather snapshots older than 30 days; recommendations keep their summary (DR-08).

---

## Phase 3: Photo Tagging, Model Ranking and Gap Analysis

**BRD scope:** FR-06, FR-09, FR-12.
**Duration:** about 2 to 3 weeks.
**Validation:** `make lint && make test && make eval-smoke && make eval MAX_COST_INR=50 && make eval-tags MAX_COST_INR=50`

**Entry gate:** OQ-01 (photo consent) and OQ-02 (photo hosting and access) answered. The BRD requires the first before Phase 3.

### Goal

Logging gets faster, rankings get personal, and the closet's gaps become visible, without any model being able to break a rule or save an unconfirmed item.

### Deliverables

**3.1 Model client and provider ADR**
- `ModelClient` with `rank` and `tag_photo`; provider adapter; `FakeModelClient`; per-call log (DR-03); daily INR budget (DR-04); circuit breaker. `docs/adr/0002-model-provider.md` records the provider and its data-use terms (OQ-12).

**3.2 Ranking validators and fallback (FR-09)**
- R1 to R7 as independently testable functions; `bad_rankings.jsonl` (40+) and `good_rankings.jsonl` (20+) **written before the prompt.** Fallback path with every `fallback_reason`. 95% branch coverage on `ranking/`.

**3.3 Ranking prompt and evaluation**
- `prompts/ranking/0.1.0.md`. `make eval` on the reference closets × scenarios; top-1 and top-3 acceptable rates with Wilson intervals; reason faithfulness sample labelled by Aditya. Latency p95 measured against the 7 s model budget.

**3.4 Private photo storage**
- Bucket with no public access; objects streamed through `GET /items/{id}/photo` after an ownership check; magic-byte validation, size limit, re-encode, EXIF strip (DR-05). Test: a stored object has no EXIF; an unauthenticated request gets 401; another `user_id` gets 404.

**3.5 Photo tagging with confirmation (FR-06)**
- Upload, draft, suggestions, per-field confirm or correct, save. No code path creates an item from a draft without `confirm`. `field_sources` stored.
- `make eval-tags` on the labelled photo set (`reference-closets.md` section 6); per-field accuracy baseline recorded.

**3.6 Gap analysis (FR-12)**
- Seven-day and all-bands checks; grouped, templated reasons. Reference-closet tests: the sparse persona reports the expected gaps; the full persona reports none for this week.

**3.7 Injection fixtures**
- Item named with instructions; T-shirt photo printed with instructions. Neither changes the ranking order versus the same closet without the text, nor produces a tag outside the enums.

**3.8 Runbook and README**
- What can fail (forecast down, model down, over budget, bucket unreachable, DB down), how to detect it, how to recover. Eval results table in the README.

---

## Phase 4: Product Suggestions (FR-13)

**Entry gate:** OQ-13 (feed or affiliate program chosen and approved) and OQ-15 (commercial weather terms) answered.

Not planned in detail. The constraints are in `integration-contracts.md` section 7. Deliverables will cover: feed client, category mapping table, suggestions linked to gaps or style matches, no scraping (a test asserts no client fetches retailer HTML), and the paid Open-Meteo plan or a replacement.

---

## CI/CD Pipeline Detail

### GitHub Actions: `ci.yml` (every PR)

```yaml
jobs:
  lint-backend:
    - ruff check services/ evals/ scripts/
    - ruff format --check services/ evals/ scripts/
    - mypy services/api evals/
  lint-frontend:
    - eslint apps/web/src
    - prettier --check apps/web/src
  secret-scan:
    - detect-secrets scan (fail on new secrets)
  test-backend:
    - PostgreSQL service container; MinIO service container
    - alembic upgrade head
    - pytest services/ --cov=services/api/rules --cov=services/api/ranking --cov-fail-under=95
  test-frontend:
    - npm test (vitest, includes axe-core at 375 px)
    - npm run build (type check + bundle)
  api-types:
    - make check-types
  migration-check:
    - alembic upgrade head from empty; downgrade -1 and upgrade head again
  dependency-audit:
    - pip-audit; npm audit --audit-level=high
  brd-check:
    - make brd-check
  copy-check:
    - make copy-check
  eval-smoke:
    - make eval-smoke (fakes, recorded fixtures)
    - fail if any rules case is wrong, any seeded bad ranking accepted,
      any good ranking rejected, or any shown outfit breaks a rule
  container-build:
    - docker build services/api; docker build apps/web
```

### `staging.yml` (merge to `develop`)

- All CI jobs; deploy to staging; seed a synthetic closet; run the synthetic check (request a recommendation for each occasion, expect a valid response in under 10 s).

### `release.yml` (push of a `v*` tag)

- Require CI green on the tagged commit; build images; deploy to production after approval; run the production smoke check: `/readyz` 200 and a forecast for a fixed test city. Production has one account, the user's, so the check never touches user data.

---

## Deployment Architecture

```
[Static frontend (CDN)]
[FastAPI API service (Render / Docker)]
   ├── [PostgreSQL (managed)]           users, items, recommendations, feedback, cities
   ├── [Private bucket (S3-compatible)]  photos, no public access, streamed via API
   ├── Open-Meteo (geocoding, forecast)  outbound only
   └── Model provider (vision, ranking)  outbound only, keys server-side

[External uptime monitor] → /readyz
[GitHub Actions]          → CI, staging, release
```

**Secrets** live only in the hosting provider's secret store or GitHub Actions secrets. Never in code, never in the image, never in the browser bundle (NFR-02).

**Multi-stage Docker builds:** lean runtime, non-root, pinned base tags.

---

## Risk Register

BRD section 11 risks first, then risks this doc set adds.

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| User does not log their wardrobe (BRD) | High | High | 30-item test (1.9) runs right after the single release; manual form stays usable; refinements ship as later releases. Accepted risk: all three phases are built before this is known |
| Photo tags are often wrong (BRD) | Medium | Medium | Mandatory per-field confirmation; per-field correction rate; labelled photo set |
| Model recommends unsafe weather choices (BRD) | Medium | High | FR-07 first; model sees only eligible outfits; R2 rejects unknown IDs; fallback always valid |
| Comfort offset drifts (BRD) | Medium | Low | 0.5 °C step, ±6 °C cap, history with manual reset |
| Photos leak (BRD) | Low | High | Private bucket, API streaming with ownership check, no presigned or public URLs, EXIF stripped |
| Gendered assumptions creep into categories, seed gallery or model reasons | Medium | High | Garment-based enums; copy check in CI; R7 on reasons; balanced seed gallery |
| Device location or EXIF creates a location history | Medium | High | Local nearest-city lookup; EXIF strip; snapshots without city |
| Open-Meteo terms block Phase 4 (commercial use) | High (if affiliate links ship) | Medium | Paid plan or another provider before Phase 4 (OQ-15) |
| Shared hosting IP hits Open-Meteo limits | Low | Medium | 30-minute cache; last-success fallback |
| Model latency breaks the 10 s target | Medium | Medium | 7 s model budget; fallback on timeout; p95 measured |
| Model cost grows with usage | Low (one user) | Low | Daily INR budget; fallback when exceeded |
| Starter band thresholds are wrong for the user | High | Medium | Bands are config; tune from feedback data after 4 weeks |
| Phase 1 weekend overruns because of auth and deploy | High | Low | Local build first; 1.8 deploy is the final stage after Phase 3 |

---

## Open Items at Build Start

Each is in `open-questions.md` with options and a default.

1. Resolve the BRD contradictions C1 to C3 (manual form phase, garment shape fields, one-piece garments) before 1.2, because they change the data model.
2. Confirm the proposed rules ELIG-04 and ELIG-05 and the starter bands before 1.5.
3. Decided (OQ-03, 2026-12-22): one release, built locally, deployed once at the end.
4. Choose the database and photo storage (`docs/adr/0001-database-and-storage.md`) and hosting (`docs/adr/0003-hosting.md`).
5. Choose the model provider before Phase 3 (`docs/adr/0002-model-provider.md`).
6. Get photo consent from the user before Phase 3 (BRD section 14).
