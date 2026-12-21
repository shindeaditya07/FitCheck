# FitCheck: Plan for Mrunmayee (engine, platform and AI lane)

**Version:** 2.1 (2026-12-09)
**Status:** Proposal. This lane is chosen for what you will learn: deployment on Render, secrets and releases, security, resilience, and LLM engineering, on top of the rules engine. Production runs on your Render account and your model API keys; Aditya sets up the repo, Docker and CI. Aditya pairs on the first deploy. See `split-overview.md` for the rationale, ownership map and handoffs.
**Companion:** `plan-aditya.md`. Branch and deliverable IDs come from `build-plan.md` and `branching-and-environments.md`.

**You own:** `services/api/{rules,compose,ranking,integrations,storage,auth}/`, `main.py`, `settings.py`, `prompts/`, `alembic/`, ADRs, `evals/runner.py`, the runbook, the Render account and services, all secrets, and the model API key and its budget. Aditya owns `docker-compose.yml`, Dockerfiles, `Makefile`, pre-commit, `.github/workflows/` and repo settings, and approves rule thresholds. Aditya owns `apps/web/`, `closet/`, `comfort/`, `gaps/`.

**Read first, in order:** `AGENTS.md`, `docs/claude-project-context.md` (the six principles), `docs/spec.md` (sections 4, 8 to 13, 16, 17, 19), `docs/data-contract.md`, `docs/integration-contracts.md`, `docs/reference-closets.md`, then your branch in `branching-and-environments.md`.

**Learning rule:** for each deliverable marked **Learn**, put a short note in the PR: what the thing does, why it is set up this way, and what breaks if it is removed. These become the runbook.

---

## Step 0: Gate 0

Attend the decision session on the Phase 1 blockers (`split-overview.md` section 8). Then write the OpenAPI v0 skeleton and the platform endpoints (auth, health, locations, forecast, recommendations); Aditya fills in the product endpoints. Aditya creates `develop`, branch protection and `CODEOWNERS` (H0b). Create your Render account setup and decide where the model API key lives (Render secret store and GitHub Actions secrets, never in the repo or chat). Note for OQ-02 and C10: as operator of the database and bucket you can technically read the user's data; Aditya records that and the user is told.

## Phase 1

| Order | Branch | Deliverables | Reviewer | Validation |
|---|---|---|---|---|
| 1 | `feature/p1-foundation` | 1.1 backend code: `services/api` package and uv project (Aditya adds compose, Dockerfiles, Makefile, pre-commit and `ci.yml`; you review them and write the learning note). 1.2 Pydantic models, `.brd_lock`, `check_brd_sha.py`, `check_req_ids.py`, `req` marker. **Learn** 1.3 Alembic `0001_initial` | Aditya | `make lint && make test && make brd-check && make copy-check` |
| 2 | `feature/p1-weather-rules` (part 1) | **Learn** 1.4 geocoding, `load-cities`, nearest city, forecast client with cache, `last_success` fallback, explicit timeouts and retries, recorded fixtures | Aditya | `make test`, including the network-blocked test |
| 3 | `feature/p1-weather-rules` (part 2) | 1.5 `rules_table.yaml` loader and engine against Aditya's `rules_cases.jsonl` (H1), then 1.6 composition and pre-score. Reads items through the closet model (H2) | Aditya | `make test && make eval-smoke`, 100% rules cases |
| 4 | `feature/p1-today-api` | `POST /recommendations`, `/explain`, `/worn`, `/forecast`, `/locations/*`, `/profile`; regenerate OpenAPI types | Aditya | `make test && make check-types` |
| 5 | `feature/p1-auth-deploy` | **Learn** 1.8 DR-01 auth (Argon2id, cookie sessions, CSRF, rate limit), `/healthz`, `/readyz`; on your Render account: services, managed PostgreSQL, environment variables and secrets; GitHub Actions secrets for `staging.yml` and `release.yml` (Aditya writes the workflows); the release approval and tag `v1.0.0`. **Built last, after Phase 3 (one release, OQ-03); pairing session with Aditya** | Aditya | `make test`; staging synthetic check green |
| gate | 1.9 | After the single release, watch production logs and the health checks during the 30-item test; fix anything that blocks logging | | 30 items in two weeks |

