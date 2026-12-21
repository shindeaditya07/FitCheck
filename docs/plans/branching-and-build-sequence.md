# FitCheck: Two-Person Branching Rules and Build Sequence

**Version:** 1.0 (2026-12-09)
**Status:** Proposal, part of the split in `split-overview.md`. Extends `docs/branching-and-environments.md` (branch model, environments, promotion path), which stays the base. Section 7 lists what changes in existing docs if accepted.
**Audience:** Aditya (product slice, frontend, repo setup and CI) and Mrunmayee (engine, platform, AI lane, Render and keys)

**Starting point:** being on different sides does not mean working in different files. Both of you touch the database, the API contract, the Makefile, the lockfiles, `docs/` and the test fixtures. This document names those shared files, gives each one a rule, and then sequences the build so shared work lands first and in small pieces.

---

## 1. Where conflicts will actually happen

| Shared file or area | Why both touch it | Rule |
|---|---|---|
| Alembic migrations (`alembic/versions/`) | Items (Aditya) and recommendations, exclusions, model calls (Mrunmayee) share one linear history | See section 3.1. One migration per PR, owner of the table writes it, the second to merge renumbers |
| OpenAPI file and `apps/web/src/api/` generated types | Every endpoint change on either side regenerates them | Never resolve a conflict by hand: merge `develop`, run `make generate-types`, commit. CI `make check-types` enforces it |
| `services/api/main.py` router registration | Each module adds a router | One `router.py` per module; `main.py` discovers them (section 3.2) so nobody edits `main.py` again |
| `settings.py` and `.env.example` | New variables from both sides | One settings group per module (`ForecastSettings`, `ModelSettings`, `StorageSettings`, `ComfortSettings`); each owner edits only their group and its block in `.env.example` |
| `services/api/models/` (Pydantic) | Item is used by closet (Aditya) and compose (Mrunmayee) | One file per entity. Any change to a model used across the seam goes through a `contract` PR (section 3.3) |
| `Makefile` | New targets | Aditya owns it. Targets live in `make/*.mk` files per area (`web.mk`, `api.mk`, `eval.mk`, `deploy.mk`) included by the root; Mrunmayee asks for or adds a target in her own `.mk` file |
| Lockfiles (`uv.lock`, `package-lock.json`) | Dependency additions | Only Aditya touches `package.json` and `package-lock.json`. `uv.lock`: dependency additions go in a PR of their own with no other changes; on conflict run `uv lock` again and commit |
| `tests/fixtures/` and root `conftest.py` | Shared test data and database fixtures | Root `conftest.py` and shared fixtures: Mrunmayee. Module tests live in `services/api/tests/<module>/` with their own `conftest.py` |
| `evals/datasets/*.jsonl` | Authored data feeding her engine | Single writer: Aditya. Mrunmayee only reads and reports problems as issues or review comments |
| `docs/open-questions.md`, `README.md`, `docs/spec.md` | Both add to them | Append-only for open questions: add a row at the bottom of its section, one row per PR. Only Aditya changes statuses. README: each person owns named sections |
| `.github/workflows/`, Dockerfiles, `docker-compose.yml` | Setup and deploy | Aditya writes them. Mrunmayee reviews and holds the secrets they reference |
| `rules_table.yaml` and `rules_cases.jsonl` | Rules and the cases that test them | `rules_table.yaml` changes only in their own `feature/rules-<slug>` branch, with the cases updated in the same PR (cases are Aditya's file: Aditya makes that change, Mrunmayee makes the YAML change, and the PR carries both; open it as one shared PR and let the second author push to it) |

## 2. Branch rules

Base model stays as in `branching-and-environments.md` section 1: `main`, `develop`, `feature/p<phase>-<slug>`, `hotfix/<slug>`, squash merge, no force-push on `develop` or `main`, Conventional Commits citing IDs. Additions for two people:

1. **Branch from `develop`, never from the other person's unmerged branch.** Stacked branches turn one review problem into two. If you need something the other has not merged, ask for a small early PR (a contract stub, section 3.4) or build on a mock.
2. **Short-lived:** target two to three days and under about 400 changed lines. Merge when green rather than when complete; incomplete work stays behind a stub, a disabled route or an unused module (nothing user-visible half-done on `develop` because staging is a real environment).
3. **Open a draft PR on the first day** with the list of files you expect to touch. That is the visibility mechanism: before starting a branch, run `gh pr list --state open` and `gh pr diff <n> --name-only` to see overlap.
4. **Keep your branch current by merging `develop` into it** at least daily and before opening for review (`git merge origin/develop`). Do not rebase a branch someone has reviewed. Squash merge on landing keeps `develop` linear anyway.
5. **Own-directory rule:** you only change files in your own directories (`split-overview.md` section 3). If you must change the other person's file, either ask, or make it a one-file PR labelled `cross-owner`, reviewed by the owner and merged the same day.
6. **Review within one working day.** A PR waiting longer than that is escalated by message, not by waiting. If the reviewer is away, the author may merge a green PR that only touches their own directories after leaving a note, and the reviewer reviews afterwards.
7. **`develop` is always green and always deployable to staging.** Whoever breaks it fixes it first, and nothing else merges until it is fixed.
8. **Releases:** one release (OQ-03, 2026-12-22). Mrunmayee merges `develop` into `main` and tags `v1.0.0` after Phase 3, because she runs Render and holds the secrets. Aditya approves the tag in the `release.yml` environment, so each tag has two people's sign-off.
9. **Naming:** `feature/p<phase>-<slug>` as in the branch plan. The owner is in `CODEOWNERS` and the commit author, so no person prefix is needed.

## 3. Mechanisms that remove the shared-file conflicts

### 3.1 Alembic: one head, one lane

- CI job `migration-check` also asserts there is exactly one head (`alembic heads | wc -l` equals 1).
- A PR that adds a migration says so in the title (`[migration]`). Only one open `[migration]` PR per person at a time.
- If two migration PRs are open, the second to merge runs `alembic merge` or, better, changes its `down_revision` to the new head and renumbers the file before merging. Never edit a migration that is already on `develop`.
- Migrations are backward compatible for one release (rollback does not need a downgrade, `branching-and-environments.md` section 5).
- **Order of tables:** `0001_initial` is written once, in `feature/p1-foundation` by Mrunmayee from `data-contract.md`, including items, so Aditya does not need a migration before his closet slice. Later tables (feedback events, style profile, offset history, drafts) are added by whoever builds that module.

### 3.2 Routers and settings

- Each module exposes `router.py` with an `APIRouter`. `main.py` imports every `services/api/*/router.py` by discovery, so adding an endpoint never edits `main.py`.
- Settings are grouped per module; `.env.example` has one commented block per group.

### 3.3 Contract changes

An endpoint or model shared across the seam changes only through a PR labelled `contract` that touches the endpoint definition, the model, the regenerated types and the example response, and nothing else. It is reviewed by the other person and merged before either builds on it. Additive changes (a new optional field) merge in a day; breaking changes need agreement in the PR first.

### 3.4 Contract stubs: the frontend runs on the real stack from day one

Mrunmayee's Gate 0 PR adds every platform endpoint as a **stub that returns its OpenAPI example response**, tagged `stub=true` in the OpenAPI description. Aditya's closet, comfort and gaps endpoints are real from the start (he owns them). Effects:

- The frontend always runs against the real API shape through `make up`, so mock drift is not a risk.
- MSW mocks are used only in unit tests.
- Replacing a stub with the real implementation is a normal PR for Mrunmayee: same shape, the example becomes a recorded fixture, contract tests prove it.
- A CI check counts stubs in each tag's build; `v1.0.0` must have zero stubs.

### 3.5 Where the product slice meets the engine

The engine reads items and style weights that Aditya's modules own. To avoid cross-imports:

- The engine depends on a small read-only interface in `services/api/closet/repository.py` (`list_items(user_id)`) and `comfort/profile.py` (`get_style_weights(user_id)`), written by Aditya in his first branches (H2, H5), with fakes in `tests/fixtures/`.
- The engine never imports the closet's router, and the closet never imports the engine.
- Changes to those interface signatures are `contract` PRs.

## 4. Build sequence

Estimates come from `build-plan.md` (Phase 1 about a weekend plus 2 to 3 evenings, Phase 2 1 to 2 weeks, Phase 3 2 to 3 weeks) and assume Claude Code writes most of the code. They are estimates, not commitments, and they assume both of you have those hours (an open question, `split-overview.md` section 7).

Each stage ends with a merge point on `develop`. Stages inside a phase run in parallel between merge points. A stage does not start before its inputs are merged.

### Phase 1: location, weather, rules, manual closet

| Stage | Aditya | Mrunmayee | Merge point and check |
|---|---|---|---|
| 1.0 Decisions | Run the decision session (OQ-03 to 08, 16, 17, 19, 22, 23, 26) | Attend; note which defaults she can build on | Decisions recorded in `open-questions.md`; OQ-07 may stay open |
| 1.1 Skeleton (day 1, first merge of all) | `feature/p1-foundation` setup part: `develop`, branch protection, `CODEOWNERS`, compose, Dockerfiles, `Makefile` with `make/*.mk`, pre-commit, `ci.yml`, `.env.example` | Review it | **Merged first**, same day, as an empty skeleton. Everyone branches from here |
| 1.2 Foundations (parallel) | `feature/p1-web-foundation`: scaffold, MSW for tests, `copy/` | `feature/p1-foundation`: package layout, models, `.brd_lock` and checks, Alembic `0001_initial`, OpenAPI v0 with contract stubs | `make lint && make test && make brd-check` on both; stubs visible in `make up` |
| 1.3 Inputs for the engine (parallel) | `feature/p1-rules-cases` tranches 1 to 3 (ELIG-01 to 03) and `copy_check.py`; `feature/p1-closet` (closet module, `repository.py` interface, Closet and ItemNew screens) | `feature/p1-weather-rules` part 1: geocoding, `load-cities`, forecast client, cache, fallback, fixtures | Cases tranche 1 merged before she starts the engine (H1); closet interface merged (H2) |
| 1.4 Engine and Today (parallel) | `feature/p1-rules-cases` remaining tranches, edge cases; `feature/p1-today-ui` against the real stubs | `feature/p1-weather-rules` part 2: rules engine against his cases, then composition and pre-score; `feature/p1-today-api` replaces the stubs | 100% rules cases (`make eval-smoke`); Today works end to end on `make up` (H3). **Integration walkthrough at 375 px, both present** |
| 1.5 Local close | Phase 1 walkthrough on `make up` at 375 px | Review | Phase 1 merged to `develop`; nothing deployed. Deploy moved to the Final stage (OQ-03, 2026-12-22) |
| 1.6 Carry on | Author Phase 2 seed content and Phase 3 corpora early (data only) | Start `p2-retention` early if free | The 30-item gate now runs after the single release (Final stage) |

### Phase 2: comfort profile and feedback

| Stage | Aditya | Mrunmayee | Merge point and check |
|---|---|---|---|
| 2.0 Entry | Confirm OQ-10, 11, 14, 18 | Review their effect on pre-score and the retention job | Phase 1 merged, OQ decided |
| 2.1 Parallel | `feature/p2-comfort-feedback` (full stack): setup, offset history, feedback prompt, updates | `feature/p2-retention`: sweep job and tests | `make test && make eval-smoke && make brd-check` |
| 2.2 Parallel | `feature/p2-style-seed`: gallery, selection, initial weights, profile interface (H5) | `feature/p2-prescore-admin`: style term using the interface, admin aggregate endpoint | Reference-closet check: a profile change moves the top outfit the right way |
| 2.3 Close | `feature/p2-style-metrics`: Metrics endpoint and page | Review | `make copy-check`; Phase 2 merged to `develop`, no tag |

### Phase 3: photos, ranking, gaps

| Stage | Aditya | Mrunmayee | Merge point and check |
|---|---|---|---|
| 3.0 Entry | Decide OQ-01 (photo consent), OQ-02 (hosting and access), OQ-12 (provider), OQ-27 | Provider terms review for ADR 0002 | Entry gates answered |
| 3.1 Ranking foundation | `feature/p3-ranking-corpus`: 40+ bad and 20+ good rankings (H6) | `feature/p3-ranking` part 1: `ModelClient`, fake, budget, breaker, ADR 0002 | Corpus merged before the validators and prompt |
| 3.2 Ranking and photos (parallel) | `feature/p3-gaps` (full stack); photo labels for `eval-tags` | `feature/p3-ranking` part 2: validators, fallback, prompt, `make eval`; then `feature/p3-photos-api` | No seeded bad ranking accepted; eval within budget |
| 3.3 Photo UI | `feature/p3-photos-ui`: `ItemPhoto`, `TagConfirm` (H7) | Finish `eval-tags`, EXIF tests | Contract tests with real stack |
| 3.4 Hardening | `feature/p3-hardening-content`: injection fixtures, README | `feature/p3-hardening`: injection tests, runbook, smoke checks | Full definition of done (`spec.md` section 22) except items that need production; no tag yet |

### Final stage: release (one release, OQ-03 decided 2026-12-22)

| Stage | Aditya | Mrunmayee | Merge point and check |
|---|---|---|---|
| F.1 Deploy (pairing) | `feature/p1-login-ui`; `staging.yml`, `release.yml`, Dockerfile adjustments | `feature/p1-auth-deploy`: auth, health endpoints, Render services and secrets, staging then production | Staging synthetic check green; both approve; tag `v1.0.0`; production smoke check |
| F.2 Adoption test (about two weeks) | Run the 30-item test with the user (H4) | Watch logs and health; rehearse a rollback; finish the runbook | Gate: 30 items logged. If not, stop and revisit (`build-plan.md` 1.9); changes ship as later releases |

## 5. Weekly rhythm

- **Start of each stage (15 minutes):** each says which branch they start, which files they will touch, and what they need from the other. Open the draft PRs.
- **Mid-stage check by message:** anything blocked for more than a day.
- **End of stage:** merge point, integration walkthrough on `make up` for stages marked above, update the "current status" section in `docs/claude-project-context.md` at the end of each phase.
- **Rule for conflicts you cannot resolve:** stop, tell the other person which file, and decide together who changes it; never force-push to settle it.

## 6. Merge-readiness checklist (every PR)

- Branch is current with `develop`; CI green.
- Validation command from `build-plan.md` for the deliverable passes, with real output pasted in the PR.
- `make brd-check` and `make copy-check` green.
- Touches only your directories, or is labelled `cross-owner` or `contract`.
- Migration noted in the title if present; `alembic heads` is one.
- Generated types regenerated if the API changed.
- Tests tagged `req(...)` for every requirement or rule touched.
- Other person assigned as reviewer; a learning note in the PR if it is one of Mrunmayee's learning deliverables.

## 7. Changes to existing docs if accepted

| Doc | Change |
|---|---|
| `branching-and-environments.md` section 2 | Replace branch list with the cut branches in `split-overview.md` section 5; add the rules in section 2 of this file; add the `[migration]`, `contract`, `cross-owner` labels |
| `branching-and-environments.md` section 4 | Per-module settings groups |
| `build-plan.md` layout | Add `make/*.mk`, per-module `router.py`, `closet/repository.py`, `comfort/profile.py`; `rules_cases.jsonl` single writer |
| `build-plan.md` Phase 1, 1.8 | Render on Mrunmayee's account; Aditya writes the workflows |
| `build-plan.md` CI | Add the single-head migration check and the stub counter |
| `docs/open-questions.md` | OQ-02 records the operator and key holder |
| `AGENTS.md` | Add: own your directory, never hand-edit generated files, contract PRs |
| `CODEOWNERS` | New file |
