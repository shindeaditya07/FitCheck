# FitCheck: Work Split Overview (Aditya and Mrunmayee)

**Version:** 1.0 (2026-12-08)
**Status:** Proposal. Nothing here changes `build-plan.md` or `branching-and-environments.md` until Aditya accepts it; section 5 lists the exact amendments that acceptance implies.
**Companion docs:** `plan-aditya.md`, `plan-mrunmayee.md`

---

## 1. Assumption (read this first)

We do not know Mrunmayee's role or skills. This split assumes only a **frontend / backend seam**:

- **Aditya:** backend, data, rules, integrations, infrastructure, and every decision the BRD reserves for its owner.
- **Mrunmayee:** the React + TypeScript app, UX and accessibility, UI copy, the copy check, and the content-and-data work that must be written *independently of the code it tests* (rules cases, bad-rankings corpus, photo labels, style-seed gallery).

If her strengths differ, use the alternative in section 6. The shape of the plans (agree contracts first, then work in parallel, cross-review) holds either way.

## 2. Recommendation in one paragraph

Split by **directory ownership**, not by phase. Aditya owns `services/`, `evals/runner.py`, CI, deploy and the rules/ranking logic. Mrunmayee owns `apps/web/`, `scripts/copy_check.py`, and authors the evaluation datasets. Every build-plan deliverable that has both a server half and a screen half (1.7, 2.1, 2.3, 2.5, 3.5, 3.6) is cut into an `-api` branch (Aditya) and a `-ui` branch (Mrunmayee) that meet at the OpenAPI contract. The frontend is built against a mock server generated from that contract, so neither person waits on the other. Each person reviews the other's PRs.

Why this seam: `build-plan.md` already puts all UI in `apps/web/` and all logic in `services/api/`, API types are generated from OpenAPI (so the contract is machine-checked, `make check-types`), and the two trees share no source files. That is the lowest-conflict boundary the repo already has.

## 3. Ownership map

| Area | Owner | Notes |
|---|---|---|
| `services/api/**`, `alembic/`, `docker-compose.yml`, `Makefile`, `.github/workflows/`, `.env.example`, `docs/adr/` | Aditya | Backend, infra, CI |
| `services/api/rules/rules_table.yaml` | Aditya | Thresholds are a BRD-owner decision; own branch per `branching-and-environments.md` section 1 |
| `apps/web/**` (except `src/api/` generated types) | Mrunmayee | Pages, components, hooks, `copy/` |
| `apps/web/src/api/` generated types | Aditya's `-api` PRs regenerate and commit | Nobody hand-edits (AGENTS.md). Mrunmayee never commits here except through `make generate-types` after a contract change both agreed |
| `scripts/copy_check.py` | Mrunmayee | Word list from AGENTS.md |
| `scripts/check_brd_sha.py`, `check_req_ids.py`, `load_cities.py`, `user_hash.py` | Aditya | |
| `evals/datasets/**` (authored data) | Mrunmayee authors; Aditya reviews | Independent of the engine on purpose (section 4) |
| `evals/runner.py`, `evals/results/` | Aditya | |
| `docs/open-questions.md`, `README.md` | Shared, append-only | Add rows or sections; never reorder or rewrite another person's text. Statuses are changed only by Aditya |
| BRD PDF, `.brd_lock` | Locked | Own branch, Aditya only |

Add a `CODEOWNERS` file with these paths so GitHub requests the right reviewer automatically.

## 4. Why Mrunmayee authors the test datasets

`build-plan.md` requires `rules_cases.jsonl` before the rules engine and `bad_rankings.jsonl` / `good_rankings.jsonl` before the ranking prompt. If the engine's author also writes its cases, the cases inherit that author's misreadings of `spec.md`. Having the other person write them from the spec gives a real second reading, and it can start on day one without waiting for any code. The cost: it is spec-reading and data work, so confirm she is comfortable with it (question 4 in section 7).

## 5. Amendments to the branch plan if accepted

The branches in `branching-and-environments.md` section 2 stay; the ones containing both halves are cut in two. Merge target is `develop` for all.

| Existing branch | Becomes | Owner |
|---|---|---|
| `feature/p1-foundation` | unchanged (plus a `feature/p1-web-foundation` sibling for the web scaffold) | A / M |
| `feature/p1-weather-rules` | unchanged | A |
| (new) `feature/p1-rules-cases` | `rules_cases.jsonl`, `copy_check.py` | M |
| `feature/p1-closet-today` | `-api` and `-ui` | A / M |
| `feature/p1-auth-deploy` | unchanged; Login page in `feature/p1-login-ui` | A / M |
| `feature/p2-comfort-feedback` | `-api` and `-ui` | A / M |
| `feature/p2-style-metrics` | `-api`, `-ui`, plus `feature/p2-style-seed` (content) | A / M / M |
| `feature/p3-ranking` | unchanged; `feature/p3-ranking-corpus` for the datasets | A / M |
| `feature/p3-photos` | `-api` and `-ui` | A / M |
| `feature/p3-gaps-hardening` | `-api`, `-ui` | A / M |