Notes:
- Steps 1 and 2 run while Aditya writes `rules_cases.jsonl`, the closet slice and the web scaffold. Do not finalise the engine before OQ-07 is decided. Start with the YAML loader and the ELIG-01 to 03 tranche once his cases land.
- Every API change regenerates `apps/web/src/api/` via `make generate-types` so `make check-types` passes.
- Fixtures come from `reference-closets.md`. Never real user data (NFR-01).
- Privacy from day one: no coordinates stored or logged, no personal content in logs, keys server-side only.

## Phase 2

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 6 | `feature/p2-retention` | **Learn** 2.6 daily retention sweep as a scheduled job (snapshots older than 30 days deleted, recommendations keep their summary) and its test | Aditya |
| 7 | `feature/p2-prescore-admin` | 2.4 style term in pre-score, reading the style profile through the interface agreed in H5; DR-10 admin aggregate metrics endpoint with its own credential and no per-user data | Aditya |
| merge point | Phase 2 | Aditya's Phase 2 branches integrated on `develop`; no tag or deploy (one release, OQ-03) | |

Prerequisite: Phase 1 branches merged. Phase 2 is lighter for you by design: use it to prepare the release (a rollback rehearsal can wait until staging exists in the final stage), review Aditya's dependency-audit job, and write the first draft of `docs/runbook.md`.

## Phase 3 (the AI lane)

Entry gate: OQ-01 and OQ-02 answered; OQ-12 decides the provider.

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 8 | `feature/p3-ranking` | **Learn** 3.1 `ModelClient`, `FakeModelClient`, per-call log, daily INR budget, circuit breaker, ADR 0002. 3.2 validators R1 to R7 and the fallback against Aditya's corpus (H6), 95% branch coverage on `ranking/`. 3.3 prompt `0.1.0.md`, `make eval MAX_COST_INR=50`, scoring, latency p95 | Aditya |
| 9 | `feature/p3-photos-api` | **Learn** 3.4 private bucket, magic-byte validation, size limit, re-encode, EXIF strip, ownership-checked streaming. 3.5 upload, draft, confirm endpoints with `field_sources`; vision tagging prompt; `make eval-tags` | Aditya |
| 10 | `feature/p3-hardening` | 3.7 injection fixtures wired into tests (Aditya authors them); 3.8 runbook finished: what can fail (forecast, model, budget, bucket, DB), how to detect, how to recover; production smoke check | Aditya |
| merge point | Phase 3 | After the integration walkthrough; then the final release stage (1.8 auth and deploy, tag `v1.0.0`) | |

Write the validators and the prompt only after the bad and good rankings are merged. Accepting one seeded bad ranking or rejecting a good one fails CI. Reason-faithfulness labelling stays with Aditya.

## Your handoffs

| Handoff | You give | You get |
|---|---|---|
| H0 | OpenAPI v0 platform half, models | Decisions on the OQ list |
| H0b | Review of the setup PRs | Working repo, compose, Dockerfiles, CI |
| H0c | Render services, staging URL, secrets set | |
| H1 | Questions on ambiguous rules | `rules_cases.jsonl` |
| H2 | What the engine needs from items | Item module and schema (from `data-contract.md`) |
| H3 | Recommendation endpoints, real not mocked | Bug reports from the walkthrough |
| H4 | Deployed `v1.0.0` (after Phase 3) | 30-item test results |
| H5 | The pre-score's read interface | Style-profile weights |
| H6 | Questions about failure modes | Bad and good rankings corpus |
| H7 | Draft and confirm endpoints | `TagConfirm` and photo screens |

## What to check when you review Aditya's PRs

- The UI uses only generated API types; typed errors (`ProviderUnavailable`, `OverBudget`, forecast `last_success`) have a screen state.
- No secret, personal content or coordinates in the bundle or console.
- Closet, comfort and gaps endpoints validate input with the models, filter by `user_id`, and have tagged tests.
- Datasets match the formats in `reference-closets.md` section 3 and cite rule IDs.

## Risks on your side

- This lane has the steepest learning curve. If a deliverable stalls for more than two evenings, ask for a pairing session instead of waiting.
- You hold the critical path for the engine and deploy. Say early which OQs are open and which defaults are safe.
- Thresholds in `rules_table.yaml` are guesses until feedback exists; change them only in their own branch with Aditya's approval.
