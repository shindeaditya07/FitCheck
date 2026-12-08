# FitCheck: Project Context

**Version:** 1.0 (2026-12-08)
**Audience:** Claude (chat and Claude Code), and the developer
**Status:** Draft. Update the "Current status" section at the end of every phase.

---

## Description

FitCheck is a personal styling app. It tells one user what to wear today, using the weather at their chosen city, the clothes they actually own, their personal comfort level, and the occasion (office, casual, date, outdoor event). Later phases learn from feedback, explain each choice in one sentence, find gaps in the wardrobe, and (Phase 4) suggest purchases from an approved product feed.

FitCheck is built for any gender from day one. No flow, default, category, or line of copy assumes a gender (BRD section 7, Accessibility).

FitCheck is advisory. It never buys anything, never scrapes retailer sites, and never saves a closet item from a model guess alone.

## How it works (one paragraph)

A deterministic pipeline does everything code can decide: it fetches the forecast, applies the user's comfort offset, removes every item that breaks a weather or occasion rule from the rules table, and builds valid outfits from what is left. Only then (Phase 3) does a language model rank the surviving outfits against the user's style profile and write a one-sentence reason for each. The model sees only eligible outfits and its output is validated, so it can reorder and explain but can never bring back an excluded item (FR-07, FR-09). A vision model may suggest tags for a closet photo, but the user confirms or corrects every field before the item is saved (FR-06).

## v1 scope (Phases 1 to 3)

- One user, one default city. Every row still carries a `user_id` so more users can be added later.
- Four occasions only: office, casual, date, outdoor event (FR-03).
- Closet logging by manual form (Phase 1 to 2) and by photo with mandatory confirmation (Phase 3).
- Rules-first eligibility and composition; model ranking and explanations in Phase 3.
- Feedback loop and comfort-offset tuning; wardrobe gap analysis.
- Phase 4 (product suggestions from an approved feed) is designed for but not built in v1.

## Six principles that override convenience

1. **Rules before models.** FR-07 runs first. The model ranks only eligible outfits and cannot override a rule (FR-07, FR-09, BRD risk "unsafe weather choices").
2. **No silent guessing.** If the forecast fails, show the last successful forecast with its timestamp; never invent weather (NFR-04). If an item is missing an attribute a rule needs, the item is excluded with reason `missing_attribute`, not assumed.
3. **The user confirms model output.** No closet item is saved from a model guess alone (FR-06).
4. **Explain every exclusion.** Every recommendation can show its weather inputs and the rule that excluded each rejected item (NFR-05).
5. **Private by default.** Closet photos and profile data are visible only to the user; photos sit in a private bucket with no public URLs; location is stored only as the chosen city, never as a history (NFR-01).
6. **Gender-neutral by construction.** Categories describe garments (top, bottom, one-piece, outer layer, footwear), never wearers. A copy check in CI fails on gendered words in UI strings (NFR-06).

## Document map

| File | Read it when |
| --- | --- |
| `docs/FitCheck_Business_Requirements_Document.pdf` | Always the highest authority (locked by SHA-256 in `.brd_lock`). Any conflict: stop and flag it |
| `docs/spec.md` | You need to know what to build: scope, rules engine, ranking, API, NFRs |
| `docs/data-contract.md` | You are writing a model, a table, a payload or the rules table |
| `docs/integration-contracts.md` | You are calling Open-Meteo, the vision model, the language model or (Phase 4) a product feed |
| `docs/build-plan.md` | You need the phase, its numbered deliverables and its validation command |
| `docs/branching-and-environments.md` | Branches, environments, config, promotion |
| `docs/reference-closets.md` | You are working on evaluation, fixtures, personas, weather scenarios or ground truth |
| `docs/runbook.md` | Operating or debugging (written during Phase 3) |
| `docs/open-questions.md` | Something is ambiguous: append it here, do not guess |
| `AGENTS.md` | Before writing any code |

There is no `mcp-tool-contracts.md`. FitCheck has no agent tool loops: the model receives a fixed candidate list and returns a ranking, so there is nothing for a tool server to expose. `integration-contracts.md` replaces it (see `spec.md` section 4).

Per-feature docs (auth, photo storage, ranking prompts, evals) are written when each feature is built, not before.

## Working agreement for a coding session

1. Read `AGENTS.md`.
2. Find the current branch in `docs/branching-and-environments.md` and its deliverables in `docs/build-plan.md`.
3. Read only the spec and contract sections that deliverable cites.
4. Write the test first for every BRD requirement or eligibility rule the work touches; tag it with the ID (`FR-07`, `ELIG-03`, `NFR-01`).
5. Run `make lint`, `make test`, `make brd-check`, `make copy-check` and the phase's validation command. Report real output.
6. If something is unclear or contradictory, append it to `docs/open-questions.md` and ask.

## Current status

- Phase: 1 (not started)
- Branch: none yet
- Reference closets and weather scenarios: drafted, not labelled (`reference-closets.md`)
- Blocking decisions before Phase 1: `open-questions.md` items marked "Blocks Phase 1"

## Glossary

- **Apparent temperature:** the forecast's feels-like temperature (Open-Meteo `apparent_temperature`), in °C.
- **Comfort offset:** a personal correction in °C added to apparent temperature (FR-04, FR-10). Negative means the user runs cold.
- **Personal feels-like:** apparent temperature plus comfort offset. Comfort rules compare against this.
- **Band:** one of six personal feels-like ranges that set warmth limits and outer-layer requirements (`spec.md` section 9.2).
- **Eligibility rule:** one row of the rules table, with an ID such as `ELIG-03`. An item that fails a rule is excluded for that recommendation, with the rule ID recorded.
- **Outfit:** top plus bottom (or one one-piece), footwear, and an outer layer where required or chosen (FR-08).
- **Recommendation:** one request (city, time window, occasion) and the ranked outfits it produced, with its weather snapshot.
- **Style profile:** attribute weights built from the style seed (FR-11) and liked or disliked feedback (FR-10).
- **Gap:** a band and occasion for which no valid outfit can be built, with the missing category (FR-12).
- **Tag source:** `manual` or `model` for each closet item field (BRD section 8).
