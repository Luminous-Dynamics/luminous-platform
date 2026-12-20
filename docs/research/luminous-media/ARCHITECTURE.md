# Luminous Media — Universal Media Platform Architecture

**Status:** Research RFC and implementation boundary proposal  
**Date:** 2026-12-20  
**Scope:** Software-first universal media discovery, household media management, playback handoff, and a future modular TV / HDMI media hub.  
**Non-goal:** Manufacturing a display panel or bypassing provider DRM, authentication, subscriptions, or contractual restrictions.

## 1. Thesis

Luminous Media should make a fragmented entertainment environment feel coherent without pretending that the underlying providers have become one service.

The product is a user-controlled media layer with five independent concerns:

1. **Catalog identity:** determine which film, episode, live event, recording, or personal asset a user means.
2. **Availability and entitlement:** report where a work is offered in a selected market, under which offer type, and what evidence exists that the household can access it.
3. **Personal media state:** watchlists, preferences, household lists, and progress explicitly supplied by the user or reported by an authorized integration.
4. **Playback handoff:** launch an official provider application, web experience, local library, broadcast service, or authorized player through a documented capability.
5. **Presentation and device experience:** a calm, accessible, responsive interface that works on existing devices before Luminous hardware exists.

These concerns must not be conflated. Catalog availability is not entitlement. Entitlement is not playback authorization. A deep link is not proof that playback succeeded. A locally recorded progress event is not provider-confirmed progress.

## 2. Product principles

- **Viewer sovereignty:** watchlists, preferences, household policy, and user-generated progress remain exportable.
- **Truthful capability reporting:** show supported, unsupported, or unknown; never infer a provider capability from a marketing claim.
- **No DRM circumvention:** paid-provider playback remains inside an authorized provider client unless a provider explicitly licenses another playback path.
- **No credential harvesting:** do not ask users to give Luminous Media third-party passwords. Use authorized account linking only where the provider exposes it.
- **No behavioural advertising:** recommendations optimize declared satisfaction, relevance, diversity, and user constraints—not session length or ad yield.
- **Local-first:** search caches and personal state should work offline where practical; cloud sync is opt-in.
- **Accessible by default:** remote-first focus navigation, captions/subtitles, audio-description discovery, language preference, reduced motion, readable typography, and high-contrast modes.
- **Composable, not monolithic:** providers, catalog sources, clients, and device adapters are independent modules.
- **No CI dependency for research:** contracts, schemas, fixtures, threat models, and offline test vectors can advance independently of runners.

## 3. System boundaries

~~~text
                   Leptos client(s)
      Web / desktop / TV shell / mobile companion
                         |
                         v
                Luminous Media API
                         |
       +-----------------+------------------+
       |                 |                  |
       v                 v                  v
  Catalog graph     Household state    Provider registry
  + resolver        + preferences       + capability profiles
       |                 |                  |
       +-----------------+------------------+
                         |
              Availability orchestrator
                         |
             Licensed / open / user sources
                         |
              Evidence-aware offer records
                         |
               Playback handoff broker
                         |
        Official app / web link / local player /
          DVB-I / ATSC / user-owned library
~~~

Optional ecosystem integrations:

- **Mycelix:** portable identity, household authority, consent receipts, encrypted sharing, provenance and creator relationships.
- **Symthaea:** semantic query parsing, explainable ranking, preference modelling and natural-language assistance.
- **Symtropy:** deterministic QoE scenario generation, device/interaction simulation and reproducible experience benchmarks.
- **Luminous Platform:** deployment, device lifecycle, system integration, local security and update policy.

The first release must still work if Symthaea, Holochain, or a Luminous hardware device is unavailable. They are optional enhancements, not runtime prerequisites.

## 4. Provider capability contract

Each provider adapter publishes a versioned capability profile. Every field uses a three-state model: supported, unsupported, or unknown.

| Capability | Meaning |
|---|---|
| catalog_search | Provider catalog can be searched through an authorized interface |
| availability_feed | Offers can be enumerated for a market |
| entitlement_check | User authorization can be checked through a provider-supported mechanism |
| deep_link_browse | A title can be opened at a detail page |
| deep_link_play | A title can be opened directly for playback |
| progress_read | Playback progress can be read with consent |
| progress_write | Playback progress can be reported with consent |
| subscription_management | Provider offers a supported subscription-management route |
| live_schedule | Linear/live service and guide data are supported |
| accessibility_metadata | Captions, audio description, language, and related metadata are exposed |

