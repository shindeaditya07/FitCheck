# FitCheck: GitHub settings for `shindeaditya07/FitCheck`

Repo: <https://github.com/shindeaditya07/FitCheck>
Written 2026-12-17. Derived from `docs/branching-and-environments.md` (section numbers below are from that file), `docs/build-plan.md` (CI/CD Pipeline Detail), `docs/plans/split-overview.md` and `docs/plans/branching-and-build-sequence.md`. Authority order if files disagree: BRD PDF > `spec.md` > `data-contract.md` > `AGENTS.md` > the rest.
Owner of this guide: **Aditya** (repo settings are his lane). Related: [llm-keys-setup.md](llm-keys-setup.md), [render-setup.md](render-setup.md).

Confidence tags: **[Certain]** = checked today (repo via the GitHub API, or a doc in this repo). **[Likely]** = strong inference. **[Guessing]** = check before relying on it.

---

## Where things stand (checked against the repo 2026-12-17)

**Done:** PRs 3, 4 and 5 merged. `develop` exists and is the default. Rebase merging off, auto-delete head branches on, wiki off. Rulesets `protect-main-develop` and `protect-release-tags` exist and are active. Environments were created (I can't read them through the API, so I haven't verified them).

**Fix these now. They will lock you out:**
1. **`protect-main-develop` (to become `protect-develop` and `protect-main`, section 4) requires six status checks** (`lint-backend`, `lint-frontend`, `secret-scan`, `brd-check`, `copy-check`, `container-build`), but there is no `.github/workflows/` yet. A required check that never runs never passes, so **no PR can merge into `develop` or `main`, including the PR that adds `ci.yml`**. Edit the ruleset and untick **Require status checks to pass** (keep the list written down from section 11). Tick it again after `ci.yml` has run once.
2. **"Require branches to be up to date before merging" is on** (`strict`). Untick it; the guide says to leave it off.
3. **Required approvals is 1 and you are the only collaborator.** You can't approve your own PR, so you are blocked here too. Set it to **0** until Mrunmayee joins, then back to **1**.
4. **Require conversation resolution before merging** is off; tick it.

**Still to do:** invite Mrunmayee (section 2); `CODEOWNERS` and `ci.yml` in the setup PR; required checks after CI runs; secrets during the Render pairing session; leftover branches (`claude/project-thread-nkej9m`, `claude/project-thread-uz11rb`, `feature/fitcheck-docs`, `feature/p1-setup-guides`) can be deleted from the Branches page now that their PRs are closed.

The original "do this now" list is replaced by the above. Sections 1 to 14 below keep the reasoning and exact click paths.

---

## Read this first

