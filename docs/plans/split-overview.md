# FitCheck: Work Split Overview (Aditya and Mrunmayee)

**Version:** 1.1 (2026-12-08)
**Status:** Proposal. Nothing here changes `build-plan.md` or `branching-and-environments.md` until Aditya accepts it; section 5 lists the amendments acceptance implies.
**Companion docs:** `plan-aditya.md`, `plan-mrunmayee.md`

**Change from 1.0:** Aditya decided that Mrunmayee takes the backend and AI/ML and Aditya takes the frontend. The ownership map, branches, handoffs and plans are flipped accordingly.

---

## 1. Split

- **Mrunmayee:** backend, data, rules engine, composition, ranking and validators, model client, vision tagging, evals runner, CI, deploy.
- **Aditya:** the React + TypeScript app, UX and accessibility, UI copy, the copy check, and, as BRD owner, every decision in `open-questions.md` plus the independently authored test data (rules cases, bad and good rankings, photo labels, style-seed gallery).

Assumption still open: we do not know Mrunmayee's exact backend, ML or infra experience (section 7).

## 2. Recommendation in one paragraph

Split by **directory ownership**, not by phase. Mrunmayee owns `services/`, `evals/runner.py`, CI, deploy and the rules and ranking logic. Aditya owns `apps/web/`, `scripts/copy_check.py` and authors the evaluation datasets. Every deliverable with a server half and a screen half (1.7, 2.1, 2.3, 2.5, 3.5, 3.6) is cut into an `-api` branch (Mrunmayee) and a `-ui` branch (Aditya) that meet at the OpenAPI contract. The frontend runs against a mock server derived from that contract, so neither waits on the other. Each reviews the other's PRs.

Why this seam: `build-plan.md` already puts UI in `apps/web/` and logic in `services/api/`, API types are generated from OpenAPI (`make check-types`), and the two trees share no source files.

## 3. Ownership map

| Area | Owner | Notes |
|---|---|---|
| `services/api/**`, `alembic/`, `docker-compose.yml`, `Makefile`, `.github/workflows/`, `.env.example`, `docs/adr/` | Mrunmayee | Backend, infra, CI |
| `services/api/rules/rules_table.yaml` | Mrunmayee edits, **Aditya approves** | Thresholds are a BRD-owner decision; own branch per `branching-and-environments.md` section 1 |
| `apps/web/**` (except `src/api/` generated types) | Aditya | Pages, components, hooks, `copy/` |
| `apps/web/src/api/` generated types | Mrunmayee's `-api` PRs regenerate and commit | Nobody hand-edits (AGENTS.md) |
| `scripts/copy_check.py` | Aditya | Word list from AGENTS.md |
| `scripts/check_brd_sha.py`, `check_req_ids.py`, `load_cities.py`, `user_hash.py` | Mrunmayee | |
| `evals/datasets/**` (authored data) | Aditya authors; Mrunmayee reviews | Independent of the engine on purpose (section 4) |
| `evals/runner.py`, `evals/results/` | Mrunmayee | |
| `docs/open-questions.md`, `README.md` | Shared, append-only | Add rows or sections; never rewrite another person's text. Statuses are changed only by Aditya |
| BRD PDF, `.brd_lock` | Locked | Own branch, Aditya only |

Add a `CODEOWNERS` file with these paths so GitHub requests the right reviewer.

## 4. Why Aditya authors the test datasets

`build-plan.md` requires `rules_cases.jsonl` before the rules engine and `bad_rankings.jsonl` / `good_rankings.jsonl` before the ranking prompt. If the engine's author also writes its cases, the cases inherit their misreadings of `spec.md`. As BRD owner Aditya is the best reader of intent, and `reference-closets.md` already names him as labeller. He can start on day one with no code. It also balances load: Mrunmayee carries the heavy backend; Aditya's frontend plus datasets keeps both busy.

## 5. Amendments to the branch plan if accepted

Merge target is `develop` for all. Naming: `feature/p<phase>-<slug>-api` and `-ui`.

| Existing branch | Becomes | Owner |
|---|---|---|
| `feature/p1-foundation` | unchanged, plus sibling `feature/p1-web-foundation` for the web scaffold | Mrunmayee / Aditya |
| `feature/p1-weather-rules` | unchanged | Mrunmayee |
| (new) `feature/p1-rules-cases` | `rules_cases.jsonl`, `copy_check.py` | Aditya |
| `feature/p1-closet-today` | `-api` and `-ui` | Mrunmayee / Aditya |
| `feature/p1-auth-deploy` | unchanged; Login page in `feature/p1-login-ui` | Mrunmayee / Aditya |
| `feature/p2-comfort-feedback` | `-api` and `-ui` | Mrunmayee / Aditya |
| `feature/p2-style-metrics` | `-api`, `-ui`, plus `feature/p2-style-seed` (content) | Mrunmayee / Aditya / Aditya |
| `feature/p3-ranking` | unchanged; `feature/p3-ranking-corpus` for the datasets | Mrunmayee / Aditya |
| `feature/p3-photos` | `-api` and `-ui` | Mrunmayee / Aditya |
| `feature/p3-gaps-hardening` | `-api`, `-ui` | Mrunmayee / Aditya |

