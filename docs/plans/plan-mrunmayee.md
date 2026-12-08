# FitCheck: Plan for Mrunmayee (backend, rules, AI/ML, infrastructure)

**Version:** 1.1 (2026-12-08)
**Status:** Proposal. Aditya decided she takes backend and AI/ML. Her exact experience is unknown; tell Aditya early if parts don't fit (`split-overview.md` section 6).
**Companion:** `plan-aditya.md`. Branch and deliverable IDs come from `build-plan.md` and `branching-and-environments.md`.

**You own:** `services/`, Alembic, `docker-compose.yml`, `Makefile`, CI workflows, deploy, `rules_table.yaml` edits, prompts, `evals/runner.py`. Aditya owns decisions and approves rule thresholds. You review all of his PRs as the API owner.

**Read first, in order:** `AGENTS.md`, `docs/claude-project-context.md` (the six principles), `docs/spec.md` (sections 4, 8 to 13, 16, 17, 19), `docs/data-contract.md`, `docs/integration-contracts.md`, `docs/reference-closets.md`, then your branch in `branching-and-environments.md`.

---

## Step 0: Gate 0

Attend the decision session on the Phase 1 blockers (`split-overview.md` section 8). Then write and merge the **OpenAPI v0**: every endpoint in `spec.md` section 14, models from `data-contract.md`, at least one example per response. Aditya reviews it as the consumer. Also create `develop`, enable branch protection (one approval, CI green, no force-push) and add `CODEOWNERS`. Agree with Aditya who holds the Render and storage accounts (OQ-02, C10).

## Phase 1

| Order | Branch | Deliverables | Reviewer | Validation |
|---|---|---|---|---|
| 1 | `feature/p1-foundation` | 1.1 backend half (uv, compose, `.env.example`, pre-commit, `.gitattributes`, Makefile), 1.2 Pydantic models, `.brd_lock`, `check_brd_sha.py`, `check_req_ids.py`, `req` marker, 1.3 Alembic `0001_initial` | Aditya | `make lint && make test && make brd-check && make copy-check` |
| 2 | `feature/p1-weather-rules` (part 1) | 1.4 geocoding, `load-cities`, nearest city, forecast client, cache, `last_success` fallback, recorded fixtures per weather scenario | Aditya | `make test` (including the network-blocked test) |
| 3 | `feature/p1-weather-rules` (part 2) | 1.5 rules table and engine against Aditya's `rules_cases.jsonl` (H1), then 1.6 composition and pre-score | Aditya | `make test && make eval-smoke`, 100% rules cases |
| 4 | `feature/p1-closet-today-api` | Items CRUD, `POST /recommendations`, `/explain`, `/worn`, `/forecast`, `/profile`, `/locations/*`; regenerate and commit OpenAPI types | Aditya | `make test && make check-types` |
| 5 | `feature/p1-auth-deploy` | 1.8 DR-01 auth, CSRF, rate limit, `/healthz`, `/readyz`, Render and managed PostgreSQL, `staging.yml`, `release.yml`; tag `v0.1.0` | Aditya | `make test`; staging synthetic check green |
| gate | 1.9 | Support the 30-item test on production (Aditya runs it); fix what blocks logging | | 30 items in two weeks |

Notes:
- Steps 1 and 2 run while Aditya writes `rules_cases.jsonl` and the web scaffold. Do not finalise the engine before OQ-07 is decided; start with the YAML loader and the ELIG-01 to 03 tranche once his cases land.
- Every `-api` PR regenerates `apps/web/src/api/` so `make check-types` passes. That is the only change you make under `apps/web/`.
- Fixtures come from `reference-closets.md`. Never real user data (NFR-01).
- Privacy from day one: no coordinates stored or logged, no personal content in logs, keys server-side only.

## Phase 2

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 6 | `feature/p2-comfort-feedback-api` | 2.1 offset formula and history, 2.3 feedback endpoint and updates (offset ±0.5, style weights ±0.1), 2.6 retention sweep | Aditya |
| 7 | `feature/p2-style-metrics-api` | Style-profile initial weights from the seed, 2.4 style term in pre-score, 2.5 metrics API with Wilson interval, admin aggregate endpoint (DR-10) | Aditya |
| tag | `v0.2.0` | `develop` to `main` after both Phase 2 pairs are integrated | |

Prerequisite: Phase 1 tagged, 30-item gate passed; OQ-10, 11, 14, 18 decided before 2.1 and 2.3.

## Phase 3 (the AI/ML track)

Entry gate: OQ-01 and OQ-02 answered; OQ-12 decides the provider.

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 8 | `feature/p3-ranking` | 3.1 `ModelClient`, `FakeModelClient`, budget, circuit breaker, ADR 0002; 3.2 validators R1 to R7 and fallback against Aditya's corpus (H5), 95% branch coverage on `ranking/`; 3.3 prompt `0.1.0.md`, `make eval`, scoring | Aditya |
| 9 | `feature/p3-photos-api` | 3.4 private storage, EXIF strip, ownership-checked streaming; 3.5 upload, draft, confirm endpoints with `field_sources`; `make eval-tags` | Aditya |
| 10 | `feature/p3-gaps-hardening-api` | 3.6 gap analysis, 3.7 injection fixtures wired into tests (Aditya authors), 3.8 runbook | Aditya |
| tag | `v0.3.0` | After the integration walkthrough | |

Write validators and the prompt only after the bad and good rankings are merged. Accepting one seeded bad ranking, or rejecting a good one, fails CI. Reason-faithfulness labelling stays with Aditya.

## Your handoffs

| Handoff | You give | You get |
|---|---|---|
| H0 | OpenAPI v0, models | Decisions on the OQ list |
| H1 | Questions on ambiguous rules | `rules_cases.jsonl` |
| H2 | Real endpoints replace mocks | Bug reports from the walkthrough |
| H4 | Deployed `v0.1.0` | 30-item test results |
| H5 | Questions about failure modes | Bad and good rankings corpus |
| H6 | Draft and confirm endpoints | `TagConfirm` and `ItemPhoto` screens |

## What to check when you review Aditya's PRs

- The UI uses only generated API types and handles every typed error (`ProviderUnavailable`, `OverBudget`, forecast `last_success`).
- No secret, personal content or coordinates in the bundle or console.
- Every field the API requires is collected; no field is invented client-side.
- Datasets match `reference-closets.md` section 3 formats and cite rule IDs.

## Risks on your side

- You hold the critical path for Gate 0, the engine and deploy. Say early which OQs are still open and which defaults are safe.
- Keep PRs small enough to review; a 2,000-line backend PR gets a rubber stamp.
- Thresholds in `rules_table.yaml` are guesses until feedback exists; change them only in their own branch with Aditya's approval.
