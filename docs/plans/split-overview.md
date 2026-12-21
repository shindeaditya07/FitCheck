# FitCheck: Work Split Overview (Aditya and Mrunmayee)

**Version:** 2.1 (2026-12-09)
**Status:** Proposal. Nothing here changes `build-plan.md` or `branching-and-environments.md` until Aditya accepts it; section 5 lists the amendments.
**Companion docs:** `plan-aditya.md`, `plan-mrunmayee.md`, `branching-and-build-sequence.md` (shared-file rules, branch rules and the stage-by-stage build order)

**Change in 2.1:** Aditya set up the account rule: Mrunmayee's Render account and model API keys are used, and Aditya does the rest of the setup (repo, tooling, Docker, CI). Section 3 and the lanes in sections 1 and 2 reflect it.

**Change from 1.x:** a plain frontend/backend split would leave Mrunmayee with only a slice of the work and no reason to touch deployment, security or LLM engineering. Aditya asked for a split she can learn from. This version splits by **feature slice** (each person builds their features end to end) plus a **platform and AI lane** that Mrunmayee owns because it is where the most transferable learning is.

---

## 1. The split in one paragraph

- **Aditya: product slice.** Everything the user touches and tunes: the whole frontend, plus the backend modules for the closet, comfort offset and feedback, style seed and profile, gaps and user metrics. These are CRUD, arithmetic and rule-based logic, so he can build each feature end to end. He is also BRD owner: decisions, the independently authored test data, and the 30-item test.
- **Mrunmayee: engine, platform and AI lane.** Weather and forecast integration, the rules engine, composition, model ranking and validators, vision tagging, private photo storage, auth and security, deployment on her Render account (including secrets and releases), observability, the eval harness and the runbook. Aditya sets up the repository, tooling, Docker and CI around her.

Why this seam: it follows the module directories already in `build-plan.md` (`closet/`, `comfort/`, `gaps/` against `rules/`, `compose/`, `ranking/`, `integrations/`, `storage/`, `auth/`), so ownership is per directory with few shared files. Aditya's slice is the part where his frontend strength carries the feature; hers is the part that teaches the most.

## 2. What Mrunmayee learns (the point of this split)

| Skill | Where it happens |
|---|---|
| Render deploy on her own account: services, managed PostgreSQL, environment variables, secrets handling | 1.8 |
| Releases: tags, the `release.yml` approval step, production smoke check, rollback to the previous tag | 1.8, every phase tag |
| Reading and reviewing Docker and GitHub Actions setup Aditya writes (she approves each PR and writes the learning note) | 1.1, 1.8 |
| Database migrations, backward-compatible releases, rollback | 1.3, every phase |
| Auth: Argon2id, cookie sessions, CSRF, rate limiting | 1.8 |
| Resilience: caching, fallback to last-success, retries, circuit breaker | 1.4, 3.1 |
| Rules engines and property-style testing | 1.5 |
| LLM engineering: prompts, structured output, output validators, injection tests, cost budgets, latency | 3.1 to 3.3, 3.7 |
| Vision tagging with human-in-the-loop confirmation and evals | 3.5 |
| Private object storage, EXIF stripping, ownership checks | 3.4 |
| Observability and operations: health checks, logs without personal content, runbook | 1.8, 3.8 |
| Scheduled jobs | 2.6 |

To make deployment learnable and not just assigned, **the first deploy (1.8, the final stage after Phase 3) is a pairing session**: she drives Render and the secrets, Aditya shares the Dockerfiles and workflow files he wrote, so both can operate it.

## 3. Ownership map (by directory)

