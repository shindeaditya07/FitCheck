# FitCheck: Open Questions

**Version:** 1.0 (2026-12-08)
**Owner of decisions:** Aditya Shinde (BRD owner)
**How to use:** anything ambiguous or contradictory goes here as a new row, never into code as a guess. Each row names the default the doc set uses until decided. When a question is decided, set Status to `Decided (date)`, write the decision, and update the doc that holds the default. Questions from BRD section 14 are marked **(BRD)**.

---

## Blocks Phase 1

| ID | Question | Why it matters | Default used until decided | Status |
|---|---|---|---|---|
| OQ-03 | Is Phase 1 local only (on Aditya's machine) or deployed for the user? | NFR-01 applies once real data is stored; deploying needs auth (DR-01), which does not fit a weekend (C11) | Decided (2026-12-22): build everything locally and deploy once at the end as one release; refinements ship as later releases. 1.8 auth and deploy moves after Phase 3; the 30-item test runs on that release | Decided (2026-12-22) |
| OQ-04 | Move FR-05 (manual closet form) from Phase 2 to Phase 1? | BRD section 13 gives Phase 1 "a manual closet form" but schedules FR-05 in Phase 2 (C1) | Yes, FR-05 in Phase 1 | Decided (2026-12-22) |
| OQ-05 | Add `subcategory`, `sleeve` and `length` to the item fields? | FR-07 (sleeveless) and FR-04 (shorts) need them; FR-05 and BRD section 8 do not list them (C2) | Yes (`data-contract.md` A1) | Decided (2026-12-22) |
| OQ-06 | Add a one-piece slot (dress, jumpsuit, overalls) that replaces top plus bottom? | FR-08 as written cannot recommend a dress, which conflicts with "no gendered categories" (C3) | Yes (A2) | Decided (2026-12-22) |
| OQ-07 | Confirm the starter bands, the proposed rules ELIG-04 (maximum warmth) and ELIG-05 (short length below 22 °C), and the occasion formality ranges | FR-07 gives three example rules and no band table; these values decide every recommendation | Values in `spec.md` section 9 and `data-contract.md` Occasion; `proposed` rules ship only after confirmation | Decided (2026-12-22) |
| OQ-08 | Do comfort rules (sleeveless, warmth, shorts) compare against personal feels-like (apparent + offset), and the rain rule against the raw forecast? | The BRD says the offset applies to apparent temperature but does not say which rules use the result (A6) | Yes to both | Decided (2026-12-22) |
| OQ-16 | When the forecast has no precipitation probability for some hours, treat rain as above 40%? | Open-Meteo derives the variable from ensemble models; it can be missing. NFR-04 says "does not guess" | Yes, fail safe; explain view says the value was missing; also treat snow the same way: assume the worst case for rain or snow at the location (Aditya, 2026-12-22; snow handling to be specified in `spec.md`) | Decided (2026-12-22) |
| OQ-17 | Store a weather summary on each feedback event instead of the full snapshot, and store snapshots without a city? | BRD keeps snapshots 30 days but feedback needs weather forever (C6); timestamped snapshots per city form a location history (C7) | Yes to both; recommendations and feedback kept until account deletion (A14) | Decided (2026-12-22) |
| OQ-19 | Is the 10-second target measured from opening the app, or from requesting the recommendation? | BRD section 3 says "of opening the app"; NFR-03 says the recommendation "returns within 10 seconds" (C9) | NFR-03 (request to response) is the gate; time from open to first outfit is also reported | Decided (2026-12-22) |
| OQ-22 | Confirm PostgreSQL, an S3-compatible private bucket and Render | The BRD names only React, TypeScript and FastAPI (A10 to A12) | As stated; recorded in ADRs 0001 and 0003 | Decided (2026-12-22) |
| OQ-23 | Accept the derived requirements DR-01 to DR-10, including account deletion (DR-09)? | They are not in the BRD but are needed to meet NFR-01 to NFR-06 (`spec.md` section 8.2) | All accepted; DR-09 can be dropped without affecting others | Decided (2026-12-22) |
| OQ-26 | Confirm the four time windows: now (3 h), today (08 to 20), evening (18 to 24), tomorrow (08 to 20) | FR-02 says "chosen time window" without defining one (A4) | Decided (2026-12-22): changed to morning (06 to 12), afternoon (12 to 17), evening (17 to 19), night (19 to 24); the user can select several for one outfit across them; no `now` or `tomorrow` window, replaced by a date picker (today to +6 days) | Decided (2026-12-22) |
| OQ-28 | Does ELIG-03 (minimum warmth for its slot) apply to footwear and outer layers? | The band table in `spec.md` section 9.2 gives top and bottom warmth ranges and a separate outer-layer requirement, but no footwear column; ELIG-03 says "for its slot" (found while writing `rules_cases.jsonl`) | No: ELIG-03 covers tops, bottoms and one-pieces (top limits); outer layers are covered by ELIG-06; footwear has no warmth rule | Open |
| OQ-29 | Three readings the rules cases rely on: (a) does ELIG-05 (short-leg bottoms) key on `length = short` and cover bottoms only, not short one-pieces; (b) does ELIG-08 treat the attributes a category needs as static (an outer layer without `waterproof` is excluded even on a dry day); (c) does a missing attribute stop only the rules that need it? | `spec.md` section 9.3 says "short-leg bottoms (shorts, short skirts)" and `data-contract.md` says "an item missing a field that a rule needs" (found while writing rules cases tranche 2) | (a) yes: `length = short`, bottoms only; (b) yes, static per category; (c) yes, other rules still run and all failures are recorded | Open |

## Blocks Phase 2

| ID | Question | Why it matters | Default used until decided | Status |
|---|---|---|---|---|
| OQ-09 | Where do the style-seed outfit images come from, and what do they show? | FR-11 needs 5 to 10 liked outfits at setup, before the closet may be full. Photos of people bring body type and gender presentation into the seed | 40 flat-lay garment cards, no people, balanced across every subcategory, sourced from Aditya's photos or openly licensed images | Open |
| OQ-10 | Confirm the initial offset formula (reference 22 °C and 16 °C), the rain-and-wind tolerance values (−1.5 / 0 / +1.0 °C) and the step and cap (0.5 °C, ±6 °C) | FR-04 says answers "set a comfort offset" without a formula; it also folds rain and wind tolerance into a temperature offset, while FR-07 fixes rain at 40% (C12) | Values in `spec.md` section 12; tolerance never changes ELIG-02 | Open |
| OQ-11 | When is feedback asked for, and does it count only for outfits actually worn? | "After each recommendation" cannot mean immediately: too cold or too warm is known only after wearing (A8) | Asked on next open after the worn outfit's window ends; only worn feedback moves the offset | Open |
| OQ-14 | Reword "menswear side" in BRD section 14 and "she/her" in BRD section 2 and the project description? | NFR-06 forbids gendered copy and categories; the BRD's own text uses both (C5). Phase 4 feeds have gender facets | Doc set uses neutral wording; feed gender facets are ignored for matching and never shown | Open |
| OQ-18 | Is the 70% success metric the share of `just_right` ratings? | "Just right or better" has no meaning on a three-point scale where both ends are bad (C8) | `just_right` ÷ all comfort ratings | Open |

## Blocks Phase 3

| ID | Question | Why it matters | Default used until decided | Status |
|---|---|---|---|---|
| OQ-01 | **(BRD)** Does the user agree to photograph their wardrobe? | FR-06 and the 30-item adoption risk both depend on it. The BRD requires a decision before Phase 3 | Manual form remains the primary path until the user agrees | Open |
| OQ-02 | **(BRD)** Where are closet photos hosted, and who has access? | NFR-01 says photos are visible only to the user, but whoever runs the bucket and database can technically read them, and that is Aditya (C10) | Private bucket; API streaming only; no admin view in the app; the user is told plainly that the builder operates the storage | Open |
| OQ-12 | Which model provider, and do its terms allow sending closet photos and style data without retention for training? | Sending photos to a third party is in tension with "visible only to the user" (NFR-01). Also affects cost and latency | A provider whose API terms exclude training on inputs; recorded in ADR 0002 | Open |
| OQ-20 | What should the UV index do? | FR-02 fetches it; no requirement uses it (C13) | Shown in the explain view and passed to ranking; no rule | Open |
| OQ-21 | Is the tag correction rate per field or per item? | BRD section 12 target (< 25%) means very different things: one wrong field in 9 is 11% per field but 100% per item (A13) | Per field | Open |
| OQ-27 | Confirm upload limits: JPEG, PNG, WebP, HEIC; 10 MB; re-encode to 4096 px | NFR-02 says "validated for type and size" without values (A9). iPhones default to HEIC | As stated | Open |

## Blocks Phase 4 or later

| ID | Question | Why it matters | Default used until decided | Status |
|---|---|---|---|---|
| OQ-13 | **(BRD)** Which product feed or affiliate program is available? | FR-13 cannot be designed without it | Phase 4 not started | Open |
| OQ-15 | Pay for an Open-Meteo commercial plan, or switch weather provider, before Phase 4? | Open-Meteo's free API is non-commercial only; affiliate links make the app commercial (checked 2026-12-08, `integration-contracts.md` section 3) | Free tier through Phase 3; decide before Phase 4 | Open |
| OQ-24 | **(BRD)** Which occasions beyond the initial four matter most? | FR-03 requires a new requirement entry for each | Four occasions only | Open |
| OQ-25 | **(BRD, reworded)** Who are the first users beyond one person, and does the test group cover a wide range of wardrobes (for example suits and ties as well as dresses and skirts)? | The data model has `user_id` everywhere but the UI, auth and privacy model are single-user. Wardrobe range matters more than who the testers are | Single user through Phase 3 | Open |

## Contradictions in the BRD (summary)

Each one maps to a question above. Full defaults in `spec.md` section 23.

| ID | Contradiction | Question |
|---|---|---|
| C1 | Manual form in Phase 1, FR-05 in Phase 2 | OQ-04 |
| C2 | Sleeveless and shorts rules need fields FR-05 lacks | OQ-05 |
| C3 | Top + bottom outfit excludes one-piece garments, against no gendered categories | OQ-06 |
| C4 | Outer layer "optional" in FR-08, required by FR-07 in rain | Resolved in spec: optional unless a rule requires it |
| C5 | "she/her" and "menswear side" against NFR-06 | OQ-14 |
| C6 | Feedback holds a weather snapshot; snapshots expire in 30 days | OQ-17 |
| C7 | City-only location against 30 days of timestamped snapshots per city | OQ-17 |
| C8 | "Just right or better" on a scale with nothing better | OQ-18 |
| C9 | 10 s from opening the app versus 10 s for the request | OQ-19 |
| C10 | Photos visible only to the user versus a builder who runs the storage | OQ-02 |
| C11 | Weekend Phase 1 versus NFR-01 once real data is stored | OQ-03 |
| C12 | Rain tolerance in the temperature offset versus a fixed 40% rain rule | OQ-10 |
| C13 | UV index fetched but unused | OQ-20 |
