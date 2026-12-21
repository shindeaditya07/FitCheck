# FitCheck: Data Contract

**Version:** 1.0 (2026-12-08)
**Source:** `spec.md` v1.0 sections 9 to 13 and the BRD (FR-01 to FR-12, sections 7 and 8), with the assumptions listed at the end of this file.

The rules engine, the ranking prompt, the explain view and the UI may cite **only fields that exist here**. A reason or explanation that refers to anything else is unsupported. The Pydantic models are in `services/api/models/` and must match this file field for field. Fixture closets, recorded forecasts and recorded model outputs are loaded through them, so a fixture that breaks a rule below fails at load time.

## Conventions

| Rule | Detail |
|---|---|
| Timestamps | ISO-8601 in **UTC**, timezone-aware, trailing `Z`. Never naive. |
| Local dates | `last_worn_on` and "last 3 days" are calendar dates in the default city's time zone (`City.timezone`). |
| Units | °C, km/h, %, bytes. Stored units never change; display may convert. |
| IDs | UUIDs, except `City.city_id` (GeoNames ID) and rule IDs (`ELIG-nn`). |
| Ownership | Every user-data row carries `user_id`. Every read and write filters on the session's `user_id`. |
| Nullability | A field marked `X \| null` is always present in the JSON, with `null` when it does not apply. Fields are never omitted. |
| Unknown fields | Rejected by the models (`extra="forbid"`). |
| Enums | Closed sets. A value outside the set is a validation error. |
| Gender | No field, enum value or label refers to a gender or a wearer. Garment names only (NFR-06). |
| Location | Only `City` and `User.default_city_id`. No coordinates from a device, no IP location, no history (NFR-01). |
| Personal content in logs | Never: no item names, photo bytes, feedback or comfort answers in logs or model-call records. |
| Reproducibility | Every recommendation carries `rules_version`, `brd_version`, `prescore_weights` and, when a model ranked it, `prompt_version` and `model`. |

## User

| Field | Type | Notes |
|---|---|---|
| `user_id` | uuid | |
| `display_name` | string | BRD section 8 "name". Free text; never used to infer anything. |
| `default_city_id` | integer \| null | GeoNames ID (FR-01). |
| `comfort_answers` | object \| null | `{shorts_from_c: number, jacket_from_c: number, rain_wind_tolerance: low\|medium\|high}` (FR-04). `null` until Phase 2 setup. |
| `comfort_offset_c` | number | −6.0 to +6.0, multiples of 0.5. Default 0.0 (`spec.md` section 12). |
| `created_at` | UTC timestamp | |

## City

| Field | Type | Notes |
|---|---|---|
| `city_id` | integer | GeoNames ID. |
| `name`, `admin1`, `country_code` | string | |
| `latitude`, `longitude` | number | The city's published centroid, never a device position. |
| `timezone` | string | IANA name. |

Device location: `POST /locations/from-device` receives `{lat, lon}`, finds the nearest city with population ≥ 15,000 in the local GeoNames table, returns its `city_id`, and discards the coordinates. They are never stored or logged.

## Item (FR-05, BRD section 8)

