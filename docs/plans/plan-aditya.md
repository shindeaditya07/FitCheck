# FitCheck: Plan for Aditya (product slice, frontend, decisions and test data)

**Version:** 2.1 (2026-12-09)
**Status:** Proposal. You build the user-facing features end to end, and you own decisions and independently authored test data. See `split-overview.md` for the rationale, ownership map and handoffs.
**Companion:** `plan-mrunmayee.md`. Branch and deliverable IDs come from `build-plan.md` and `branching-and-environments.md`.

**You own:** the repo setup (`docker-compose.yml`, Dockerfiles, `Makefile`, pre-commit, `.github/workflows/`, `.env.example` variable names, `develop`, branch protection, `CODEOWNERS`), `apps/web/` (except generated `src/api/`), `services/api/{closet,comfort,gaps}/`, `scripts/copy_check.py`, authored datasets in `evals/datasets/`, and every decision in `open-questions.md`. You approve rule-threshold changes. Mrunmayee owns the engine, platform and AI lane, and holds the Render account and the model API keys. You never need the key values; she sets them as secrets.

**Read first:** `AGENTS.md`, `docs/claude-project-context.md`, `docs/spec.md` sections 7 to 14 and 18, `docs/data-contract.md`, `docs/reference-closets.md`.

---

## Step 0: Gate 0

Run the decision session on the Phase 1 blockers (`split-overview.md` section 8): OQ-03 to 08, 16, 17, 19, 22, 23, 26. Accept defaults or change them, set Status to `Decided (date)` and update the doc holding the default. Fill in the product endpoints of the OpenAPI v0 (items, profile, feedback, style seed, gaps, metrics). Review her platform half as the consumer. Record in OQ-02 that production runs on Mrunmayee's Render account and model keys, so she is the person who can technically read the database and photo bucket (C10), and agree who pays for model usage.

## Phase 1

| Order | Branch | Deliverables | Reviewer | Validation |
|---|---|---|---|---|
| 0 | `feature/p1-foundation` (setup part) | **Setup for both of you (H0b):** `develop` and branch protection (one approval, CI green, no force-push), `CODEOWNERS`, `docker-compose.yml` (`db`, `minio`, `api`, `web`), multi-stage non-root Dockerfiles, `Makefile`, pre-commit (ruff, mypy, eslint, prettier, detect-secrets), `.env.example`, `.gitattributes`, a first `ci.yml`. Explain each file to Mrunmayee in the PR; she reviews it | Mrunmayee | `make up`, `make lint` |
| 1 | `feature/p1-web-foundation` | 1.1 web half: Vite + React + TypeScript strict, ESLint, Prettier, Vitest with axe-core at 375 px, TanStack Query, `src/copy/`, `openapi-typescript` wiring, MSW mock handlers from the OpenAPI examples, Dockerfile for `web` | Mrunmayee | `npm test && npm run build && make lint` |
| 2 | `feature/p1-rules-cases` | `scripts/copy_check.py` with the AGENTS.md word list and tests; `evals/datasets/rules_cases.jsonl`, 150+ cases including every threshold edge, in the `reference-closets.md` section 3.1 format | Mrunmayee (runs the engine against it) | `make copy-check` |
| 3 | `feature/p1-closet` | 1.7 closet slice, full stack: `closet/` module (items CRUD with the data-contract validation, `user_id` filtering) and its endpoints; Closet list, ItemNew and `ItemForm` (all fields, edit, delete, one-piece garments); city search in Setup | Mrunmayee | `make test && npm test && make check-types` |
| 4 | `feature/p1-today-ui` | 1.7 Today page: occasion, window, top 3 outfits, templated reasons, "why not" drawer, "I'm wearing this"; `OutfitCard`, `ExplainDrawer`. On mocks until Mrunmayee's `p1-today-api` merges (H3) | Mrunmayee | `npm test`, `make check-types`, 375 px walkthrough |
| 5 | `feature/p1-login-ui` | Login page, CSRF handling in the API client, session-expired flow. Built last (one release, OQ-03): after Phase 3, pair on the first deploy (1.8): you also write `staging.yml` and `release.yml` and the Dockerfile tweaks it needs; she sets the secrets and runs Render | Mrunmayee | `npm test` |
| gate | 1.9 | Write the 30-item test protocol; run it with the user after the single release: time per item, drop-off point, follow-up questions | | 30 items in two weeks |

