# AGENTS.md: FitCheck

**Version:** 1.0 (2026-12-08)
**Read this before writing any code.** `CLAUDE.md` points here.

---

## Read order

1. `docs/claude-project-context.md`: what FitCheck is and the six principles.
2. `docs/branching-and-environments.md`: find your branch.
3. `docs/build-plan.md`: find your deliverables and the validation command.
4. Only the sections of `docs/spec.md`, `docs/data-contract.md` and `docs/integration-contracts.md` that your deliverable cites.
5. `docs/open-questions.md`: check nothing you are about to build is still undecided.

Authority, highest first: the BRD PDF (`docs/FitCheck_Business_Requirements_Document.pdf`), then `spec.md`, then `data-contract.md`, then the rest. If two conflict, stop and add a row to `docs/open-questions.md`.

## Non-negotiables

- **Rules before models.** The rules engine runs before any model. The model never receives an excluded item and cannot add one. Never "fix" an empty recommendation by relaxing a rule.
- **No item from a model guess.** A photo draft becomes an item only through `confirm`, with every field confirmed or corrected.
- **No silent weather.** Forecast failure shows the last successful forecast with its timestamp, or nothing. Never interpolate, default or invent values.
- **Every exclusion is recorded** with its rule ID and inputs. Every failed rule, not just the first.
- **Privacy:** no coordinates stored or logged; EXIF stripped before storage and before any model call; photos never get a public or presigned URL; no item names, photos, feedback or comfort answers in logs; the user's real data never leaves production.
- **Keys server-side only.** Nothing secret in the frontend bundle.
- **Gender-neutral by construction.** Categories name garments, never wearers. No defaults, ordering, filters or copy based on gender.
- **Rules thresholds live in `rules_table.yaml`**, never as literals in code. Changing one bumps `rules_version` and updates the rules cases.
- **The BRD is locked.** Never edit the PDF or `.brd_lock` in a feature branch.

## Commands

| Command | When |
|---|---|
| `make up` | Start the stack |
| `make lint` | Before every commit |
| `make test` | Before every commit |
| `make eval-smoke` | Before every PR (CI runs it too) |
| `make brd-check` | Before every PR |
| `make copy-check` | Before every PR that touches UI strings, labels, prompts or seed data |
| `make check-types` | After any API change (run `make generate-types` first) |
| `make eval MAX_COST_INR=...` | Only when the deliverable says so; costs real money |

Report real command output. Never claim a command passed without running it.

## Conventions

- Python 3.12 with `uv` (never Conda or bare pip). FastAPI, Pydantic v2 with `extra="forbid"`, SQLAlchemy 2, Alembic.
- TypeScript strict. API types are generated from OpenAPI; never hand-write a request or response type.
- All UI strings live in `apps/web/src/copy/`.
- Tests are written first for every requirement or rule touched and tagged: `@pytest.mark.req("FR-07")`, `@pytest.mark.req("ELIG-02")`, `@pytest.mark.req("NFR-01")`.
- Commits: Conventional Commits citing IDs, for example `feat(rules): exclude sleeveless below 18 °C feels-like [ELIG-01, FR-07]`.
- Outbound HTTP only from `services/api/integrations/`. Every call has an explicit timeout.
- Timestamps UTC and timezone-aware; local dates only where `data-contract.md` says so.
- CI makes no live network or model calls. Use the fakes and recorded fixtures.

## Copy check word list

`make copy-check` scans UI strings, enum labels, prompts, seed-gallery metadata and model reasons in fixtures, case-insensitive, whole words:

```
he she him her his hers himself herself
man men woman women male female
guy guys girl girls boy boys lady ladies gentleman gentlemen
menswear womenswear men's women's mens womens
masculine feminine unisex
```

False positives go in `scripts/copy_check_allow.txt` with a one-line reason, reviewed in the PR.

## Stop and ask when

- A deliverable needs a decision still marked `Open` in `docs/open-questions.md` that blocks its phase.
- A test can pass only by changing a rules threshold, a BRD-derived value, or the BRD lock.
- Something requires real user data in local, CI or staging.
- A change would let the model see excluded items, save an unconfirmed draft, or expose a photo without an ownership check.
- The spec and the BRD disagree.

Append the question to `docs/open-questions.md` with the default you would use, and ask. Do not guess.