| Field | Type | Notes |
|---|---|---|
| `item_id` | uuid | |
| `user_id` | uuid | |
| `name` | string \| null | Optional user label, at most 60 characters. Passed to the model only inside a delimited data block. |
| `category` | enum | `top` \| `bottom` \| `one_piece` \| `outer` \| `footwear` (FR-05 "category", extended by A2). |
| `subcategory` | enum | See the subcategory table. Must belong to `category`. |
| `sleeve` | enum \| null | `sleeveless` \| `short` \| `long`. Required for `top` and `one_piece`; `null` otherwise (A1). |
| `length` | enum \| null | `short` \| `knee` \| `long`. Required for `bottom` and `one_piece`; `null` otherwise (A1). |
| `colors` | array of enum | 1 to 3 of `black`, `white`, `grey`, `navy`, `blue`, `green`, `red`, `pink`, `purple`, `yellow`, `orange`, `brown`, `beige`, `multi`. |
| `pattern` | enum | `solid` \| `stripe` \| `check` \| `floral` \| `print` \| `other`. |
| `warmth` | integer | 1 to 5 (FR-05). |
| `formality` | integer | 1 (very casual) to 5 (formal) (A3). |
| `waterproof` | boolean | FR-05. |
| `last_worn_on` | local date \| null | FR-05. Also set by "I'm wearing this" (DR-02). |
| `photo_key` | string \| null | Object key in the private bucket. Never a URL. |
| `tag_source` | enum | `manual` \| `model` (BRD section 8). `model` when created from a photo draft. |
| `field_sources` | object \| null | For `tag_source = model`: per field, `confirmed` \| `corrected`. Feeds the correction-rate metric (A13). |
| `created_at`, `updated_at` | UTC timestamp | |

### Subcategories

| `category` | `subcategory` values |
|---|---|
| `top` | `t_shirt`, `tank`, `polo`, `shirt`, `knit_top`, `sweater`, `sweatshirt`, `hoodie`, `other_top` |
| `bottom` | `jeans`, `trousers`, `chinos`, `joggers`, `leggings`, `shorts`, `skirt`, `other_bottom` |
| `one_piece` | `dress`, `jumpsuit`, `overalls`, `other_one_piece` |
| `outer` | `jacket`, `coat`, `raincoat`, `blazer`, `cardigan`, `vest`, `other_outer` |
| `footwear` | `sneakers`, `boots`, `dress_shoes`, `loafers`, `sandals`, `heeled_shoes`, `other_footwear` |

Every value is available to every user. The UI never groups, filters or orders them by gender.

### Required attributes per rule (ELIG-08)

An item missing a field that a rule needs is excluded with `missing_attribute`. Manual items cannot be saved without these, so in practice ELIG-08 fires only for items imported before a field was added.

## TagDraft (FR-06)

| Field | Type | Notes |
|---|---|---|
| `draft_id` | uuid | |
| `user_id` | uuid | |
| `photo_key` | string | EXIF already stripped (DR-05). |
| `suggestions` | object | Item fields the model suggested; each value must pass the Item enums, or it is dropped and left blank. |
| `model`, `prompt_version` | string | |
| `created_at`, `expires_at` | UTC timestamp | Expires after 24 hours; the photo is deleted with it if never confirmed. |

`confirm` requires a value for every Item field, each marked `confirmed` or `corrected`. A draft never becomes an item without this call (FR-06).

## Occasion (FR-03, A3)

| `occasion` | Formality range | Target formality |
|---|---|---|
| `office` | 3 to 5 | 4 |
| `casual` | 1 to 3 | 2 |
| `date` | 2 to 5 | 3 |
| `outdoor_event` | 1 to 3 | 2 |

Closed enum. A fifth occasion needs a BRD change (FR-03).

## Rule (rules table, `services/api/rules/rules_table.yaml`)

| Field | Type | Notes |
|---|---|---|
| `rule_id` | string | `ELIG-nn`. Never reused. |
| `source` | enum | `brd` \| `proposed`. A `proposed` rule ships only after Aditya confirms it in `open-questions.md`. |
| `kind` | enum | `attribute_threshold` \| `warmth_range` \| `required_slot` \| `formality_range` \| `missing_attribute` |
| `applies_to` | array of enum | Item categories. |
| `params` | object | Thresholds, per kind. |
| `basis` | enum | `personal_feels_like` \| `raw_forecast` \| `occasion` \| `item` (A6). |
| `reason_template` | string | Shown in the explain view. Gender-neutral (copy check). |

The table file carries `rules_version` (semver). Any change to a row bumps it. Bands (`spec.md` section 9.2) are part of the same file.

