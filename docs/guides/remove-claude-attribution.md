# FitCheck: keeping Claude out of the contributor list

Repo: <https://github.com/shindeaditya07/FitCheck>
Written 2026-12-17. Adapted from the Code2Context guide you attached. Audit run against FitCheck through the GitHub API today.

Confidence tags: **[Certain]** = observed today. **[Likely]** = strong inference. **[Guessing]** = unverified.

---

## 0. Audit result

- **[Certain] There is nothing to rewrite in FitCheck's history.** The six commits on `main` are all authored by `Aditya Shinde`. None has a `Co-Authored-By` or `Claude-Session` line. The contributors API lists only `shindeaditya07` (6). No tags exist.
- **[Certain] The squash message setting is "commit messages only"**, so PR bodies are never copied into history.
- **[Certain] Claude credit exists only in PR bodies:** #1 (closed), #3 and #4 (open) contain the `claude-projects-attribution` comment and a `claude.ai/code` link. #2 does not.
- **[Likely] The risk is future commits.** In Code2Context the cause was the sandbox git identity (`Claude <noreply@anthropic.com>`) plus merge-commit merges that kept branch-side authors. FitCheck has not hit it because every PR so far was squashed (`develop` doesn't exist yet). Block it before the first code PR.

So the work is prevention (sections 1 to 4) and tidying PR bodies (section 5). No force-push, no ruleset change, no tool install.

## 1. Set the identity (do first, 2 minutes)

On your machine (PowerShell), in the repo, so every local commit is yours:
```powershell
cd C:\Aditya_Personal\Portfolio\FitCheck
```
```powershell
git config user.name "Aditya Shinde"
```
```powershell
git config user.email "103358278+shindeaditya07@users.noreply.github.com"
```
Check:
```powershell
git config --get user.email
```
[Certain] This is your GitHub no-reply address (id 103358278). Commits that use it link to your profile and keep your real email private.

For commits made by Claude sessions, the identity comes from the **environment setup**, not your laptop: **Project settings** → the environment → setup script, add the same two `git config --global` lines. [Guessing] I can't open that screen from here; if the setup script field is missing, tell me what the settings page offers.

## 2. Merge rule (already in the guides, restate it)

- `feature/*` into `develop`: **Squash and merge** only. A squash re-authors the commit to the PR opener, so a stray Claude author disappears.
- Never use "Create a merge commit" for a feature PR. Merge commits are for `develop` into `main` and `main` into `develop` only (github-settings.md section 3).
- If a `develop` to `main` merge ever contains a Claude-authored commit, the author is preserved there. That is why the CI check in section 4 exists.

## 3. Pre-commit hook (add to `feature/p1-foundation`)

`AGENTS.md` says tasks go through `make` and you are on Windows, so use a small Python script, not bash. Add `scripts/check_commit_msg.py`:
```python
import re
import sys

PATTERN = re.compile(
    r"^(co-authored-by:.*(claude|anthropic)|claude-session:)|generated with .?claude",
    re.IGNORECASE | re.MULTILINE,
)

message = open(sys.argv[1], encoding="utf-8").read()
if PATTERN.search(message):
    sys.exit("Commit message contains AI attribution. Remove it.")
```
And in `.pre-commit-config.yaml`:
```yaml
  - repo: local
    hooks:
      - id: no-ai-attribution
        name: no AI attribution in commit messages
        entry: uv run python scripts/check_commit_msg.py
        language: system
        stages: [commit-msg]
```
Then install the commit-msg stage once:
```powershell
uv run pre-commit install --hook-type commit-msg
```
[Likely] This belongs in the setup PR you already own (pre-commit config is Aditya's lane, `docs/plans/split-overview.md` section 3).

## 4. CI check (add to `ci.yml`)

One job, `no-ai-attribution`, that fails a PR when any commit in it has an author or committer email ending `anthropic.com`, or when the PR body contains `Co-Authored-By`, `Claude-Session` or `Generated with`. Add it to the required checks (github-settings.md section 11) once it has run. [Likely] This catches agents that skip hooks. Don't add the PR-body test if you want to keep the project's "Requested by" line; see section 5.

## 5. PR bodies

- **#3 and #4 (open):** to clean them, replace the body with the same text minus the first two lines (the attribution comment and the "Requested by" line). Ask me and I'll edit them through the API; it is reversible and touches no history.
- **#1 (closed):** cosmetic only; edit or leave.
- **Future PRs:** the project tooling adds those two lines by default. Say "leave out the Requested by line" in this thread, or add a standing instruction in **Project settings**, and I'll omit them. [Certain] The tooling supports this; it doesn't change authorship either way.

## 6. Standing instruction

Add one line to **Project settings** → instructions (yours to edit): *No Claude trailers, footers or attribution in commits or PRs. Commit as Aditya Shinde.* [Likely] I also suggest the same line in `AGENTS.md` under Conventions, so any agent reading the repo sees it. That's a doc edit for a PR; say the word.

## 7. Verify (any time)

```powershell
git log --all --format="%an <%ae>" | Sort-Object -Unique
```
```powershell
git log --all -i --grep="co-authored-by" --grep="claude-session" --grep="generated with" --oneline
```
Expected: only your name and email, and no lines from the second command. Contributors graph: Insights → Contributors (can lag up to a day).