## 6. Alternative: if her backend or ML experience is thinner than assumed

Keep Aditya on the frontend and move the lighter, well-specified backend pieces to him: forecast client (1.4), `load-cities`, auth (1.8) and the retention sweep, while Mrunmayee keeps the rules engine, composition, model client, ranking validators and photo tagging. Alternatively, if she is stronger on ML than on infrastructure, Aditya (with Claude Code) takes CI, Render deploy and storage, and she keeps only `rules/`, `compose/`, `ranking/`, `comfort/`, `gaps/`, `integrations/model_client.py` and the eval runner.

## 7. Questions that would change this split

1. Her real backend experience: Python and FastAPI, SQL, Docker, deployment?
2. Her ML experience: prompt design, structured outputs, evals, vision models?
3. Hours per week and start date. The Phase 1 weekend plan assumes both are free.
4. Will she run Claude Code herself?
5. Is she the intended user for the 30-item test? If yes, she should not be the person who reviews its UX, and the photo consent (OQ-01) is hers to give.
6. Who operates production? Whoever holds the database and bucket can technically see the user's data (C10, OQ-02), so decide the account owner for Render and the storage before Phase 1.8.

## 8. Phase 1 decisions needed before either person starts

All have defaults, so a single 60-minute session where Aditya accepts or changes each is enough. Statuses are updated by Aditya afterwards.

| OQ | Needed by | Why it blocks |
|---|---|---|
| OQ-04, OQ-05, OQ-06 | Both | Item fields and slots: Mrunmayee's models, Aditya's item form |
| OQ-07, OQ-08, OQ-16 | Both | Rule thresholds and semantics: her engine and his `rules_cases.jsonl`. OQ-07 needs real thought (the `proposed` rules ELIG-04 and ELIG-05) |
| OQ-26 | Both | Time windows: Today page control and forecast parameter |
| OQ-19 | Both | What the 10 s target measures changes loading UX |
| OQ-17 | Mrunmayee | Snapshot and feedback storage |
| OQ-03, OQ-22, OQ-23 | Mrunmayee | Local versus deployed Phase 1, stack, derived requirements |

Until OQ-07 is decided neither the engine nor the rules cases should be finalised.

## 9. Working agreements

1. **Gate 0:** the decision session, plus an OpenAPI v0 merged on `develop` covering `spec.md` section 14 with example responses. Mrunmayee writes it with Aditya reviewing as the consumer.
2. **Contract changes** go through a PR labelled `contract`, touching only the OpenAPI definition and generated types, reviewed by the other person, merged before either builds on it.
3. **Mock first:** the frontend uses mock handlers derived from the OpenAPI examples until the matching `-api` branch merges.
4. **Integration check** after every `-api`/`-ui` pair: both run `make up` and walk the flow once at 375 px.
5. **Cross-review:** every PR has the other person as reviewer. Aditya checks IDs, rules, privacy and the data contract; Mrunmayee checks the UI against what the API actually returns, and the dataset format.
6. **Decision rights:** Aditya decides behaviour, open questions, UX and copy. Mrunmayee decides implementation within the spec. Disagreements go in `open-questions.md` as a row.
7. **Small PRs:** merge to `develop` twice a week at least; rebase daily; squash merge.
8. **No shared files in flight:** ask before editing the other person's files, or put the change in a one-file PR merged the same day.

## 10. Handoffs

| # | Handoff | From | To | What |
|---|---|---|---|---|
| H0 | Gate 0 | Aditya (decisions), Mrunmayee (OpenAPI v0) | Each other | Decisions on the OQ list; OpenAPI v0 and models |
| H1 | Rules cases | Aditya | Mrunmayee | `rules_cases.jsonl`, written before the engine |
| H2 | `p1-closet-today-api` | Mrunmayee | Aditya | Real items and recommendations endpoints replace mocks |
| H3 | `p1-closet-today-ui` | Aditya | Mrunmayee | Screens to deploy; 375 px walkthrough |
| H4 | Deployed `v0.1.0` | Mrunmayee | Aditya | URL and login for the 30-item test, which Aditya runs |
| H5 | Bad and good rankings | Aditya | Mrunmayee | Corpus before the ranking prompt |
| H6 | `p3-photos-api` | Mrunmayee | Aditya | Draft and confirm endpoints for `TagConfirm` |
