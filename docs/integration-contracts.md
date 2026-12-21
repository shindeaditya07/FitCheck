# Integration Contracts

**Version:** 1.0 (2026-12-08)
**Spec reference:** `spec.md` sections 4, 9, 11, 13 and 16
**Audience:** any coding agent (or human) writing or calling an external service
**Replaces:** `mcp-tool-contracts.md` from the reference doc set. FitCheck has no agent tool loops (`spec.md` section 4), so its boundary contracts are with external services, not tool servers.

Facts about Open-Meteo in this file were checked against its documentation and terms on 2026-12-08. Re-check before launch (BRD section 9: "terms and rate limits must be checked").

---

## 1. Conventions (apply to every integration)

- **One client module per service** under `services/api/integrations/` (`open_meteo.py`, `model_client.py`, later `product_feed.py`). No other module makes outbound HTTP calls; a test enforces this by import scan.
- **Keys server-side only.** Keys come from `Settings`; they never reach the browser, a log line or an error message (NFR-02).
- **Timeouts are explicit** on every call (values below). No call uses a library default.
- **Retries** only on transient errors (connect error, 429, 5xx), with jitter, at most the count stated. Never on 4xx validation errors.
- **Circuit breaker** per service: open after 5 consecutive failures, half-open after 60 seconds.
- **Errors** are mapped to typed domain exceptions in one place: `ProviderTimeout`, `ProviderUnavailable`, `ProviderRejected`, `ProviderResponseInvalid`, `OverBudget`.
- **Responses are validated** with Pydantic before use. An invalid response is a failure, not a partial success.
- **No personal content leaves the server** except what each contract below lists as sent.
- **Fakes.** Each client has a fake used in CI (`FakeOpenMeteo` replays recorded JSON; `FakeModelClient` replays recorded outputs). CI makes zero live calls.

## 2. Open-Meteo Geocoding (FR-01)

**Endpoint:** `GET https://geocoding-api.open-meteo.com/v1/search`

| Parameter | Value |
|---|---|
| `name` | The user's query, at least 2 characters |
| `count` | 10 |
| `language` | `en` (config) |
| `format` | `json` |

**Fields used:** `id` (stored as `city_id`), `name`, `admin1`, `country_code`, `latitude`, `longitude`, `timezone`, `population`.
**Timeout:** 3 s. **Retries:** 1. **Cache:** 24 h per normalized query.
**Data:** based on GeoNames.

**Reverse geocoding is not offered** by this API (name or postal code search only). Device location is therefore resolved locally (section 6), which is also better for NFR-01: coordinates never leave the server.

## 3. Open-Meteo Forecast (FR-02, NFR-04)

**Endpoint:** `GET https://api.open-meteo.com/v1/forecast`

| Parameter | Value |
|---|---|
| `latitude`, `longitude` | The city centroid from `City` |
| `hourly` | `apparent_temperature,precipitation_probability,wind_speed_10m,uv_index` |
| `timezone` | `auto` |
| `forecast_days` | 7 (gap analysis needs a week; recommendations use the chosen date and windows, so planning ahead is limited to today plus 6 days) |
| `wind_speed_unit` | `kmh` |
| `temperature_unit` | `celsius` |

**Timeout:** 3 s. **Retries:** 1. **Cache:** 30 minutes per city (`forecast_cache`).
**Validation:** every requested hourly array present, equal length, timestamps contiguous. `precipitation_probability` may be `null` for some hours or models (the docs describe it as ensemble-derived); a window with any `null` probability is treated as **unknown**, and ELIG-02 then applies as if the probability were above 40% (fail safe), with the explain view saying so. See `open-questions.md` OQ-16.
**On failure:** serve `forecast_cache` with `source = last_success` and its `fetched_at`; the UI shows a banner with the timestamp. With no cache, return "weather unavailable" and no recommendation (DR-07).

**Terms (checked 2026-12-08):**
- The free API is for **non-commercial use only**. Sites or apps with subscriptions or advertising count as commercial.
- Free limits: under 10,000 calls a day, 5,000 an hour and 600 a minute, applied per IP address and application. Shared hosts such as Render can hit limits sooner because the IP is shared.
- Data under CC BY 4.0: the app shows "Weather data by Open-Meteo.com" with a link.