| Area | Owner | Notes |
|---|---|---|
| `services/api/{rules,compose,ranking,integrations,storage,auth}/`, `main.py`, `settings.py`, `prompts/`, `alembic/`, `docs/adr/`, `docs/runbook.md` | Mrunmayee | Engine and platform code |
| `docker-compose.yml`, Dockerfiles, `Makefile`, pre-commit config, `.github/workflows/`, `.env.example` (variable names), repo settings (`develop`, branch protection, `CODEOWNERS`) | Aditya | Setup. Mrunmayee reviews every PR here |
| Render account and services, production and staging secrets, GitHub Actions secrets, the model API key and its daily budget (`LLM_DAILY_BUDGET_INR`) | Mrunmayee | She holds the accounts and keys. Keys never go in the repo, chat or an image; Aditya never needs them in plain text |
| `services/api/rules/rules_table.yaml` | Mrunmayee edits, **Aditya approves** | Thresholds are BRD-owner decisions; own branch per `branching-and-environments.md` section 1 |
| `services/api/{closet,comfort,gaps}/` (and their routers) | Aditya | Product logic |
| `apps/web/**` (except generated `src/api/`) | Aditya | |
| `apps/web/src/api/` and the OpenAPI file | Generated | Run `make generate-types` after any API change; never hand-resolve a merge conflict in it, regenerate |
| `scripts/copy_check.py` | Aditya | |
| `scripts/check_brd_sha.py`, `check_req_ids.py`, `load_cities.py`, `user_hash.py` | Mrunmayee | |
| `evals/datasets/**` (authored data) | Aditya authors; Mrunmayee reviews | Independent of the engine on purpose (section 4) |
| `evals/runner.py`, `evals/results/` | Mrunmayee | |
| `docs/open-questions.md`, `README.md` | Shared, append-only | Add, never rewrite the other's text. Only Aditya changes statuses |
| BRD PDF, `.brd_lock` | Locked | Own branch, Aditya only |

**Alembic migrations:** there is one linear history, so two open migrations conflict. Rule: the owner of the module writes the migration in their own branch; whoever merges second rebases and renumbers before merging. Say in the PR when a migration is included.

Add a `CODEOWNERS` file with these paths.

## 4. Why Aditya authors the test data

The author of the rules engine should not also write its test cases, or the cases copy their misreadings of `spec.md`. As BRD owner Aditya reads intent best, and `reference-closets.md` already names him as the labeller. It needs no code, so he can start on day one while she builds the platform.

## 5. Amendments to the branch plan if accepted

Merge target is `develop`. Where one deliverable had both halves, the branch now belongs to whoever owns the slice.