- **[Certain] The repo is public.** Keep it public. On GitHub Free a private repo gets no environment secrets, no required reviewers and no enforced branch protection. Nothing secret lives in the repo anyway (AGENTS.md: keys server-side only, the user's real data exists only in production).
- **[Certain] Current state (API check today):**
  - Branches: `main` plus two `claude/project-thread-*` branches and `feature/fitcheck-docs` (its PR #2 was closed unmerged). **There is no `develop` yet.**
  - Open PRs: **#3** (work split and plans) and **#4** (Mrunmayee's setup guide), both targeting `main`.
  - No rulesets, no branch protection. Default branch `main`. Merge commit, squash **and rebase** all allowed. Auto-delete head branches **off**. Wikis **on**. Secret scanning and push protection already **enabled**; Dependabot security updates off.
  - The repo holds only docs and `.claude/settings.json`: **no `.github/workflows/`, no code, no `CODEOWNERS`.** So there are no CI checks to require yet.
- **[Certain] Two people, so the reference project's "0 approvals" rule does not apply.** `docs/plans/split-overview.md` section 7 says every PR has the other person as reviewer, and the setup PR asks for "one approval, CI green, no force-push". GitHub does not let you approve your own PR, which is fine here: Aditya's PRs are approved by Mrunmayee and hers by Aditya. This needs Mrunmayee added as a **collaborator with Write access** (section 2).
- **[Certain] There are four environments, not two** (branching doc section 3): Local, CI, Staging (`develop` merges), Production (`v*` tag with approval). Both `staging` and `production` get a GitHub environment (sections 8 and 9).
- **Names below are proposals** for workflows that don't exist yet. The build plan lists CI job names but not the secret names; Aditya writes the workflows, so use these names there, or update this guide in the same PR.
- **Real keys never go in GitHub** except Render deploy hooks (section 12).

| # | Section | When |
|---|---|---|
| 1 | Merge the open docs PRs, then create `develop` and make it default | Now |
| 2 | Invite Mrunmayee as collaborator | Now |
| 3 | General settings (merge buttons, auto-delete, wiki) | Now |
| 4 | Branch ruleset for `main` and `develop` | Now |
| 5 | Tag ruleset for `v*` | Now |
| 6 | Actions settings | Now |
| 7 | Security settings | Now (mostly done) |
| 8 | `staging` environment | Now (empty) |
| 9 | `production` environment | Now (empty) |
| 10 | `CODEOWNERS` | With the setup PR |
| 11 | Required status checks | After each CI job has run once |
| 12 | Secrets and variables | During the Render guide |
| 13 | Things you do **not** create in GitHub | Read once |
| 14 | Clean-up and failure emails | Any time |

About 25 minutes for the "now" steps.

---

## 1. `develop`: create it, make it the default (now)

### 1a. Order matters
1. Review and merge **PR #3** (plans) and **PR #4** (setup guide) into `main`. They target `main` because `develop` doesn't exist yet. Use **Squash and merge**; it doesn't matter here because `develop` doesn't exist yet to diverge from.
2. **Then** create `develop` from `main`: **Code** tab → branch dropdown → type `develop` → **Create branch: develop from main**.
3. Make it the default: **Settings** → **General** → **Default branch** → ⇄ → `develop` → **Update** → **I understand, update the default branch**.

[Certain] `release.yml` (tags) and `staging.yml` (pushes to `develop`) triggers don't depend on the default branch.
[Likely] Making `develop` the default means new PRs target it unless you choose otherwise, which prevents a feature PR landing straight on `main`.

### 1b. Old branches
`feature/fitcheck-docs` (PR #2) and the old `claude/project-thread-*` branches are leftovers. **Do not delete anything without checking** that PR #3 and #4 are merged first; then delete from the **Branches** page (trash icon), or ask Claude.

Feature branches (`feature/p1-foundation` etc., branching doc section 2): cut each from `develop`, never from the other person's unmerged branch (`docs/plans/branching-and-build-sequence.md` rule 1).

---

## 2. Invite Mrunmayee (now)

**Settings** → **Collaborators** → **Add people** → her GitHub username → role **Write**. [Certain] Not Admin: she doesn't need to change repo settings, and Admin would let her bypass the rules in section 4 (the bypass list is empty, but admins can edit rulesets).
[Guessing] Her GitHub username isn't in any project file. Ask her; don't guess it.

---

## 3. General settings (now)

**Settings** → **General**.

### Features
- Untick **Wikis** (docs live in `docs/`).
- Leave **Issues** ticked (`docs/plans/` suggests using issues for cross-owner problems). **Projects**, **Discussions**: nothing depends on them.

### Pull Requests
1. **Allow merge commits**: ticked.
2. **Allow squash merging**: ticked. Default commit message: **Pull request title and description**.
3. **Allow rebase merging**: **untick**. [Certain] Branching doc section 1 says squash. Rebase-merging is the usual way `develop` and `main` drift apart.
4. **Always suggest updating pull request branches**: tick.
5. **Allow auto-merge**: leave unticked.
6. **Automatically delete head branches**: **tick**. Branching doc section 1: "Delete the branch after merge." It only deletes the branch a PR came from; `develop` and `main` are protected by section 4.

### Which merge button to press (the lesson that matters)
- `feature/*` → `develop`: **Squash and merge, always.** One PR becomes one commit on `develop`. Section 4 enforces this: the `develop` ruleset allows squash only, so the other buttons don't appear.
- `develop` → `main` (end of a phase) and `hotfix/*` → `main`: **Create a merge commit, always.** The `main` ruleset allows merge only. [Likely] Squashing a long-lived branch into another puts a new commit on the target that the source doesn't have, so the next phase-end PR shows old changes again and the two branches diverge.
- **No back-merge `main` → `develop`.** A squash-only `develop` rejects it. Without it, `develop` is just one merge commit behind `main`, which is harmless. After a hotfix, cherry-pick it onto a `feature/*` branch and squash it into `develop`.

[Certain] Why PR 6 landed as two commits (the branch commit plus a merge commit): the button used was "Create a merge commit" and nothing forbade it. GitHub has no "one commit per PR" rule; squash-only on the target is the way to get it.

> **Doc conflict (flagged, not edited):** branching doc section 1 says "Squash merge" with no exception, and section 5 step 4 says "Merge `main` back into `develop` if a hotfix landed". Squash-only `develop` rules out that back-merge. Proposed edit: squash `feature/*` into `develop`; merge `develop` into `main` with a merge commit; replace step 4 with "cherry-pick a hotfix onto a feature branch".

---

## 4. Branch rulesets: one for `develop`, one for `main` (now)

Two rulesets, because the merge methods differ. Everything else is identical.

**Settings** → **Rules** → **Rulesets** → **New ruleset** → **New branch ruleset**.

| | `protect-develop` | `protect-main` |
|---|---|---|
| Target branch (Include by pattern) | `develop` | `main` |
| Allowed merge methods (inside "Require a pull request") | **Squash only** | **Merge only** |

Common settings for both:
1. **Enforcement status**: **Active**. **Bypass list**: empty.
2. **Branch rules**, tick exactly these:
   - Restrict creations: unticked. Restrict updates: unticked.
   - **Restrict deletions**: tick.
   - **Require linear history**: **LEAVE UNTICKED.** [Certain, learned on the sister project LegacyLens] Ticked, GitHub offers only squash, so `main` can never receive a merge commit from `develop`.
   - **Require a pull request before merging**: tick; inside it:
     - Required approvals: **1** once Mrunmayee is a collaborator; **0** until then, because you can't approve your own PR. If she is away and a PR is blocked, the escape hatch in `docs/plans/branching-and-build-sequence.md` rule 6 applies (a team agreement, not something the ruleset allows), so set approvals to `0` temporarily and set it back.
     - **Dismiss stale pull request approvals when new commits are pushed**: tick.
     - **Require review from Code Owners**: tick **only after `CODEOWNERS` exists** (section 10).
     - **Require conversation resolution before merging**: tick.
     - **Allowed merge methods**: as in the table. Untick the others.
   - **Require status checks to pass**: unticked for now (section 11).
   - **Block force pushes**: tick. Branching doc section 1: "Never force-push `develop` or `main`."
3. **Create**.

**Converting the existing ruleset:** edit `protect-main-develop`, remove `main` from its targets, rename it `protect-develop`, set allowed methods to squash only; then create `protect-main` as above (or duplicate it, change the target to `main`, and allow merge only).

Check: **Rules** → **Rulesets** shows both as *Active*. Open a test PR into `develop`: only **Squash and merge** should appear. Open a `develop` → `main` PR: only **Create a merge commit**. Don't also add old-style rules under **Settings** → **Branches**.

**One commit per PR branch** (as opposed to one commit on `develop`) is not something GitHub enforces. If you want it anyway, add a `single-commit` job to `ci.yml` that fails when a PR has more than one commit, and add it to the required checks. [Likely] It isn't needed, because squash already gives `develop` one commit per PR.

---

## 5. Tag ruleset for `v*` (now)

**Use "New tag ruleset", not "New branch ruleset".** [Certain, learned on LegacyLens] A branch ruleset with pattern `v*` matches branches named `v…`, shows "Applies to 0 targets" and protects nothing. The right page has a **Target tags** heading and the saved pattern reads `refs/tags/v*`. (A correct tag ruleset also shows 0 targets until the first `v*` tag exists.)

**Settings** → **Rules** → **Rulesets** → **New ruleset** → **New tag ruleset**.

1. Name `protect-release-tags`. Enforcement **Active**. Bypass list empty.
2. **Target tags** → **Include by pattern** → `v*`.
3. Tick **Restrict updates**, **Restrict deletions**, **Block force pushes**. Leave **Restrict creations** unticked (a release means creating a tag; Mrunmayee does this at each phase end, `branching-and-build-sequence.md` rule 8).
4. **Create**.

A pushed `v0.1.0` can then never be moved or deleted. A bad release gets `v0.1.1`. Branching doc section 5: rollback is "redeploy the previous tag", which only works if tags are immutable.

---

## 6. Actions settings (now)

**Settings** → **Actions** → **General**.

1. **Actions permissions**: **Allow all actions and reusable workflows**.
2. **Fork pull request workflows from outside collaborators**: **Require approval for all external contributors**. [Certain] On a public repo this stops a stranger's PR from running your workflows.
3. **Workflow permissions**: **Read repository contents and packages permissions**. [Likely] Image-pushing jobs request `packages: write` themselves, per job.
4. **Allow GitHub Actions to create and approve pull requests**: unticked.
5. **Save** each block.

**Do not create a personal access token for images.** [Likely] `GITHUB_TOKEN` is enough to push to ghcr.io from the same repo. Whether the build uses ghcr.io is Aditya's choice when he writes `staging.yml`; see [render-setup.md](render-setup.md) part 2.

---

## 7. Security settings (now, mostly done)

**Settings** → **Advanced Security** (or **Code security**).

1. **Dependency graph**: Enabled.
2. **Dependabot alerts**: Enable.
3. **Dependabot security updates** and **version updates**: leave **off** [Likely]; they open PRs outside the `feature/*` flow. The `dependency-audit` CI job covers it.
4. **Secret scanning** and **Push protection**: [Certain] already **enabled**. Leave them. detect-secrets runs in pre-commit and CI as well.
5. **Private vulnerability reporting**: enable.
6. **CodeQL**: optional. Skip to keep CI lean.

---

## 8. Create the `staging` environment (now, empty)

**Settings** → **Environments** → **New environment**.
1. Name `staging` → **Configure environment**.
2. **Deployment branches and tags** → **Selected branches and tags** → **Add deployment branch or tag rule** → Branch → `develop`.
3. No required reviewers (staging deploys on every merge to `develop`, branching doc section 5 step 2).
4. **Save protection rules**. Leave secrets empty for now.

## 9. Create the `production` environment (now, empty)

1. **New environment** → name `production` → **Configure environment**.
2. **Required reviewers** → tick → add **Aditya** (`shindeaditya07`). [Certain] This is `branching-and-build-sequence.md` rule 8: Mrunmayee merges and tags, **Aditya approves the deploy**, so each tag has two sign-offs. A person who triggered the workflow can't approve their own deployment only if you also tick **Prevent self-review**; [Likely] tick it, because Mrunmayee will be the one pushing tags.
3. **Deployment branches and tags** → **Selected branches and tags** → add tag rule `v*`.
4. **Save protection rules**. Leave secrets empty for now.

[Certain] Environment protection rules (required reviewers) work on public repos on the Free plan; they don't on private ones.

---

## 10. `CODEOWNERS` (with the setup PR)

`docs/plans/split-overview.md` section 3 requires a `CODEOWNERS` file; it is part of the H0b setup PR that Aditya writes, not something to type in the GitHub UI. Create `.github/CODEOWNERS` from the ownership map in that section: Mrunmayee's directories (`services/api/{rules,compose,ranking,integrations,storage,auth}/`, `alembic/`, `prompts/`, `docs/adr/`, `docs/runbook.md`, `main.py`, `settings.py`) and Aditya's (`apps/web/`, `services/api/{closet,comfort,gaps}/`, `.github/`, Dockerfiles, `Makefile`, `scripts/copy_check.py`, `evals/datasets/`).
- `rules_table.yaml` is "Mrunmayee edits, Aditya approves": list **Aditya** as its owner.
- `.github/workflows/` is written by Aditya, but Mrunmayee reviews every PR touching it: list **both** as owners.
- [Guessing] I can't write the file with real names because her GitHub username isn't recorded anywhere yet.

When the file is merged, go back to section 4 and tick **Require review from Code Owners**.

---

## 11. Add required status checks (after each CI job has run once)

**[Certain] Required checks can only be added after CI has run**; GitHub's search box offers only check names it has seen recently. There are no workflows yet.

Job names are in `build-plan.md` "CI/CD Pipeline Detail" (lint, tests, `brd-check`, `copy-check`, `eval-smoke`, type check, container build, and so on). [Guessing] The names GitHub shows are each job's `name:` field, falling back to its key, so **use exactly what GitHub's search box shows** and tell Claude.

Add them as each job first appears on a PR (branching doc section 2 lists which branch brings what):

| When this merges | Add |
|---|---|
| `feature/p1-foundation` (repo scaffold, data contract, BRD lock, copy check, DB schema) | lint (backend and frontend), tests, secret scan, `brd-check`, `copy-check`, container build [Likely: only those that have run] |
| `feature/p1-weather-rules` | `eval-smoke` |
| `feature/p1-closet-today` | the API-types check (`make check-types`) |

Steps:
1. **Settings** → **Rules** → **Rulesets** → `protect-develop` and `protect-main` → edit each.
2. Tick **Require status checks to pass**.
3. **Require branches to be up to date before merging**: leave unticked (extra CI run on every PR; two people with small PRs, see build sequence rule 4).
4. **Add checks** → search and add each.
5. **Save changes**.

[Likely] `brd-check` is the most important one: it enforces the SHA-256 lock on the BRD PDF (`.brd_lock`), which AGENTS.md says no feature branch may change. Add it the day it exists.

`make eval MAX_COST_INR=...` is a **local** validation, never a CI check. CI makes no live network or model calls (AGENTS.md conventions).

---

## 12. Secrets and variables (during the Render guide)

Environment-level, in **Settings** → **Environments** → `staging` / `production` → **Add environment secret** / **variable**.

| Environment | Kind | Name | Value | Holder |
|---|---|---|---|---|
| staging | Secret | `RENDER_STAGING_API_DEPLOY_HOOK` | `https://api.render.com/deploy/srv-…?key=…` | Mrunmayee copies it from her Render account |
| staging | Variable | `STAGING_API_URL` | e.g. `https://fitcheck-api-staging.onrender.com`, no trailing slash | Mrunmayee |
| production | Secret | `RENDER_PRODUCTION_API_DEPLOY_HOOK` | same form | Mrunmayee |
| production | Variable | `PRODUCTION_API_URL` | no trailing slash | Mrunmayee |

[Certain] Per `docs/plans/split-overview.md` section 3, **Mrunmayee holds the Render account and the GitHub Actions secrets that reference it; Aditya never needs the values in plain text.** That has a consequence: secrets live in an environment, and only a repo admin can add them. Mrunmayee has Write access (section 2), which **cannot** create environment secrets. [Likely] So Aditya, as admin, types them in during the pairing session while she reads them out from her Render screen, or he temporarily makes her an Admin for that session. Pick one and say so in the PR; don't paste a hook into chat.
Staging and production hooks are separate services' hooks, so a mistake in one can't redeploy the other.
The workflows are written by Aditya; the secret names above must match what he writes.

---

## 13. Things you do **not** create in GitHub

- **[Certain] Any model API key.** `MODEL_API_KEY` lives in a local `.env` (only if you run a live eval) and in Render's environment variables. CI uses `FakeModelClient` (AGENTS.md: CI makes zero live calls; branching doc section 3).
- **[Certain]** `DATABASE_URL`, `SECRET_KEY`, `USER_EMAIL`, `USER_PASSWORD_HASH`, `ADMIN_TOKEN_HASH`, `STORAGE_*`: Render only. CI sets throwaway values inline or uses service containers.
- A personal access token for ghcr.io.
- Repository-level secrets in general; use environments.
- Webhooks, GitHub Pages, deploy keys: nothing in the plan needs them.

> **Doc conflict (flagged, not edited):** branching doc section 4 ends: "Secrets live in the hosting provider's secret store or GitHub Actions secrets", and build plan "Deployment Architecture" says the same. AGENTS.md says keys are server-side only, and the model key must never reach CI. This guide uses GitHub secrets **only** for Render deploy hooks. Proposed edit to section 4: "Application secrets live in the hosting provider's secret store. GitHub Actions environment secrets hold deploy hooks only."

---

## 14. Clean-up and failure emails

- Failure emails (each person): avatar → **Settings** → **Notifications** → **System** → **Actions** → tick **Email**, **Only notify for failed workflows**.
- After the first `main` → `develop` or `develop` → `main` PR, check the Code tab: compare `main...develop` must show 0 behind in both directions after a back-merge.

## Verify it yourself (30 seconds, after any rule change)

Ask Claude to re-read the settings through the API, or check by eye:
- `protect-develop` (squash only) and `protect-main` (merge only): deletion block, force-push block, pull request. **No linear history.**
- `protect-release-tags`: type **tag**, pattern `refs/tags/v*`.
- Settings → General: merge commit **on**, squash **on**, rebase **off**, auto-delete **on**.
- A `develop` → `main` PR must show **Create a merge commit** on its button, not squash.

## Final check

- **Rules** → **Rulesets**: two Active.
- **Environments**: `staging` (branch `develop`) and `production` (tag `v*`, required reviewer Aditya).
- **Branches**: `main` and `develop` show a shield; default is `develop`.
- Mrunmayee appears under **Collaborators** with **Write**.
