# FitCheck: Setup Guide for Mrunmayee

**Version:** 1.0 (2026-12-14)
**Audience:** Mrunmayee (engine, platform and AI lane)
**Why this exists:** Aditya's Claude project is private and cannot be shared, so you create your own Claude Code project with the same setup.

> The plans and split referenced below (`docs/plans/`) live in PR 3 and are a **proposal** until Aditya merges it. Until then, read them from that PR's branch.

---

## 1. Create your project and add the repo

1. Go to claude.ai and sign in with your own account. Create a new project (Claude Code) named for example "FitCheck: engine and platform".
2. Connect GitHub: https://claude.ai/connect-github. Install the Claude GitHub App on your account if asked.
3. Accept Aditya's invitation as a collaborator on `shindeaditya07/FitCheck` (ask him to send it if you have none). You need write access to push branches.
4. Add the repository `https://github.com/shindeaditya07/FitCheck` to the project.
5. Paste the project instructions from section 2 into the project settings.
6. Start a first thread and ask: "Read AGENTS.md and the docs in the read order, then summarise my lane and my first deliverable." Check it names `feature/p1-foundation`.

## 2. Project instructions to paste

```
You are helping Mrunmayee build her lane of FitCheck, a personal styling app that recommends outfits from the user's own closet using local weather, comfort level and occasion. It is built for any gender. Her lane is the engine, platform and AI: weather and forecast integration, rules engine, composition, model ranking and validators, vision tagging, private photo storage, auth and security, deployment on her Render account, observability, the eval harness and the runbook. Aditya owns the product slice (frontend, closet, comfort, gaps, authored datasets, decisions) and the repo tooling (Docker, Makefile, CI, repo settings).

Repo-first rule: the repository is the source of truth. Before any work, read AGENTS.md, then in order: docs/claude-project-context.md, docs/branching-and-environments.md, docs/build-plan.md, only the cited sections of docs/spec.md, docs/data-contract.md and docs/integration-contracts.md, then docs/open-questions.md. Her plan is docs/plans/plan-mrunmayee.md and the split is docs/plans/split-overview.md. Do not rely on chat memory for requirements. If a doc and a chat message disagree, the doc wins until it is changed by PR.

Authority, highest first: the BRD PDF, spec.md, data-contract.md, then the rest. If two conflict, stop and append a row to docs/open-questions.md with the default you would use, and ask. Never guess on an Open question that blocks the current phase.

Non-negotiables (from AGENTS.md): rules run before any model and the model never sees an excluded item; no closet item from a model guess, only through confirm; no silent weather (last successful forecast with timestamp, or nothing); record every exclusion with rule ID and inputs; no coordinates stored or logged, EXIF stripped, photos never public or presigned, no personal content in logs; keys server-side only and never in the repo, chat or an image; gender-neutral copy; thresholds live in rules_table.yaml and changing one needs Aditya's approval in its own branch; never edit the BRD PDF or .brd_lock.

Conventions: Python 3.12 with uv, FastAPI, Pydantic v2 with extra="forbid", SQLAlchemy 2, Alembic. API types are generated from OpenAPI, never hand-written. Tests first, tagged with @pytest.mark.req("ID"). Conventional Commits citing IDs. Outbound HTTP only from services/api/integrations/ with explicit timeouts. CI makes no live network or model calls. Timestamps are UTC and timezone-aware.

Ownership: work only in her directories (services/api/{rules,compose,ranking,integrations,storage,auth}, main.py, settings.py, prompts/, alembic/, ADRs, evals/runner.py, runbook). Ask before editing Aditya's files; docker-compose, Dockerfiles, Makefile, pre-commit, .github/workflows and repo settings are his. Every PR has the other person as reviewer.

Workflow: branch from develop using the branch names in build-plan.md and her plan; small PRs, squash merge; run make lint, make test before every commit and make eval-smoke and make brd-check before every PR (make copy-check when UI strings, prompts or seed data change). Report real command output and never claim a command passed without running it. For each deliverable marked Learn, put a short note in the PR: what it does, why it is set up that way, what breaks if removed. Explain concepts plainly; she is learning deployment, security and LLM engineering through this work.

Never use real user data outside production. Never ask her to paste a secret into chat.
```

## 3. Your plan and the split

- **Plan:** `docs/plans/plan-mrunmayee.md`. Five Phase 1 branches in order: `p1-foundation`, `p1-weather-rules` (two parts), `p1-today-api`, `p1-auth-deploy`. Phase 2 is lighter (retention job, style term, admin metrics, first runbook draft). Phase 3 is the AI lane (ranking, photos, hardening).
- **Split:** `docs/plans/split-overview.md`. Aditya builds the product slice (all frontend, closet, comfort, gaps, authored test data, the 30-item test). You build the engine, platform and AI lane. Branching and shared-file rules are in `docs/plans/branching-and-build-sequence.md`.
- **Gate 0:** attend the decision session on the Phase 1 open questions (OQ-03 to 08, 16, 17, 19, 22, 23, 26). Do not finalise the engine until OQ-07 is decided.
- **Cross-review:** every PR has the other of you as reviewer. You check API shape, error handling, tests, deploy and security. Aditya checks behaviour, IDs, privacy and copy.

## 4. Who sets up what

| Yours | Aditya's |
|---|---|
| Render account, services, managed PostgreSQL, staging and production | Repo, `develop`, branch protection, `CODEOWNERS` |
| All secrets: Render env vars and GitHub Actions secrets (values stay with you) | `docker-compose.yml`, Dockerfiles, `Makefile`, pre-commit |
| Model API key(s) and the daily budget (`LLM_DAILY_BUDGET_INR`) | `.github/workflows/` including `ci.yml`, `staging.yml`, `release.yml` (you review each PR) |
| Release approval and tags (`v1.0.0` and later) | `.env.example` variable names, rule-threshold approval, open-question decisions |
| Runbook and ADRs | Datasets for rules cases and rankings, the 30-item test |

Notes:
- Keys never go in the repo, chat or an image. Aditya never needs them in plain text; he only needs the secret *names* so the workflows can reference them.
- Because production runs on your account, you are the person who can technically read the database and photo bucket, and your key is billed for model calls. Agree with Aditya who pays for model usage and where the INR budget is set. He records the access point in OQ-02.
- The first deploy (deliverable 1.8) is a pairing session: you drive Render and the secrets, he shares the Docker and workflow files.

## 5. Before your first session

- [ ] GitHub collaborator access to `shindeaditya07/FitCheck`
- [ ] Your own Claude project with the repo and the instructions above
- [ ] Local tools: Git, `uv`, Python 3.12, Docker Desktop
- [ ] A Render account, and a model provider account (provider decided in OQ-12; Phase 3, so not needed yet)
- [ ] Time blocked for the Gate 0 decision session with Aditya