Naming: `feature/p<phase>-<slug>-api` and `-ui`. Hotfixes and rule-threshold branches follow the existing rules.

## 6. Alternative split (if her strengths are backend, data or ML)

If Mrunmayee is stronger on backend or data than on UI, swap the pillars: she owns the **engine track** (1.5 rules table and engine, 1.6 composition, 3.2 validators R1 to R7 and fallback, the eval runner and scoring), and Aditya owns **everything user-facing and operational** (`apps/web/`, 1.4 forecast client, 1.8 auth and deploy, 3.1 model client and provider ADR, 3.4 to 3.5 photos). The dataset authoring flips to Aditya, which is also natural because he is the BRD owner and the labeller `reference-closets.md` names. The contract-first mechanics, ownership by directory and cross-review stay the same. If she is not coding at all, she takes UX, copy, the style-seed gallery, photo labelling, the 30-item test protocol and review of every explanation string, and Aditya (with Claude Code) takes all code.

## 7. Questions that would change this split

1. What is Mrunmayee's main skill: frontend, backend, data/ML, or design and product?
2. How many hours a week can she commit, and from when? (The Phase 1 weekend plan assumes both people are available that weekend.)
3. Is she comfortable running Claude Code herself, or will Aditya's session write her code? (Changes review load.)
4. Is she happy writing 150+ rules cases and 60+ ranking examples from the spec? If not, move them to Aditya and give her the photo labelling and seed gallery instead.
5. Is she the intended user for the 30-item test (BRD risk 1)? If yes, she must not also review the Phase 1 UX alone, and her photo consent (OQ-01) becomes hers to give.
6. Does she have a device (iPhone or Android) for 375 px and HEIC testing?

## 8. Phase 1 decisions needed before either person starts

These are the Phase 1 blockers from `open-questions.md`. All have defaults, so the fastest route is a single 60-minute decision session where Aditya accepts or changes each default. Statuses are updated by Aditya afterwards.

| OQ | Needed by | Why it blocks |
|---|---|---|
| OQ-04, OQ-05, OQ-06 | Both | Define the Item fields and slots: Aditya's Pydantic models and Mrunmayee's item form |
| OQ-07, OQ-08, OQ-16 | Both | Rule thresholds and semantics: Aditya's engine and Mrunmayee's `rules_cases.jsonl`. Needs real thought, especially the `proposed` rules ELIG-04 and ELIG-05 |
| OQ-26 | Both | The four time windows are a Today page control and a forecast parameter |
| OQ-19 | Both | What the 10 s target measures changes the loading UX |
| OQ-17 | Aditya | Snapshot and feedback storage |
| OQ-03, OQ-22, OQ-23 | Aditya | Local versus deployed Phase 1, stack confirmation, derived requirements |

Until OQ-07 is decided neither the engine nor the rules cases should be finalised; everything else in the plans can start on the defaults.

## 9. Working agreements

1. **Gate 0 (before parallel work):** the decision session above, plus an OpenAPI v0 merged on `develop` covering the endpoints in `spec.md` section 14 with example responses. This is the interface freeze.
2. **Contract changes** go through a PR that touches only the OpenAPI definition and generated types, labelled `contract`, reviewed by the other person, merged before either side builds on it.
3. **Mock first:** the frontend runs against mock handlers derived from the OpenAPI examples until the matching `-api` branch is merged. Then it switches to the real API.
4. **Integration check** at the end of every `-api`/`-ui` pair: both people run `make up` together and walk the flow once at 375 px. Findings go in the PR, not in chat.
5. **Cross-review:** every PR has the other person as reviewer. Aditya checks IDs, rules, privacy and the data contract; Mrunmayee checks the API as a consumer (is it usable, are errors typed), accessibility and copy.
6. **Decision rights:** Aditya decides behaviour and open questions. Mrunmayee decides UX, layout and copy within the six principles. A disagreement on either goes in `open-questions.md` as a row, not into code.
7. **Small PRs, short branches:** merge to `develop` at least twice a week; rebase on `develop` daily. Squash merge, delete branch.
8. **No shared files in flight:** if a PR needs to edit a file the other person owns, ask first, or put the change in a one-file PR merged the same day.

## 10. Handoff points

| # | Handoff | From | To | What is handed over |
|---|---|---|---|---|
| H0 | Gate 0 | Aditya | Mrunmayee | Decisions on OQ list; OpenAPI v0 and models |
| H1 | Rules cases | Mrunmayee | Aditya | `rules_cases.jsonl` (written before the engine) |
| H2 | `p1-closet-today-api` | Aditya | Mrunmayee | Real items and recommendations endpoints replace mocks |
| H3 | `p1-closet-today-ui` | Mrunmayee | Aditya | Screens to deploy; 375 px walkthrough |
| H4 | Deployed `v0.1.0` | Aditya | Mrunmayee | URL and login for the 30-item test |
| H5 | Bad and good rankings | Mrunmayee | Aditya | Corpus before the ranking prompt is written |
| H6 | `p3-photos-api` | Aditya | Mrunmayee | Draft and confirm endpoints for the TagConfirm component |

The per-person plans give the order of work between handoffs.
