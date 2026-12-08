# FitCheck: Plan for Aditya (frontend, UX, decisions and test data)

**Version:** 1.1 (2026-12-08)
**Status:** Proposal. Aditya has frontend experience and takes the app; Mrunmayee takes backend and AI/ML (`split-overview.md`).
**Companion:** `plan-mrunmayee.md`. Branch and deliverable IDs come from `build-plan.md` and `branching-and-environments.md`.

**You own:** `apps/web/` (except generated `src/api/`), `scripts/copy_check.py`, authored datasets under `evals/datasets/`, and every decision in `open-questions.md`. You approve rule-threshold changes. You review all of Mrunmayee's PRs.

**Read first:** `AGENTS.md`, `docs/claude-project-context.md`, `docs/spec.md` sections 7, 9, 10, 14, 18, `docs/data-contract.md`, `docs/reference-closets.md`.

---

## Step 0: Gate 0

Run the decision session on the Phase 1 blockers (`split-overview.md` section 8): OQ-03 to 08, 16, 17, 19, 22, 23, 26. Accept defaults or change them, set Status to `Decided (date)` and update the doc holding the default. Review the OpenAPI v0 as the consumer. Settle who holds the Render and storage accounts.

## Phase 1

| Order | Branch | Deliverables | Reviewer | Validation |
|---|---|---|---|---|
| 1 | `feature/p1-web-foundation` | 1.1 web half: Vite + React + TypeScript strict, ESLint, Prettier, Vitest with axe-core at 375 px, TanStack Query, `src/copy/`, `openapi-typescript` wiring, MSW mock handlers from the OpenAPI examples, Dockerfile for `web` | Mrunmayee | `npm test && npm run build && make lint` |
| 2 | `feature/p1-rules-cases` | `scripts/copy_check.py` with the AGENTS.md word list and tests; `evals/datasets/rules_cases.jsonl`, 150+ cases including every threshold edge, in the `reference-closets.md` section 3.1 format | Mrunmayee (runs the engine against it) | `make copy-check` |
| 3 | `feature/p1-closet-today-ui` | 1.7 screens: Today (occasion, window, top 3, templated reasons, "why not" drawer, "I'm wearing this"), Closet, ItemNew with `ItemForm` (all fields, edit, delete, one-piece), city search in Setup. Components `OutfitCard`, `ExplainDrawer`, `ItemForm`. On mocks until `-api` merges | Mrunmayee | `npm test`, `make check-types`, 375 px walkthrough |
| 4 | `feature/p1-login-ui` | Login page, CSRF handling in the API client, session-expired flow | Mrunmayee | `npm test` |
| gate | 1.9 | Write the 30-item test protocol and run it with the user: time per item, drop-off point, follow-up questions | | 30 items in two weeks |

Notes:
- **`rules_cases.jsonl` is on the critical path** (H1). Write it in tranches by rule (ELIG-01 to 03 first) from `spec.md` section 9, not from her code, so it is an independent reading. Ambiguity goes in `open-questions.md` as a row.
- All strings in `src/copy/`; no gendered words or wearer-based labels (NFR-06). One-piece garments are first-class in the item form.
- Never hand-write API types; raise a `contract` PR with Mrunmayee instead.
- Design every state: loading, `last_success` banner with timestamp, "weather unavailable", empty outfit list with reasons (NFR-04, NFR-05).
- Reference closets and fixtures only; never real photos or data in the repo.

## Phase 2

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 5 | `feature/p2-comfort-feedback-ui` | 2.1 Setup flow (three questions), 2.3 `FeedbackPrompt` on next open, Feedback page | Mrunmayee |
| 6 | `feature/p2-style-seed` | 2.2 40 flat-lay garment cards (no people), attribute-tagged, balanced across every subcategory, selection of 5 to 10; pending OQ-09 on sourcing | Mrunmayee (checks balance and metadata format) |
| 7 | `feature/p2-style-metrics-ui` | 2.5 Metrics page: items, just-right rate with interval, liked rate, weekly streak, offset history | Mrunmayee |

Seed metadata must pass `make copy-check`.

## Phase 3

| Order | Branch | Deliverables | Reviewer |
|---|---|---|---|
| 8 | `feature/p3-ranking-corpus` | `bad_rankings.jsonl` (40+) and `good_rankings.jsonl` (20+) covering R1 to R7, one failure mode per bad case, written before the prompt (H5). Reason-faithfulness labelling for 3.3 | Mrunmayee |
| 9 | `feature/p3-photos-ui` | 3.5 `ItemPhoto` and `TagConfirm`: upload, draft with suggestions, per-field confirm or correct, no save until every field is handled; camera and HEIC on a real phone. Photo labels for `make eval-tags` (`reference-closets.md` section 3.4), Mrunmayee cross-checks 10% | Mrunmayee |
| 10 | `feature/p3-gaps-hardening-ui` | 3.6 Gaps page; 3.7 injection fixtures (item named with instructions; T-shirt photo printed with instructions); README run instructions and eval results table | Mrunmayee |

Wait for OQ-01 and OQ-02 before building screens that show real photos.

## Your handoffs

| Handoff | You give | You get |
|---|---|---|
| H0 | Decisions | OpenAPI v0, models |
| H1 | `rules_cases.jsonl` | Questions on ambiguous rules |
| H2 | | Real endpoints to replace mocks |
| H3 | Screens ready for deploy | Bug reports |
| H4 | 30-item test protocol and results | URL and login |
| H5 | Bad and good rankings | Questions about failure modes |
| H6 | `TagConfirm` and photo screens | Draft and confirm endpoints |

## What to check when you review Mrunmayee's PRs

- Request and response shapes match `data-contract.md`; examples present for every response.
- Errors are typed and mappable to a screen state.
- No personal content in logs; no coordinates stored or logged; no public or presigned photo URLs.
- Rules and prompts cite IDs; thresholds only in `rules_table.yaml`.
- `make check-types` green after any API change; tests tagged with `req(...)`.

## Risks on your side

- You are the owner of the decision session; if it slips, tell Mrunmayee which OQs are open and which defaults are safe to build on.
- 150+ rules cases and the 60+ rankings are slow to write. Ship in tranches and agree with her which tranche unblocks which engine step.
- Mocks that drift from the real API: derive from OpenAPI examples and walk the real stack once per `-api`/`-ui` pair.