## WeatherSnapshot (FR-02, NFR-04, BRD section 8)

| Field | Type | Notes |
|---|---|---|
| `snapshot_id` | uuid | |
| `user_id` | uuid | |
| `fetched_at` | UTC timestamp | When the provider answered, not when it was shown. |
| `source` | enum | `live` \| `last_success` |
| `date` | date | Local date in the city's time zone; today to +6 days (A4). |
| `windows` | non-empty list of enum | each `morning` \| `afternoon` \| `evening` \| `night` (A4) |
| `hourly` | array of `{time, apparent_temperature, precipitation_probability, wind_speed_10m, uv_index}` | Window hours only. |
| `aggregates` | WeatherSummary | |
| `expires_at` | UTC timestamp | `fetched_at` + 30 days; deleted by the retention sweep (DR-08). |

**No city field** (C7). The last successful forecast per city is kept separately in `forecast_cache` (one row per city, overwritten, never a history).

### WeatherSummary

`{apparent_min_c, apparent_max_c, feels_min_c, feels_max_c, comfort_offset_c, precip_prob_max, wind_max_kmh, uv_max, band_min, band_max, fetched_at, source}`. Copied into Recommendation and Feedback so they outlive the 30-day snapshot (C6).

## Recommendation

| Field | Type | Notes |
|---|---|---|
| `recommendation_id` | uuid | |
| `user_id` | uuid | |
| `created_at` | UTC timestamp | |
| `occasion` | enum | |
| `date` | date | As above (A4). |
| `windows` | non-empty list of enum | As above (A4). |
| `snapshot_id` | uuid \| null | `null` after the snapshot expires. |
| `weather` | WeatherSummary | |
| `rules_version`, `brd_version` | string | |
| `prescore_weights` | object | |
| `ranking_source` | enum | `rules_only` (Phases 1 to 2) \| `model` \| `rules_fallback` |
| `fallback_reason` | enum \| null | `timeout` \| `provider_error` \| `validation_failed:R<n>` \| `over_budget` \| `circuit_open` |
| `model`, `prompt_version` | string \| null | Set when a model was called. |
| `latency_ms` | integer | Request to response. |
| `outfits` | array of Outfit | Ranked. Empty when no valid outfit exists; then `empty_slots` is set. |
| `empty_slots` | array of enum | Slots with no eligible item. |
| `exclusions` | array of Exclusion | Every excluded item, every failed rule (NFR-05). |

## Outfit

| Field | Type | Notes |
|---|---|---|
| `outfit_id` | uuid | |
| `rank` | integer | 1-based. |
| `top_id`, `bottom_id`, `one_piece_id`, `outer_id` | uuid \| null | Either `top_id` and `bottom_id`, or `one_piece_id`. |
| `footwear_id` | uuid | |
| `prescore` | number | |
| `reason` | string | One sentence, at most 160 characters (R4). |
| `reason_source` | enum | `model` \| `template` |

## Exclusion

| Field | Type | Notes |
|---|---|---|
| `item_id` | uuid | |
| `rule_id` | string | |
| `rule_version` | string | |
| `inputs` | object | What was compared, for example `{"feels_min_c": 12.5, "threshold_c": 18, "sleeve": "sleeveless"}`. |
| `reason` | string | Rendered `reason_template`. |

## Feedback (FR-10, BRD section 8)

| Field | Type | Notes |
|---|---|---|
| `feedback_id` | uuid | |
| `user_id` | uuid | |
| `recommendation_id`, `outfit_id` | uuid | BRD "outfit ID". |
| `worn` | boolean | Only worn feedback changes the offset (A8). |
| `rating` | enum \| null | `too_cold` \| `just_right` \| `too_warm`. |
| `liked` | boolean \| null | |
| `weather` | WeatherSummary | BRD "weather snapshot", stored as a summary (C6). |
| `offset_before_c`, `offset_after_c` | number | |
| `created_at` | UTC timestamp | BRD "timestamp". |

