# FitCheck: model API key and local machine setup

Written 2026-12-17; updated the same day to match the repo (develop exists, plans under `docs/plans/`, guides under `docs/guides/`). Sources: `docs/integration-contracts.md` (sections 4 and 5), `docs/branching-and-environments.md` (section 4), `docs/open-questions.md` (OQ-02, OQ-12, OQ-22, OQ-27), `AGENTS.md`, `docs/build-plan.md`, `docs/plans/split-overview.md`. Related: [github-settings.md](github-settings.md), [render-setup.md](render-setup.md).

Confidence tags: **[Certain]** = stated in a project doc or checked today. **[Likely]** = strong inference. **[Guessing]** = check before relying on it.

---

## Read this first

- **[Certain] The provider is not chosen, so this guide does not pick one.** OQ-12 is open and the choice goes in `docs/adr/0002-model-provider.md`. I did not look up any provider's prices, model IDs or terms; those change, and the reference project's Gemini guide would be wrong to copy. Section 2 gives the test a provider must pass; section 3 says what to record.
- **[Certain] The key belongs to Mrunmayee.** `docs/plans/split-overview.md` decision 5: production runs on her Render account and **her** model API keys, and she holds the daily budget (`LLM_DAILY_BUDGET_INR`). Aditya never needs the key in plain text. The things you must not forget:
  - Her key is billed for every call the app makes, including any friend who logs in.
  - She, not Aditya, is the person who can technically read the database and the photo bucket. OQ-02 and BRD contradiction C10 must record this, and the user must be told plainly (branching doc section 3: the user's real data exists only in production).
- **[Certain] You need a key later than you think.** Phase 1 and Phase 2 use no model at all: the rules engine runs first, and `FakeModelClient` replays recorded outputs. The first real call is Phase 3 (3.1 model client). Do not create a key before then unless you want to try the adapter early.
- **[Certain] No key ever goes in GitHub, in chat, in an image or in the browser bundle** (AGENTS.md; branching doc section 4). Keys live in a local `.env` (gitignored) and in Render's environment variables.
- **[Certain] Weather needs no key.** Open-Meteo's free tier works without one (`OPEN_METEO_API_KEY` stays empty). It is non-commercial only; Phase 4 affiliate links change that (OQ-15).

---

## 1. Who needs what, and when

| Phase | Aditya (product slice, repo setup) | Mrunmayee (platform, Render, key) |
|---|---|---|
| Now | GitHub settings, local tools (section 5). No key | Render account (render-setup.md part 1). No key |
| 1.1 to 3.x (local) | Local stack with the fake client | **Nothing deployed yet** (one release, OQ-03) |
| Final stage (1.8, after Phase 3) | Same | Render staging and production, `MODEL_PROVIDER` set to match the Phase 3 decision |
| 3.1 | Review only | Create the provider key, ADR 0002, set `MODEL_API_KEY` and budget on Render and locally |
| 3.3 `make eval` | Authors the datasets | Runs the live eval with `MAX_COST_INR` set |
| 3.5 `make eval-tags` | Authors the labelled photo set | Runs it |

[Guessing] Whether Aditya ever runs a live eval locally is undecided. If he does, he needs his own key (or a separate low-budget key from hers); never share one key over chat.

---

## 2. What a provider must satisfy (OQ-12 and `integration-contracts.md` sections 4 and 5)

Tick every row before ADR 0002 is written:

| Requirement | Why | Source |
|---|---|---|
| API terms say inputs and outputs are **not used for training** and say how long they are retained | Closet photos and style data are sent out; NFR-01 says photos are visible only to the user | OQ-12 |
| **Image input** and **JSON-schema (structured) output** on the model used for tagging | `tag_photo` returns a schema-validated draft | integration-contracts section 4 |
| **JSON-schema output** for the ranking model; this can be a cheaper text model | `rank` returns `{ranking: [{outfit_id, reason}]}`, validated by R1 to R7 | section 5 |
| Latency: ranking p95 within the 7 s model budget (6 s per attempt, 7 s total); tagging within 15 s | NFR-03 10 s recommendation target | sections 4 and 5 |
| Prices per 1M input and output tokens, in **INR**, per model | `*_PRICE_INR_PER_1M`; zero prices block live evals | branching doc section 4 |
| An API key you can name, restrict and revoke; per-key spend visible | Leak response and budget control | |

**[Certain] Free tiers often use your data to improve the provider's products.** Check this for any "free" key before sending a closet photo, even a test one. Use synthetic closets and your own non-sensitive photos until the terms are read.
**[Likely]** Use **two keys**: one for local/evals, one for Render, so revoking one doesn't break the other. A third for production if you want a separate spend line. Name them `fitcheck-local`, `fitcheck-staging`, `fitcheck-production` in the provider console and in the password manager.
**Exchange rate:** prices are usually in USD and the app wants INR. Convert on the day and put the date beside the number in `.env.example`. I have not looked up a rate; don't guess one.

---

## 3. Recording the decision

When Mrunmayee picks a provider, write `docs/adr/0002-model-provider.md` with:
- Provider, the tagging model ID, the ranking model ID (copy IDs from the provider's own pricing page that day).
- A link to the data-use and retention terms read, and the date read.
- Whether preview/beta models are used. [Likely] Prefer non-preview IDs for anything recorded in eval reports; recommendations record the model and prompt versions (spec).
- The INR prices, the exchange rate and the date.
- The structured-output approach, since `rank` and `tag_photo` both need schema-valid JSON.
Then update `docs/open-questions.md` OQ-12 to `Decided (date)`.

[Likely] Photo tagging (`VISION_MODEL`) and ranking (`RANK_MODEL`) are separate settings, so one provider can still use two models.

---

## 4. Where each variable goes

Names are from branching doc section 4. **Confirm against `.env.example` once it exists**; if it differs, follow it.

| Variable | Local `.env` | Render (staging / production) | GitHub |
|---|---|---|---|
| `MODEL_PROVIDER` | the fake client until 3.1 merges | same, then the adapter name from ADR 0002 | **never** |
| `MODEL_API_KEY` | `fitcheck-local` key, only if you run live evals | staging / production key | **never** |
| `RANK_MODEL`, `VISION_MODEL` | IDs from ADR 0002 | same | n/a |
| `*_PRICE_INR_PER_1M` | filled in | filled in | n/a |
| `LLM_DAILY_BUDGET_INR` | low | **low on staging, deliberately set on production** | n/a |
| `RANK_TIMEOUT_SECONDS` | default 6 | default 6 | n/a |
| `OPEN_METEO_*` | URLs; key empty | same | n/a |
| `STORAGE_*` | MinIO values from compose | Phase 3 only, see render-setup.md part 5 | **never** |
| `SECRET_KEY` | generate locally | **different per environment** | **never** |
| `USER_EMAIL`, `USER_PASSWORD_HASH` | yours, local test user | the real user's, set only on production | **never** |
| `ADMIN_TOKEN_HASH` | local | each environment | **never** |

[Certain] Application code never reads a provider-specific variable such as a vendor's own key name; the adapter maps `MODEL_API_KEY` to whatever the SDK wants (AGENTS.md: outbound calls only from `services/api/integrations/`). **Don't also set the vendor's own key variable in your shell**, in case an SDK silently prefers it.

**`USER_PASSWORD_HASH`:** generate with `make user-hash` (asks for a password, prints an `$argon2id$…` line). In a local `.env` wrap it in single quotes so Docker Compose doesn't treat `$` as a variable; on Render paste it with no quotes. [Likely: this is the same trap as the reference project; check `.env.example`.]

---

## 5. Local machine (Windows, PowerShell)

Everything below is for **Aditya's Windows machine**. [Guessing] Mrunmayee's OS isn't recorded; if she uses macOS or Linux the same tools install with her package manager. Run each command on its own and wait. [Certain] AGENTS.md: Python via `uv` only, **never Conda or bare pip**.

### 5a. Install the tools (once)
```powershell
winget install --id Git.Git -e
```
```powershell
winget install --id astral-sh.uv -e
```
```powershell
winget install --id OpenJS.NodeJS.LTS -e
```
```powershell
winget install --id Docker.DockerDesktop -e
```
Close and reopen PowerShell, then check:
```powershell
git --version; uv --version; node --version; docker --version
```
[Likely] Docker Desktop needs WSL 2 and a restart the first time. [Certain] `docker-compose.yml` has `db` (PostgreSQL), `minio`, `api` and `web` (build plan 1.1), so Docker is needed to run the stack, not to write code.

`make` isn't installed on Windows by default and AGENTS.md says every task is a Makefile target. [Guessing] `winget install --id GnuWin32.Make -e` provides it; run `make --version` after. If it doesn't work, tell Claude; the build plan's risk register falls back to WSL2.

### 5b. Git settings (once)
`.gitattributes` forces LF (build plan 1.1), so tell Git not to convert:
```powershell
git config --global core.longpaths true
```
```powershell
git config --global core.autocrlf false
```

### 5c. Clone and set up the repo
```powershell
cd C:\Aditya_Personal\Portfolio
```
The repo is already at `C:\Aditya_Personal\Portfolio\FitCheck`. If a fresh clone is needed:
```powershell
git clone https://github.com/shindeaditya07/FitCheck.git
```
```powershell
cd FitCheck
```
```powershell
git checkout develop
```
(`develop` exists and is the default branch as of 2026-12-17, so `git pull` is enough once cloned.) When `pyproject.toml` and `uv.lock` exist (deliverable 1.1):
```powershell
uv sync
```
For the frontend, when `apps/web/package.json` exists:
```powershell
cd apps\web
```
```powershell
npm ci
```
```powershell
cd ..\..
```
[Certain] Both lock files are committed, so these install pinned versions.

### 5d. Your `.env`
When `.env.example` exists:
```powershell
Copy-Item .env.example .env
```
Fill only what the current phase needs. For now: `ENVIRONMENT=local`, the fake model provider, `MODEL_API_KEY` empty, `OPEN_METEO_API_KEY` empty. [Certain] `.env` is gitignored; check with `git status` that it never appears as a new file.

### 5e. Start the stack and the pre-commit hooks
```powershell
uv run pre-commit install
```
```powershell
make up
```
[Likely] Hooks per AGENTS.md and build plan 1.1: ruff, mypy, eslint, prettier, detect-secrets. detect-secrets is your last local defence before a key reaches a commit; GitHub push protection is the second.

### 5f. The commands you will use every day (AGENTS.md)
`make lint` and `make test` before every commit. `make eval-smoke` and `make brd-check` before every PR. `make copy-check` when you touch UI strings, labels, prompts or seed data. `make check-types` after any API change (run `make generate-types` first). `make eval MAX_COST_INR=...` only when a deliverable says so; it costs real money.

---

## 6. Leaked-key procedure

1. In the provider console, create a replacement key, set it on Render, redeploy, verify `/readyz`.
2. Disable the old key and check its usage for calls you didn't make.
3. If it ever reached a commit: GitHub's push protection should have blocked it; if it didn't, treat the key as public and don't rewrite history on `develop` or `main` (branching doc: never force-push); rotate and move on.

## What you need now

| Phase | You need |
|---|---|
| Now | Finish GitHub settings (Aditya: see github-settings.md "Status and to-do"), join the repo and create a Render account (Mrunmayee). No key |
| 1.1 to 3.x | Local tools (5a to 5e). No key |
| Final stage (1.8, after Phase 3) | Render staging and production, Postgres plan decision (render-setup.md). No model key |
| 3 entry | OQ-01, OQ-02 and OQ-12 answered, ADR 0002, provider key, INR prices, budget |