The adapter must also declare market coverage, authentication mode, terms/attribution requirements, cache limits, data freshness expectations, rate limits, deep-link templates, and a contact/support path.

Unknown is not false and is not true. It must remain visibly unknown and must never authorize an action.

## 5. Core domain model

The initial model should be provider-neutral and versioned.

- Work: canonical conceptual work (film, series, episode, event, recording, etc.).
- Edition: a particular cut, release, episode version, language edition, or remaster.
- ExternalIdentifier: namespace + identifier + source + verification state.
- Provider: service identity and supported markets.
- Offer: provider + work/edition + market + offer type + tier + price/currency + observed time + validity window + provenance.
- EntitlementEvidence: explicit user declaration or an authorized provider check, including evidence strength and observation time.
- Household: locally owned household namespace and members.
- WatchlistItem: user/household-owned relationship to a work, with actor, ordering, notes and sync policy.
- PlaybackObservation: source, work/edition, progress, observed time, and whether provider-confirmed or locally asserted.
- LaunchTarget: provider/app/deep link, target type, capability evidence, and expiry.
- RecommendationExplanation: candidate reasons, constraints satisfied/unsatisfied, data sources, and model/version identifiers.

External IDs must never be the only primary key. Keep an internal stable work ID and preserve source IDs independently. Do not automatically merge two works on title/year alone.

## 6. API surface for the MVP

Use a versioned HTTP API with typed Rust request/response contracts.

| Route | Purpose |
|---|---|
| GET /v1/search?q=&market= | Search canonical works and availability |
| GET /v1/works/{work_id} | Work, editions, external identifiers, metadata provenance |
| GET /v1/works/{work_id}/offers?market= | Offers and freshness / uncertainty |
| GET /v1/providers | Provider capability directory |
| GET /v1/households/{id}/watchlist | Exportable household watchlist |
| PUT /v1/households/{id}/watchlist/{work_id} | Idempotent watchlist upsert |
| POST /v1/launch-intents | Resolve a selected offer to an authorized handoff target |
| POST /v1/playback-observations | Store user-provided or provider-authorized progress |
| GET /v1/recommendations | Explainable, constraint-aware recommendations |

The launch-intent operation returns a launch instruction; it does not proxy paid media bytes and does not claim that the destination application successfully played the title. The client records launch attempts and outcomes separately.

## 7. Catalog and availability strategy

Do not make a single metadata vendor an architectural dependency.