## StyleProfile and StyleSeedCard (FR-11)

**StyleSeedCard:** `{card_id, image_key, items: [{category, subcategory, colors, pattern, formality}]}`. Flat-lay garment images, no people. Seed metadata passes the copy check.

**StyleProfile:** `{user_id, weights: {"<attribute>:<value>": number in [-1, 1]}, seed_card_ids: [5 to 10], updated_at}`.

## ComfortOffsetHistory

`{user_id, changed_at, from_c, to_c, cause: setup|feedback|manual_reset, feedback_id|null}`. Append-only.

## ModelCall (DR-03)

| Field | Type | Notes |
|---|---|---|
| `call_id` | uuid | |
| `purpose` | enum | `rank` \| `tag_photo` |
| `model`, `prompt_version`, `prompt_hash` | string | |
| `input_tokens`, `output_tokens` | integer | |
| `latency_ms` | integer | |
| `cost_inr` | number | Prices from config. |
| `outcome` | enum | `ok` \| `timeout` \| `provider_error` \| `validation_failed` \| `over_budget` |
| `created_at` | UTC timestamp | |

No prompt text, item content or photo bytes are stored here.

## Gap (FR-12)

`{slot, reason, rule_ids[], days: [local date], occasions: [enum], horizon: this_week|beyond_this_week}`. Computed on request; not stored in v1.

## Retention

| Data | Kept |
|---|---|
| WeatherSnapshot | 30 days (BRD section 8) |
| forecast_cache | One row per city, overwritten |
| Items and photos | Until the user deletes them (BRD section 8) |
| TagDraft and its photo | 24 hours unless confirmed |
| Recommendations, Feedback, ComfortOffsetHistory, ModelCall | Until account deletion (A14) |

## Assumptions to confirm

These are my reading of the BRD where it is silent. Change them here before the models are written. Each one is also an entry in `open-questions.md`.

- **A1. Garment shape fields.** FR-07 (sleeveless) and FR-04 (shorts) need `sleeve` and `length`, which FR-05 does not list. Added with `subcategory` (C2).
- **A2. One-piece garments.** Dresses, jumpsuits and overalls are a `one_piece` slot that replaces top plus bottom (C3).
- **A3. Formality is 1 to 5**, with the occasion ranges above. "Office" varies a lot by workplace; the ranges are config, not code.
- **A4. Time windows** are `morning` (06 to 12), `afternoon` (12 to 17), `evening` (17 to 19), `night` (19 to 24), local time. One or more can be selected on a chosen `date` (today to +6 days); aggregates cover all selected hours (OQ-26, 2026-12-22).
- **A5. Band thresholds and warmth limits** in `spec.md` section 9.2 are starter values, to tune from feedback.
- **A6. Comfort rules use personal feels-like; the rain rule uses the raw forecast.**
- **A7. Initial offset formula** with reference values 22 °C (shorts) and 16 °C (jacket), and tolerance adjustments of −1.5 / 0 / +1.0 °C in wind or rain (`spec.md` section 12.1).
- **A8. Only feedback on a worn outfit changes the comfort offset.** Liked or disliked can be given without wearing.
- **A9. Upload limits:** JPEG, PNG, WebP or HEIC by magic bytes; at most 10 MB; re-encoded to at most 4096 px.
- **A10. PostgreSQL** as the database. The BRD names only React, TypeScript and FastAPI.
- **A11. S3-compatible private bucket**, photos streamed through the API, no presigned or public URLs.
- **A12. Render** for hosting, as in the reference project.
- **A13. Tag correction rate is per field:** corrected fields over model-suggested fields.
- **A14. Recommendations and feedback are kept until account deletion,** because the comfort and style history depends on them. The BRD sets no limit.
- **A15. Step 0.5 °C and cap ±6 °C** for the comfort offset (BRD: "fixed small step", "cap offset range").