| Existing branch | Becomes | Owner |
|---|---|---|
| `feature/p1-foundation` | unchanged; sibling `feature/p1-web-foundation` for the web scaffold | Mrunmayee / Aditya |
| `feature/p1-weather-rules` | unchanged | Mrunmayee |
| (new) `feature/p1-rules-cases` | `rules_cases.jsonl`, `copy_check.py` | Aditya |
| `feature/p1-closet-today` | `feature/p1-closet` (closet API and screens), `feature/p1-today-api` (recommendation endpoints), `feature/p1-today-ui` | Aditya / Mrunmayee / Aditya |
| `feature/p1-auth-deploy` | unchanged; Login page in `feature/p1-login-ui` | Mrunmayee / Aditya |
| `feature/p2-comfort-feedback` | unchanged for 2.1 and 2.3 (full stack); 2.6 moves to `feature/p2-retention` | Aditya / Mrunmayee |
| `feature/p2-style-metrics` | 2.2, 2.5 user metrics in `feature/p2-style-metrics` (Aditya); 2.4 style term and DR-10 admin endpoint in `feature/p2-prescore-admin` (Mrunmayee) | Aditya / Mrunmayee |
| `feature/p3-ranking` | unchanged; `feature/p3-ranking-corpus` for the datasets | Mrunmayee / Aditya |
| `feature/p3-photos` | `-api` (Mrunmayee) and `-ui` (Aditya) | |
| `feature/p3-gaps-hardening` | 3.6 gaps full stack in `feature/p3-gaps` (Aditya); 3.7 to 3.8 in `feature/p3-hardening` (Mrunmayee, with Aditya's fixtures) | |

## 6. If it is too lopsided

Her lane is heavier on unfamiliar technology, so slips are likely on 1.8 and 3.x. Pressure valves, in order: (1) Aditya pairs on 1.8; (2) he takes the forecast client (1.4) and `load-cities`. CI and Docker are already his. If instead she wants more application logic, move `gaps/` (3.6) and `comfort/` (2.1, 2.3) to her. Either way the ownership-by-directory rule and cross-review stay.

## 7. Questions that would change this split

1. Her experience with Python and FastAPI, SQL, Docker, and any deployment or prompt work. This decides how much pairing the first two phases need.
2. Hours per week and start date. The Phase 1 weekend plan assumes both are free.
3. Will she run Claude Code herself?
4. Is she the intended user for the 30-item test (BRD risk 1)? If yes, she should not also review its UX, and photo consent (OQ-01) is hers to give.
5. **Decided:** production runs on Mrunmayee's Render account and model API keys. Consequence for OQ-02 and C10: she, not Aditya, is the person who can technically read the database and photo bucket, and her key is billed for model calls. Aditya should record this in OQ-02, and the user must be told plainly who operates the storage. Also agree who pays for model usage and where the INR budget is set.
6. Does she have a phone for 375 px and HEIC testing? (Aditya covers this if not.)

## 8. Phase 1 decisions needed before either person starts

All have defaults; one 60-minute session where Aditya accepts or changes each is enough. Statuses are updated by Aditya afterwards.

| OQ | Needed by | Why it blocks |
|---|---|---|
| OQ-04, OQ-05, OQ-06 | Both | Item fields and slots: the closet module, her models, the item form |
| OQ-07, OQ-08, OQ-16 | Both | Rule thresholds and semantics: her engine and his `rules_cases.jsonl`. OQ-07 needs real thought (the `proposed` rules ELIG-04 and ELIG-05) |
| OQ-26 | Both | Time windows: Today page control and forecast parameter |
| OQ-19 | Both | What the 10 s target measures changes loading UX |
| OQ-17 | Mrunmayee | Snapshot and feedback storage |
| OQ-03, OQ-22, OQ-23 | Mrunmayee | Local versus deployed Phase 1, stack, derived requirements |

Until OQ-07 is decided, neither the engine nor the rules cases should be finalised.

## 9. Working agreements

1. **Gate 0:** the decision session, then an OpenAPI v0 merged on `develop` covering `spec.md` section 14 with examples. Mrunmayee writes the platform endpoints and the skeleton; Aditya fills in the closet, comfort, gaps and metrics endpoints. Each reviews the other's half.
2. **Contract changes** go through a PR labelled `contract` touching only the endpoint definitions and generated types, reviewed by the other person.
3. **Mock first:** the frontend uses mock handlers derived from OpenAPI examples until the matching endpoint merges.
4. **Integration check** after each phase: both run `make up` and walk the flow at 375 px.
5. **Cross-review:** every PR has the other as reviewer. Aditya checks behaviour, IDs, privacy, copy and the data contract. Mrunmayee checks API shape, error handling, tests and anything that touches deploy or security.
6. **Decision rights:** Aditya decides behaviour, open questions, UX and copy. Mrunmayee decides implementation, tooling and infrastructure within the spec. Disagreements go in `open-questions.md` as a row.
7. **Learning rule:** when she hits something new (CI, deploy, auth), she writes a short "what I learned and how it works" note in the PR description. It doubles as the runbook seed and checks that the idea is understood.
8. **Small PRs:** merge to `develop` at least twice a week; rebase daily; squash merge.
9. **Own your directory:** ask before editing the other's files, or put the change in a one-file PR merged the same day.

## 10. Handoffs

| # | Handoff | From | To | What |
|---|---|---|---|---|
| H0 | Gate 0 | Both | Both | Decisions; OpenAPI v0 and models |
| H0b | Setup | Aditya | Mrunmayee | Working repo: compose, Dockerfiles, Makefile, pre-commit, `ci.yml`, `develop`, branch protection |
| H0c | Accounts | Mrunmayee | Aditya | Render services and staging URL, GitHub Actions secrets set (values stay with her) |
| H1 | Rules cases | Aditya | Mrunmayee | `rules_cases.jsonl`, before the engine |
| H2 | Closet and item model | Aditya (API and form) | Mrunmayee | Items she needs to compose outfits; agreed via the data contract |
| H3 | `p1-today-api` | Mrunmayee | Aditya | Recommendation, explain and worn endpoints replace mocks |
| H4 | Deployed `v1.0.0` (after Phase 3) | Mrunmayee | Aditya | URL and login for the 30-item test, which Aditya runs |
| H5 | Style profile | Aditya | Mrunmayee | Read interface to the profile weights for 2.4 |
| H6 | Bad and good rankings | Aditya | Mrunmayee | Corpus before the ranking prompt |
| H7 | `p3-photos-api` | Mrunmayee | Aditya | Draft and confirm endpoints for `TagConfirm` |