Use pluggable sources:
- licensed availability suppliers (evaluate JustWatch, Reelgood, and alternatives through commercial terms);
- licensed metadata suppliers (evaluate TMDB commercial terms and other providers);
- standards-based service discovery (DVB-I and regional equivalents);
- provider-owned feeds and APIs when offered;
- user-owned libraries (Plex, Jellyfin, Kodi, DLNA/UPnP, local files, subject to each product's documented API and terms);
- public-domain and openly licensed datasets where redistribution and commercial-use terms permit.

Every offer is a time-bounded observation, not eternal truth. Store observed_at, valid_until when provided, source identifier, market, offer type, and confidence/evidence class. A stale offer must be displayed as stale or unknown. A missing offer is not proof of unavailability.

The first market should be deliberately narrow. Start with one country and a small set of providers for which data use and deep-link rights are explicit. Expand by measurable coverage, not by scraping.

## 8. Cross-service progress and identity

Cross-service progress is the hardest interoperability feature after provider data access.

Support three distinct states:
1. **Provider-confirmed:** an official integration reports progress.
2. **Luminous-local:** the user records progress in our interface or local player.
3. **Unknown:** no trustworthy progress signal exists.

Never silently promote local progress to provider-confirmed progress. Never claim that arbitrary paid streaming account state can be read without documented provider support.

A portable watchlist can be delivered early. True automatic cross-service resume requires provider participation or OS-level integrations. Android TV / Google TV offers app discovery channels, Watch Next and media-session integration; Apple's TV app integration requires feeds, entitlement registration, playback reporting and deep-link support from participating apps. Those integrations are strategic partner work, not a client-side trick.

## 9. Suggested implementation stack

- **Core:** Rust, typed domain contracts, serde, explicit enums for unknown/unsupported states.
- **API:** Axum or the established Luminous Rust service pattern; OpenAPI generated from typed contracts.
- **UI:** Leptos for server-rendered web and remote-first TV layouts.
- **Local persistence:** SQLite with encrypted sensitive fields and schema migrations.
- **Shared sync:** optional service-backed sync first; Mycelix/Holochain adapter behind a feature boundary.
- **Search:** begin with SQLite FTS5 or Tantivy; benchmark before selecting a distributed search cluster.
- **Observability:** OpenTelemetry-compatible traces and structured event receipts; redact titles and user identifiers from default telemetry.
- **Client shells:** browser/PWA first, then Android TV / Google TV integration; desktop and HDMI hub after the discovery core is stable.
- **Media playback:** only for user-owned or properly licensed assets in the first-party player. External subscription services use official apps/deep links.

Do not start with a custom TV OS, custom CDN, custom codec, or display manufacturing.

## 10. Benchmarks and release gates

These are proposed targets, not existing measurements or claims of superiority.

| Area | Initial target | How to measure |
|---|---:|---|
| Cached search | p95 ≤ 300 ms | Fixed 10k/100k title fixture, warm-cache runs |
| Uncached search | p95 ≤ 1.0 s | Pinned provider fixture and bounded concurrency |
| Entity resolution | pairwise F1 ≥ 99.0%; zero false merges in adversarial set | Labeled alias/edition/remake/duplicate corpus |
| Availability correctness | precision ≥ 99%; recall ≥ 95% on supported fixture | Market/provider/date-labelled ground truth |
| Availability freshness | p95 ≤ 4 h where supplier SLA supports it | Source timestamp vs ingestion timestamp |
| Supported deep-link launch | ≥ 99.5% correct target resolution | Device/OS/provider compatibility matrix |
| First-party watchlist sync | p95 ≤ 5 s | Two-device test harness |
| Recommendation quality | NDCG@10 ≥ baseline + 10% relative | Held-out preference judgments |
| Accessibility | WCAG 2.2 AA for web UI; full remote focus traversal | Automated and manual audits |
| Privacy | zero unconsented exports in negative-control suite | Information-flow and audit tests |
| Stability | no loss of confirmed user changes under crash/restart tests | Fault injection and durable-write tests |

Do not benchmark availability against a supplier's marketing coverage figure. Use a versioned, independently inspectable fixture with regional ground truth, and report precision, recall, freshness and unknown rate separately.

## 11. TV and HDMI media hub strategy

The Luminous television should initially be a **display-agnostic media system**, not a new panel technology.

Phase order:
1. Run Luminous Media on existing desktop/browser and Android TV / Google TV hardware.
2. Build an HDMI media hub with an upgradeable compute module, replaceable storage/network modules, and documented thermals.
3. Qualify OEM display candidates using independent test charts and instrumented measurements.
4. Partner with display OEM/ODM firms before considering any panel or backplane manufacturing.

Display candidates should be evaluated by measured viewing conditions, not brand labels:
- black level and local-dimming haloing;
- near-black uniformity;
- peak and sustained luminance at 1%, 10%, 25%, 50%, and 100% windows;
- EOTF/tone-map tracking and clipping;
- SDR/HDR color accuracy and color volume;
- viewing-angle consistency;
- 24p cadence and motion clarity;
- input lag, VRR range, frame pacing and chroma handling;
- panel uniformity, burn-in/retention and warranty;
- power draw, thermal behavior, standby draw and repair access.

Target calibration: average ΔE2000 ≤ 2 on calibrated SDR/HDR test patches, with the measurement conditions and instrument uncertainty recorded. This is a target for a qualified engineering sample, not a universal consumer guarantee.

HDMI 2.2 is a forward-looking interface option, not an MVP requirement. Its 96 Gbps signaling and Ultra96 cable ecosystem are useful for future high-bandwidth configurations, but the product must negotiate actual source/display capabilities and remain backwards-compatible where possible.

## 12. Security, privacy and legal boundaries

- Never store a third-party streaming password.
- Do not defeat DRM, HDCP, device attestation, geoblocking, or provider access controls.
- Never scrape authenticated or private endpoints in violation of provider terms.
- Track consent and purpose for every provider account integration.
- Separate household member data; allow export, correction and deletion.
- Keep viewing history private by default; no public Holochain publication of viewing behavior.
- Keep third-party content metadata licensing and attribution with the source adapter.
- Use least-privilege, short-lived provider tokens where official OAuth exists; store tokens in the OS credential store.
- Provider output is untrusted input: validate URLs, schemes, redirects, market codes, identifiers and response sizes.
- An availability observation never grants playback authority.
- Recommendations never purchase, subscribe, rent, or change household policy without explicit confirmation.

## 13. Research references

- DVB-I service discovery and programme metadata: https://dvb.org/solutions/service-discovery-metadata/
- HbbTV 2.0.5 specifications and errata: https://www.hbbtv.org/resource-library/specifications/
- ATSC 3.0 system and interactive applications: https://www.atsc.org/atsc-documents/type/3-0-standards/
- MPEG-DASH (ISO/IEC 23009): https://www.mpeg.org/standards/MPEG-DASH/
- HDMI 2.2 overview: https://www.hdmi.org/spec/hdmi2
- Android TV app discovery, media sessions and Watch Next: https://developer.android.com/training/tv/discovery
- Google TV provider integration guidance: https://developer.android.com/training/tv/get-started/google-tv
- Apple TV Services and content integration: https://developer.apple.com/documentation/TVServices
- Apple TV universal search integration requirements: https://developer.apple.com/videos/play/tech-talks/509/
- JustWatch commercial data API: https://www.justwatch.com/us/JustWatch-Streaming-API
- Reelgood data API: https://data.reelgood.com/api-docs/api-documentation/
- TMDB commercial API policy: https://developer.themoviedb.org/docs/faq

## 14. Immediate implementation sequence

1. Freeze the provider capability schema and work/offer/watchlist domain types.
2. Build a small deterministic catalog fixture with remakes, editions, aliases, regional offers, stale data and unknown states.
3. Implement local search and watchlist with no external API keys.
4. Add one licensed/open metadata adapter and one user-owned library adapter.
5. Build the Leptos remote-first interface and official deep-link handoff.
6. Add the conformance harness and adversarial catalog/availability tests.
7. Only then add optional Symthaea ranking and Mycelix portable sync.
8. Start the device and display qualification programme independently.

**Release principle:** a smaller truthful system is better than a universal-looking demo that invents catalog access, entitlement, progress, or playback success.


## 15. Current implementation seed

The first executable prototype is being developed at apps/luminous-media/ in the public Luminous Platform repository because the connected GitHub workflow can create branches and files but does not expose repository creation. This is a temporary reviewable location; once a dedicated repository can be established, the app directory should be extracted without moving the existing Mycelix journalism or music domains into it.

The prototype currently contains:
- a Rust workspace with a dependency-light luminous-media-core crate;
- a deterministic lexical catalog-search baseline and six synthetic works;
- explicit provider capability, availability, freshness and market types;
- a handoff-admission function that blocks unknown/unsupported capabilities, stale/unknown offers, wrong markets, provider mismatches, missing links, non-HTTPS URLs, userinfo and non-allow-listed hosts;
- a Leptos 0.8.23 browser UI with local search and a browser-local watchlist;
- an explicit display of unknown provider availability because no live integrations are connected;
- a Nix development shell, Rust 1.96.0 toolchain declaration, Trunk configuration, benchmark protocol and local-first authority decision.

The current UI is a development prototype, not a provider-connected product. The Rust unit suite is authored but has not been compiled or run in this environment because a Rust toolchain is not installed here. No runner result is inferred. Exact branch files should be compiled using the pinned toolchain before the prototype is described as build-verified.

Current standards and provider evidence is maintained in CURRENT_STANDARDS_AND_PROVIDER_LANDSCAPE_2026-12.md. That note distinguishes the September 2026 HbbTV 2.0.5 ETSI publication, DVB-I A177r8 as a June 2026 draft alongside the older published ETSI version, ATSC A/300:2026, and HDMI 2.2/LIP.

## 16. Related implementation and measurement documents

- Metadata source strategy: docs/research/luminous-media/METADATA_SOURCE_STRATEGY.md
- Display technology trade study: docs/research/luminous-media/DISPLAY_TECHNOLOGY_TRADE_STUDY_2026.md
- Current standards/provider landscape: docs/research/luminous-media/CURRENT_STANDARDS_AND_PROVIDER_LANDSCAPE_2026-12.md
- Shared display measurement receipt: contracts/media/display-measurement-receipt-v1.schema.json
- BM25 and external identifier resolution are implemented as separate dependency-free Rust core modules under apps/luminous-media/crates/media-core/src/.

The prototype now includes 28 authored Rust unit tests across the basic lexical core, evidence-aware identifier resolution and BM25 ranking. These tests have not been compiled or run in this environment because Cargo/Rust are unavailable here. This count is source inspection, not a pass result.