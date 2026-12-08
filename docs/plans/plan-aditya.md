# FitCheck: Plan for Aditya (backend, rules, infrastructure)

**Version:** 1.0 (2026-12-08)
**Status:** Proposal, see `split-overview.md` for the assumption and the alternative split.
**Companion:** `plan-mrunmayee.md`. Branch and deliverable IDs come from `build-plan.md` and `branching-and-environments.md`.

**You own:** `services/`, Alembic, `docker-compose.yml`, `Makefile`, CI workflows, deploy, `rules_table.yaml`, prompts, `evals/runner.py`, and every decision in `open-questions.md`. You review all of Mrunmayee's PRs.

---

## Step 0: Gate 0 (before anything else)

1. Hold the decision session on the Phase 1 blockers (`split-overview.md` section 8): OQ-03 to 08, 16, 17, 19, 22, 23, 26. Accept the defaults or change them; set Status to `Decided (date)` and update the doc holding the default. Ask Mrunmayee for input on OQ-19 and OQ-26 (they shape the Today page).
2. Create `develop`, turn on branch protection (one approval, CI green, no force-push), add `CODEOWNERS`.
3. Merge an **OpenAPI v0** skeleton: every endpoint in `spec.md` section 14 with request and response models from `data-contract.md` and at least one example per response. This is what Mrunmayee builds against.

Until OQ-07 is decided, do not finalise `rules_table.yaml`.

## Phase 1

| Order | Branch | Deliverables | Reviewer | Validation |
|---|---|---|---|---|
| 1 | `feature/p1-foundation` | 1.1 backend half (uv, compose, `.env.example`, pre-commit, `.gitattributes`, Makefile), 1.2 Pydantic models, `.brd_lock`, `check_brd_sha.py`, `check_req_ids.py`, `req` marker, 1.3 Alembic `0001_initial` | Mrunmayee (checks the models against what the form needs) | `make lint && make test && make brd-check && make copy-check` |
| 2 | `feature/p1-weather-rules` (part 1) | 1.4 location and forecast: geocoding, `load-cities`, nearest city, forecast client, cache, `last_success` fallback, recorded fixtures per weather scenario | Mrunmayee | `make test` (including the network-blocked test) |
| 3 | `feature/p1-weather-rules` (part 2) | 1.5 rules table and engine against **her** `rules_cases.jsonl` (H1), then 1.6 composition and pre-score | Mrunmayee | `make test && make eval-smoke`, 100% rules cases |
| 4 | `feature/p1-closet-today-api` | Items CRUD, `POST /recommendations`, `/explain`, `/worn`, `/forecast`, `/profile`, `/locations/*`; regenerate and commit OpenAPI types | Mrunmayee (as API consumer) | `make test && make check-types` |
| 5 | `feature/p1-auth-deploy` | 1.8 DR-01 auth, CSRF, rate limit, `/healthz`, `/readyz`, Render and managed PostgreSQL, `staging.yml`, `release.yml`; tag `v0.1.0` | Mrunmayee | `make test`; staging synthetic check green |
| gate | 1.9 | Run the 30-item test with the user on production. Analyse time per item and drop-off using Mrunmayee's protocol | | Gate: 30 items in two weeks |

Notes:
- Steps 1 and 2 run while Mrunmayee writes `rules_cases.jsonl` and the web scaffold. Do not start 1.5 until her cases are merged, or at least the ELIG-01 to ELIG-03 tranche. If hers are late, write the engine skeleton and the YAML loader only.
- Contract changes after Gate 0 go in a PR labelled `contract`, touching only the OpenAPI definition and generated types.
- Every `-api` PR regenerates `apps/web/src/api/` so CI's `make check-types` passes. That is the only change you make under `apps/web/`.
- Fixtures: seed closets and recorded forecasts come from `reference-closets.md`. Never real user data (NFR-01).

## Phase 2

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 6 | `feature/p2-comfort-feedback-api` | 2.1 offset formula and offset history, 2.3 feedback endpoint and updates (offset ±0.5, style weights ±0.1), 2.6 retention sweep | Mrunmayee |
| 7 | `feature/p2-style-metrics-api` | Style-profile initial weights from the seed, 2.4 style term in pre-score, 2.5 metrics API with Wilson interval, admin aggregate endpoint (DR-10) | Mrunmayee |
| tag | `v0.2.0` | Merge `develop` to `main` after both Phase 2 pairs are integrated | |

Prerequisite: Phase 1 tagged and the 30-item gate passed. Confirm OQ-10, 11, 14 and 18 before 2.1 and 2.3. If OQ-09 is decided, review her `p2-style-seed` content (reviewer: you, for balance across every subcategory).

## Phase 3

Entry gate: OQ-01 (photo consent) and OQ-02 (photo hosting) answered; OQ-12 decides the provider.

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 8 | `feature/p3-ranking` | 3.1 `ModelClient`, `FakeModelClient`, budget, circuit breaker, ADR 0002; 3.2 validators R1 to R7 and fallback against **her** corpus (H5), 95% branch coverage on `ranking/`; 3.3 prompt `0.1.0.md`, `make eval`, scoring and reason-faithfulness labelling | Mrunmayee |
| 9 | `feature/p3-photos-api` | 3.4 private storage, EXIF strip, ownership-checked streaming; 3.5 upload, draft, confirm endpoints with `field_sources`; `make eval-tags` | Mrunmayee |
| 10 | `feature/p3-gaps-hardening-api` | 3.6 gap analysis, 3.7 injection fixtures wired into tests (she authors them), 3.8 runbook | Mrunmayee |
| tag | `v0.3.0` | After the integration walkthrough | |

Write validators and the prompt only after her bad and good rankings are merged. A single acceptance of a seeded bad ranking, or rejection of a good one, fails CI.

## Your handoffs

| Handoff | You give | You get |
|---|---|---|
| H0 | Decisions, OpenAPI v0, models | Her questions on the contract |
| H1 | | `rules_cases.jsonl` (review it against `spec.md` section 9.3 and the threshold edges) |
| H2 | Real endpoints replace mocks | Bug reports from the integration walkthrough |
| H4 | URL and login for the 30-item test | Test protocol and observation notes |
| H5 | | Bad and good rankings corpus |
| H6 | Draft and confirm endpoints | `TagConfirm` and `ItemPhoto` screens |

## What to check when you review her PRs

- Request and response shapes match `data-contract.md`; no hand-written API types.
- No gendered copy; `make copy-check` green.
- No personal content in console logs or errors.
- Every user-facing string lives in `apps/web/src/copy/`.
- 375 px layout and `axe-core` pass.
- Dataset rows cite rule IDs and match the format in `reference-closets.md` section 3.

## Risks on your side

- You are the critical path for Gate 0 and for the engine. If the decision session slips, tell her which OQs are still open and which defaults she can safely build on.
- `rules_table.yaml` thresholds are guesses until feedback data exists (risk register). Keep changes to them in their own branch.
- Keep your PRs small enough that she can review them as a consumer; a 2,000-line backend PR gets a rubber stamp.