Notes:
- **`rules_cases.jsonl` is on the critical path** (H1). Write it in tranches by rule (ELIG-01 to 03 first) from `spec.md` section 9, not from her code, so it is an independent reading. Ambiguity goes in `open-questions.md` as a row.
- Tell Mrunmayee what the engine needs from items (H2) as soon as the closet module's shape is stable.
- All strings in `src/copy/`; no gendered words or wearer-based labels (NFR-06). One-piece garments are first-class.
- Never hand-write API types; raise a `contract` PR instead. Regenerate with `make generate-types`.
- Design every state: loading, `last_success` banner with timestamp, "weather unavailable", empty outfit list with reasons (NFR-04, NFR-05).
- Reference closets and fixtures only; never real photos or data in the repo.

## Phase 2

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 6 | `feature/p2-comfort-feedback` | Full stack: 2.1 Setup flow (three questions), `comfort/` offset formula and offset history; 2.3 `FeedbackPrompt` on next open, Feedback page, feedback endpoint (offset ±0.5, clamp ±6; style weights ±0.1, clamp ±1; weather summary stored with the event). Tests at the clamp edges | Mrunmayee |
| 7 | `feature/p2-style-seed` | 2.2 40 flat-lay garment cards (no people), attribute-tagged, balanced across every subcategory, selection of 5 to 10, initial style-profile weights; pending OQ-09 on sourcing. Expose the profile read interface for her 2.4 (H5) | Mrunmayee |
| 8 | `feature/p2-style-metrics` | 2.5 user metrics endpoint and Metrics page: items, just-right rate with Wilson interval, liked rate, weekly streak, offset history | Mrunmayee |
| merge point | Phase 2 | With her `p2-prescore-admin` merged; no tag (one release, `v1.0.0` after Phase 3) |  |

Seed metadata must pass `make copy-check`.

## Phase 3

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 9 | `feature/p3-ranking-corpus` | `bad_rankings.jsonl` (40+) and `good_rankings.jsonl` (20+) covering R1 to R7, one failure mode per bad case, written before the prompt (H6). Reason-faithfulness labelling for 3.3 | Mrunmayee |
| 10 | `feature/p3-photos-ui` | 3.5 `ItemPhoto` and `TagConfirm`: upload, draft with suggestions, per-field confirm or correct, no save until every field is handled; camera and HEIC on a real phone. Photo labels for `make eval-tags` (`reference-closets.md` section 3.4); Mrunmayee cross-checks 10% | Mrunmayee |
| 11 | `feature/p3-gaps` | 3.6 full stack: `gaps/` seven-day and all-bands checks with grouped templated reasons, the Gaps page, tests against the sparse and full reference personas | Mrunmayee |
| 12 | `feature/p3-hardening-content` | 3.7 injection fixtures (item named with instructions; T-shirt photo printed with instructions); README: architecture diagram, how to run, eval results table | Mrunmayee |

Wait for OQ-01 and OQ-02 before building screens that show real photos.

## Your handoffs

| Handoff | You give | You get |
|---|---|---|
| H0 | Decisions; product half of OpenAPI v0 | Platform half, models |
| H0b | Working repo, compose, Dockerfiles, CI | Review of the setup PRs |
| H0c | | Render services, staging URL, secrets set |
| H1 | `rules_cases.jsonl` | Questions on ambiguous rules |
| H2 | Item module and schema | Engine needs, in writing |
| H3 | | Real recommendation endpoints to replace mocks |
| H4 | 30-item test protocol and results | URL and login |
| H5 | Style-profile read interface | Pre-score using it |
| H6 | Bad and good rankings | Questions about failure modes |
| H7 | `TagConfirm` and photo screens | Draft and confirm endpoints |

## What to check when you review Mrunmayee's PRs

- Request and response shapes match `data-contract.md`; examples present for every response.
- Errors are typed and mappable to a screen state.
- No personal content in logs; no coordinates stored or logged; no public or presigned photo URLs.
- Rules and prompts cite IDs; thresholds only in `rules_table.yaml`.
- Her learning note is in the PR and is correct. Ask if it is not.

## Risks on your side

- You carry more breadth: repo setup and CI, the whole frontend, three backend modules, the decisions and the datasets. Ship the datasets in tranches and keep PRs small.
- The decision session is yours. If it slips, tell Mrunmayee which OQs are open and which defaults are safe.
- Mocks that drift from the real API: derive from OpenAPI examples and walk the real stack once per phase.
