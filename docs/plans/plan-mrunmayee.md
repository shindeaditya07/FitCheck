# FitCheck: Plan for Mrunmayee (frontend, UX, content and datasets)

**Version:** 1.0 (2026-12-08)
**Status:** Proposal, written without knowing Mrunmayee's skills. The assumption and an alternative split are in `split-overview.md`; tell Aditya early if parts of this don't fit.
**Companion:** `plan-aditya.md`. Branch and deliverable IDs come from `build-plan.md` and `branching-and-environments.md`.

**You own:** `apps/web/` (except generated `src/api/`), `scripts/copy_check.py`, and the authored datasets under `evals/datasets/`. You review all of Aditya's PRs as the consumer of his API.

**Start by reading, in this order:** `AGENTS.md`, `docs/claude-project-context.md` (the six principles), `docs/spec.md` sections 7, 9, 10, 14 and 18, `docs/data-contract.md`, `docs/reference-closets.md`. Then your branch in `branching-and-environments.md`.

---

## Step 0: Gate 0

Join the decision session on Phase 1 blockers. Your input matters most on OQ-19 (what the 10 s target measures), OQ-26 (the four time windows) and OQ-04 to 06 (item form fields and the one-piece slot). Wait for the OpenAPI v0 from Aditya before building screens; you can do the first two items below without it.

## Phase 1

| Order | Branch | Deliverables | Reviewer | Validation |
|---|---|---|---|---|
| 1 | `feature/p1-web-foundation` | 1.1 web half: Vite + React + TypeScript strict, ESLint, Prettier, Vitest with axe-core at 375 px, TanStack Query, `src/copy/`, `src/api/` wiring for `openapi-typescript`, mock handlers (MSW) from the OpenAPI examples, Dockerfile for `web` | Aditya | `npm test && npm run build && make lint` |
| 2 | `feature/p1-rules-cases` | `scripts/copy_check.py` with the word list from AGENTS.md and its tests (`make copy-check`); `evals/datasets/rules_cases.jsonl` with 150+ cases including every threshold edge, in the format of `reference-closets.md` section 3.1 | Aditya (reads every ELIG rule against your cases) | `make copy-check`; Aditya runs the engine against the cases |
| 3 | `feature/p1-closet-today-ui` | 1.7 screens: Today (occasion, window, top 3 outfits, templated reasons, "why not" drawer, "I'm wearing this"), Closet list, ItemNew with `ItemForm` (all fields, edit, delete, one-piece handling), city search in Setup. Components: `OutfitCard`, `ExplainDrawer`, `ItemForm`. Built on mocks until `-api` merges | Aditya | `npm test`, `make check-types`, 375 px walkthrough |
| 4 | `feature/p1-login-ui` | Login page, CSRF header handling in the API client, session-expired flow | Aditya | `npm test` |
| gate | 1.9 | Write the 30-item test protocol: how to log time per item, where people stop, what to ask afterwards. Observe the test with Aditya | | |

Notes:
- **`rules_cases.jsonl` is on the critical path** (H1). Write it in tranches by rule (ELIG-01 to 03 first) so Aditya can start the engine. Write from `spec.md` section 9, not from his code; the point is an independent reading. If a rule is ambiguous, add a row to `open-questions.md` instead of guessing.
- Keep all strings in `src/copy/`. No gendered words, no wearer-based labels (NFR-06). One-piece garments are a first-class option in the item form, not an edge case.
- Never hand-write API types. If a type is wrong or missing, raise a `contract` PR with Aditya.
- Use only the reference closets and fixtures; never real user photos or data in the repo.
- Every state needs designing: loading, forecast `last_success` banner with timestamp, "weather unavailable", empty outfit list with the reasons shown (NFR-04, NFR-05).

## Phase 2

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 5 | `feature/p2-comfort-feedback-ui` | 2.1 Setup flow (three questions), 2.3 `FeedbackPrompt` on next open (`too_cold`/`just_right`/`too_warm`, `liked`/`disliked`) and the Feedback page | Aditya |
| 6 | `feature/p2-style-seed` | 2.2 the style seed: 40 flat-lay garment cards (no people), attribute-tagged, balanced across all subcategories, selection of 5 to 10. Pending OQ-09 on sourcing | Aditya |
| 7 | `feature/p2-style-metrics-ui` | 2.5 Metrics page: items, just-right rate with interval, liked rate, weekly streak, offset history | Aditya |

The seed gallery metadata must pass `make copy-check`. Check the balance table before opening the PR: every subcategory in `data-contract.md` represented.

## Phase 3

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 8 | `feature/p3-ranking-corpus` | `bad_rankings.jsonl` (40+) and `good_rankings.jsonl` (20+) covering R1 to R7, one failure mode per bad case, written before Aditya writes the prompt (H5) | Aditya |
| 9 | `feature/p3-photos-ui` | 3.5 `ItemPhoto` page and `TagConfirm`: upload, draft with suggestions, per-field confirm or correct, no save without every field handled. Camera and HEIC handling on a real phone. Half of the photo labelling for `make eval-tags` (`reference-closets.md` section 3.4; Aditya does the other half, each checks 10%) | Aditya |
| 10 | `feature/p3-gaps-hardening-ui` | 3.6 Gaps page (grouped, templated reasons). 3.7 injection fixtures: item named with instructions; T-shirt photo printed with instructions. README sections for running the app and eval results | Aditya |

Wait for OQ-01 and OQ-02 before building photo screens that show real photos.

## Your handoffs

| Handoff | You give | You get |
|---|---|---|
| H0 | Input on UX-affecting decisions | OpenAPI v0, example responses |
| H1 | `rules_cases.jsonl` | Questions on ambiguous rules |
| H2 | | Real endpoints to replace mocks |
| H3 | Screens ready for deploy | Bug reports |
| H4 | 30-item test protocol | URL and login |
| H5 | Bad and good rankings | Questions about failure modes |
| H6 | `TagConfirm` and photo screens | Draft and confirm endpoints |

## What to check when you review Aditya's PRs

- Is the API usable from the UI: response shapes, error types (`ProviderUnavailable`, `OverBudget` and so on) mapped to states a screen can show, example responses present.
- No gendered wording in any string, enum label or prompt text.
- Explanations are understandable to a non-technical person (NFR-05).
- Any new field has an obvious place in the UI, or a reason it has none.
- Types regenerated: `make check-types` green.

## Risks on your side

- Writing 150+ rules cases is slow. If it is eating the weekend, ship ELIG-01 to 03 first and agree with Aditya which tranche blocks which engine step.
- A mock that drifts from the real API. Derive handlers from the OpenAPI examples, not from guesses, and walk the real stack once per `-api`/`-ui` pair.
- If this plan doesn't match your skills, say so now: Aditya has an alternative split in `split-overview.md`.