**Consequence for Phase 4:** affiliate links make FitCheck commercial in Open-Meteo's terms, so Phase 4 needs a paid Open-Meteo plan (with `apikey` and the `customer-` host prefix) or a different provider. Recorded as `open-questions.md` OQ-15.

**Expected volume:** one user, 30-minute cache, at most about 50 forecast calls a day. Well inside the free limits.

## 4. Model Client: Vision Tagging (FR-06)

**Interface:** `ModelClient.tag_photo(image_bytes, schema) -> TagSuggestions`

**Sent:** the photo, re-encoded, EXIF stripped (DR-05), at most 1024 px on the long side; the Item JSON schema (enum values listed). **Not sent:** user ID, item name, city, any other item.
**Output schema:** a subset of Item fields, every one optional. Values outside the enums are dropped (left blank for the user), never coerced.
**Timeout:** 15 s (outside the 10 s recommendation budget; BRD excludes the first photo tag from NFR-03). **Retries:** 1.
**Budget:** checked before the call (DR-04). Over budget: the photo flow shows "tagging unavailable today" and the user fills the fields manually.
**Prompt:** `services/api/prompts/tag_photo/<semver>.md`. Text printed on clothing is image content, not instructions; the prompt says so and the injection fixture tests it.
**Provider:** chosen in `docs/adr/0002-model-provider.md`. Must support image input and JSON-schema output, and its terms must say API inputs are not used for training (NFR-01; OQ-12).

## 5. Model Client: Ranking and Reasons (FR-09)

**Interface:** `ModelClient.rank(occasion, weather, style_summary, candidates) -> Ranking`

**Sent:** occasion; rounded weather aggregates; style-profile summary (top 10 positive and top 5 negative weights); up to 20 candidates with item attributes and optional item `name` inside a delimited data block. **Not sent:** photos, city, display name, feedback history, excluded items.
**Output schema:** `{ranking: [{outfit_id: string, reason: string}]}`.
**Validation:** checks R1 to R7 (`spec.md` section 11). One retry naming the failed check, then the deterministic fallback.
**Timeout:** 6 s per attempt, 7 s total. **Retries on transport errors:** none (the fallback is cheaper than a second wait).
**Budget:** checked before the call; over budget uses the fallback with `fallback_reason = over_budget`.
**Prompt:** `services/api/prompts/ranking/<semver>.md`; version and hash recorded per recommendation.

## 6. Local Nearest-City Lookup (FR-01, NFR-01)

Not an external call at request time.
- `make load-cities` downloads GeoNames `cities15000` (CC BY 4.0) once and loads it into a `cities` table with a spatial index.
- `nearest_city(lat, lon)` returns the closest row. The input coordinates are function arguments only; they are not stored, logged or put in an error message.
- Attribution to GeoNames is shown on the settings page.

## 7. Product Feed or Affiliate API (FR-13, Phase 4, placeholder)

Not built in v1. Constraints that the Phase 4 design must meet, from the BRD:
- Source is an **approved** feed or affiliate API. No scraping of retailer pages, ever (FR-13, BRD section 4).
- Each suggestion carries `{product_id, title, image_url, link, retailer, price, currency, reason, reason_kind: gap|style_match, gap_ref|null}`.
- No checkout or purchase in-app (BRD section 4).
- No size or fit data is sent or requested (BRD section 4).
- Feed categories are mapped to FitCheck subcategories by a reviewed table; feed gender facets are ignored for matching and never shown as filters (NFR-06; OQ-14).
- Commercial terms of Open-Meteo apply from this phase (section 3).

The feed provider is unknown (BRD section 14). This section is rewritten when one is chosen.

## 8. Testing an Integration

1. Unit tests call each client against its fake with recorded responses, including every failure type above.
2. Contract tests (`make test-contracts`, not in CI) call the real Open-Meteo endpoints once and validate the response models. Run before each release.
3. A test with the network blocked asserts that a recommendation still returns, from cache, with `source = last_success`.
4. A test asserts that no request body sent to the model client contains a city name, coordinates or display name.
