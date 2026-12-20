# Luminous Media — Competitive Landscape, Research Gaps, and SOTA Programme

**Status:** Living research baseline  
**Snapshot:** 2026-12-20  
**Purpose:** Identify existing capabilities, avoid duplicating solved work, and define measurable ways Luminous Media could outperform incumbent experiences.

## 1. Executive thesis

Do not compete by claiming to be the first universal streaming search or by promising to play every paid service in one custom player.

Existing systems already do meaningful parts of this:
- Google TV aggregates discovery and provider app actions in supported integrations.
- Apple TV's app integration supports universal search, feeds, entitlement reporting, playback events and deep links for participating apps.
- JustWatch and Reelgood sell large-scale availability data.
- Plex, Jellyfin and Kodi organize user-owned media libraries.
- DVB-I, HbbTV and ATSC 3.0 address broadcast / broadband service discovery and connected-TV experiences.
- MPEG-DASH and HLS already address adaptive delivery.

The opportunity is to make those fragmented capabilities work together under a coherent user-controlled model, with source provenance, freshness, truthful capability reporting, portable personal state, privacy boundaries and reproducible conformance tests.

Our differentiator should be **trustworthy orchestration**, not a claim of universal playback authority.

## 2. Competitor and adjacent-system comparison

| System | What it already does well | Constraint / opportunity for Luminous Media |
|---|---|---|
| Google TV / Android TV | Aggregated discovery, Watch Next, media sessions, provider feeds and deep links for integrated apps | Participating-app coverage and platform constraints; build a device-neutral and portable personal state layer |
| Apple TV app | Universal search and Continue Watching-style integration through app feeds, entitlement status, play reporting and deep links | Integration requires provider cooperation and Apple platform participation; offer an open, exportable layer across devices |
| JustWatch | Large international streaming availability dataset and partner API | Commercial licensing/cost and supplier dependence; use a pluggable adapter boundary, preserve source freshness and support local libraries |
| Reelgood | Availability search/data products and broad service coverage | Commercial source dependency and market coverage limitations; compare on a fixed regional test corpus |
| TMDB | Rich movie/TV metadata and community-maintained records | Free API is not a commercial-use license; use commercial license or another valid metadata source |
| Plex | Strong personal-media library, clients, remote access and discovery | Not a neutral universal layer across all commercial streaming services |
| Jellyfin / Kodi | Open, user-controlled personal-media ecosystem | Primarily personal libraries; integrate as peers, not replace them |
| DVB-I | Standards-based discovery of internet-delivered linear TV services and metadata | Does not unify subscription VOD catalogs, entitlements or personal watch state |
| HbbTV | Connected TV applications and broadcast/broadband integration | Regional and broadcaster/operator ecosystem participation |
| ATSC 3.0 | IP-based terrestrial TV system with UHD, interactivity and emergency alert capabilities | US terrestrial broadcast scope, not a universal paid-streaming aggregator |
| MPEG-DASH / HLS | Established adaptive media delivery formats | Transport protocols do not grant access to commercial service streams or DRM licenses |

Commercial supplier coverage figures are vendor claims, not independent completeness measurements. For example, JustWatch markets availability coverage across 1,500+ services and 140+ countries and publishes a partner API offer; Reelgood markets data coverage across hundreds of services and multiple countries. These numbers are not directly comparable because service definitions, market coverage, title coverage, freshness and API rights differ.

### Evidence and references

- Google TV / Android TV discovery and provider integration:
  - https://developer.android.com/training/tv/discovery
  - https://developer.android.com/training/tv/get-started/google-tv
- Apple TV universal search integration:
  - https://developer.apple.com/videos/play/tech-talks/509/
  - https://developer.apple.com/documentation/TVServices
- JustWatch commercial API:
  - https://www.justwatch.com/us/JustWatch-Streaming-API
- Reelgood data API:
  - https://data.reelgood.com/api-docs/api-documentation/
- TMDB API and commercial-use FAQ:
  - https://developer.themoviedb.org/docs/faq
- Plex:
  - https://www.plex.tv/
- Jellyfin:
  - https://jellyfin.org/
- Kodi:
  - https://kodi.tv/
- EIDR:
  - https://www.eidr.org/
- DVB-I:
  - https://dvb.org/solutions/service-discovery-metadata/
- HbbTV:
  - https://www.hbbtv.org/resource-library/specifications/
- ATSC 3.0:
  - https://www.atsc.org/atsc-documents/type/3-0-standards/
- MPEG-DASH:
  - https://www.mpeg.org/standards/MPEG-DASH/
- W3C Media Session:
  - https://www.w3.org/TR/mediasession/

## 3. Where the current industry is structurally fragmented

There are at least six distinct authorities that must not be collapsed:

1. **Work identity:** which movie/episode/version is this?
2. **Catalog description:** what is the work, who made it, and which edition is represented?
3. **Offer availability:** which service lists it in a given market, and under what price/tier?
4. **Entitlement:** does this particular user account have access?
5. **Playback authority:** which authorized client may play it, and under what license/DRM conditions?
6. **Personal state:** what does the viewer want to save, watch, resume or share?

A catalog provider can answer #2 and sometimes #3. A commercial streaming provider controls #4 and #5. A viewer or household controls #6. EIDR and related identifiers can help with #1 and editions, but identity resolution still needs evidence and ambiguity handling.

A "universal search result" cannot truthfully imply "included with your subscription" unless entitlement was actually checked through an authorized source. Likewise, a deep link cannot prove that playback started.

## 4. The paradigm shifts worth pursuing

### Shift A — From one universal catalog to a federated media graph

Keep an internal canonical Work ID, editions, external identifiers, relationships and source records. Resolve aliases, remakes, seasons, episodes, dubbed editions and director's cuts as graph relationships with provenance.

Do not merge solely on title/year. Preserve ambiguity when multiple works plausibly match. Prefer correct unknowns to silent false merges.

### Shift B — From service-centric accounts to user-owned media state

Watchlists, preferences, personal library references, and locally observed progress should be portable and exportable. Provider account credentials and entitlement remain with the provider. An open system can own the viewer's personal state without pretending to own licensed content.

### Shift C — From engagement optimization to declared satisfaction

Recommendations should optimize explicit intent, fit, variety, accessibility, cost constraints and viewer feedback. Session length, autoplay continuation and ad click-through are not success metrics. The user should be able to inspect why an item was recommended and which facts are stale or unknown.

### Shift D — From opaque integrations to capability-attested adapters

Publish a provider adapter manifest with versioned capabilities, market scope, source evidence, caching/attribution requirements, allowed schemes/domains, freshness and explicit unknown values. Provide a conformance harness. A manifest from our own adapter is not proof of provider endorsement; provider attestation must be represented separately.

### Shift E — From a smart-TV silo to a modular media endpoint

The same personal media layer should work on a browser, Android TV, Apple ecosystem where authorized, a future HDMI hub, a personal library, and eventually a Luminous-branded display. The TV is one endpoint, not the center of the user's identity.

### Shift F — From spec-sheet benchmarking to end-to-end viewing quality

Benchmark wake, search, offer resolution, app handoff, first frame, playback stability, subtitles, dialogue clarity, resume, gaming and repairability. Panel specifications alone do not describe the experience.

### Shift G — From centralizing private histories to private-by-default interoperability

Keep raw household history local by default. Share only explicit projections. Use Mycelix for scoped identity, consent, provenance and revocation where it adds value; do not publish raw viewing histories to a public DHT.

## 5. Proposed open interoperability protocol

Working name: **Luminous Media Provider Capability Manifest (LPCM)**.

The initial schemas live in contracts/media:
- provider-capability-v1.schema.json
- availability-observation-v1.schema.json

The initial contract intentionally does not include a third-party password, credential, or entitlement field in an availability observation.

Next protocol revisions should consider:
- adapter manifest signing and publisher identity;
- JSON Schema / OpenAPI version negotiation;
- provider and market vocabulary registry;
- explicit capability evidence class and attestation subject;
- cache and freshness semantics;
- error taxonomy and retry behavior;
- link validation and allowed URI schemes;
- a conformance suite with positive and negative fixtures;
- revocation and deprecation rules for adapter manifests.

Do not call LPCM an industry standard until independent implementations exist and external review has occurred. Start as a public, versioned proposal and invite implementers.

## 6. How to compare fairly with SOTA

Never compare a Luminous prototype with a competitor's marketing coverage number. Use a shared frozen benchmark corpus and the same task.

### A. Discovery benchmark

Build a versioned corpus containing:
- exact-title and spelling-variant queries;
- aliases and localized titles;
- remakes and same-name works;
- seasons, episodes, cuts and editions;
- short and ambiguous queries;
- regional and time-bounded offers;
- stale, missing and contradictory observations;
- paid, included, rental, purchase, ad-supported and free offer types.

Compare lexical BM25, exact-title lookup, provider/editorial ranking where licensed, current commercial availability provider(s), and Luminous retrieval/ranking.

Report:
- Recall@5 / @20;
- Precision@5 / @20;
- MRR and NDCG@10;
- pairwise entity-resolution precision/recall/F1;
- false-merge rate;
- ambiguity/abstention quality;
- p50/p95 latency;
- regional coverage and freshness.

### B. Availability benchmark

Use ground-truth provider/market/time observations that can legally be retained for testing. Report precision and recall separately by provider, market, offer type and age of observation. The unknown rate is a first-class metric.

Target for supported sources:
- precision ≥ 99%;
- recall ≥ 95%;
- p95 source-to-display age ≤ 4 hours only where the supplier contract/SLA supports it;
- zero false "included with your subscription" claims without authorized entitlement evidence.

### C. Playback handoff benchmark

Measure each official integration independently:
- correct deep-link resolution;
- unsupported link handling;
- app-not-installed behavior;
- expired link behavior;
- market mismatch;
- provider login required;
- redirection to unexpected domains;
- observed app launch vs actual playback-start evidence.

Target ≥ 99.5% correct target resolution on the explicitly supported device/provider matrix. Never count a launch intent as successful playback.

### D. Personal-state benchmark

Use two or more clients and simulate offline edits, concurrent changes, crashes, export/import, account loss and revocation. Measure semantic preservation, merge conflict handling, recovery and cross-profile isolation.

Target:
- 100% semantic roundtrip on the frozen export fixtures;
- zero silent loss of acknowledged watchlist changes;
- zero cross-member disclosure in negative tests;
- p95 connected sync ≤ 5 seconds on the declared reference setup.

### E. Recommendation benchmark

Compare popularity, provider editorial, lexical retrieval, deterministic weighted ranker and Symthaea-assisted ranker. Split by person/household to prevent leakage. Evaluate:
- NDCG@10 and Recall@20;
- pairwise viewer preference;
- diversity / intra-list similarity;
- constraint violations;
- novelty and long-tail exposure;
- explanation factuality;
- profile deletion and isolation.

Target: at least 10% relative NDCG@10 improvement over the strongest simple baseline and >60% pairwise preference win rate with confidence intervals excluding 50%, without regressing diversity or hard constraints. If not, ship the simpler baseline.

### F. Display and TV quality benchmark

Compare actual retail/engineering samples under fixed conditions. Use the same instruments, patterns, firmware state, panel hours and environment.

Measure:
- black level, contrast and local-dimming haloing;
- near-black detail and uniformity;
- peak AND sustained luminance at several window sizes;
- EOTF / tone-map tracking and clipping;
- SDR/HDR color accuracy and color volume;
- viewing-angle consistency;
- 24p cadence and motion processing;
- input lag, frame pacing, VRR and chroma;
- A/V synchronization;
- power draw, thermal behavior, standby use, firmware support and repairability.

Do not declare RGB Mini-LED, OLED or MicroLED universally superior. Select the panel technology based on measured use-case performance, price, longevity and yield.

## 7. Current candidate engineering targets

| Dimension | Candidate target | Qualification note |
|---|---:|---|
| Cached discovery search | p95 ≤ 300 ms | Warm cache, fixed 10k/100k corpus |
| Uncached discovery search | p95 ≤ 1 s | Fixed provider fixture and bounded concurrency |
| Entity resolution | pairwise F1 ≥ 99% | Zero false merge in adversarial suite |
| Availability precision | ≥ 99% | Supported, licensed source corpus only |
| Availability recall | ≥ 95% | Report unknown and per-market coverage |
| Offer freshness | p95 ≤ 4 h | Only where source SLA supports it |
| Deep-link resolution | ≥ 99.5% | Named provider/OS/device matrix |
| Watchlist sync | p95 ≤ 5 s | Connected two-device benchmark |
| Hard recommendation constraints | 0 violations | Adversarial negative suite |
| Recommendation quality | ≥ 10% relative NDCG@10 gain | Against best simple baseline |
| TV remote response | p95 ≤ 50 ms | Key-to-visible-focus |
| First-party stream startup | p95 ≤ 2 s | Fixed content/network/device fixture |
| First-party rebuffer ratio | ≤ 0.2% | Nominal network trace |
| A/V sync | ± 40 ms | Hardware-measured |
| Calibrated picture | average ΔE2000 ≤ 2 | Named patches, instrument, mode and conditions |
| Software support | 10-year objective | Requires funded security/update plan |

These are proposed goals, not current achievements or universal promises. A candidate target should only become a release gate after its measurement protocol and baseline are frozen.

## 8. Product strategy and staged entry

### Stage 1 — Useful product without new hardware

- browser/PWA Leptos interface;
- local catalog fixture and watchlist;
- licensed metadata/availability supplier when viable;
- official deep-link handoff;
- import/export;
- Plex/Jellyfin/Kodi or local media integration through documented APIs;
- no paid provider playback proxy.

### Stage 2 — Capability expansion

- add provider adapters only with legal data rights and documented integration;
- Android TV / Google TV discovery integration;
- authorized progress integration where possible;
- open adapter SDK and conformance tests;
- household sharing and Mycelix optional sync.

### Stage 3 — Media hub

- HDMI set-top device using existing silicon and an established Linux/Android TV ecosystem as appropriate;
- replaceable compute module where cost and board design justify it;
- thermal/power/codec/DRM certification plan;
- long-term updates and security support;
- support existing displays first.

### Stage 4 — Luminous TV

- OEM/ODM partnership for display panel and chassis;
- Luminous-controlled software, image-processing calibration profiles, repairability and support contract;
- independent picture, audio, power, latency and lifecycle evaluation;
- panel manufacturing only if later evidence demonstrates a viable advantage.

## 9. Stop conditions and anti-goals

Stop or narrow the scope if:
- no commercially viable catalog/availability data license can be obtained;
- provider deep links are unreliable on the target device matrix;
- profile privacy and deletion cannot be guaranteed;
- recommendations do not improve on deterministic baselines;
- the TV hardware business cannot fund firmware/security maintenance;
- a feature requires credential scraping, DRM circumvention or hidden account access.

Do not:
- promise universal playback in one player;
- claim provider endorsement without evidence;
- treat marketing coverage counts as independent accuracy;
- infer subscription entitlement from offer availability;
- use watch time as the primary product objective;
- claim better picture quality from simulation or vendor specifications;
- manufacture a panel before the software experience has proven demand.

## 10. Research decision

Our strongest defensible bet is a **portable, privacy-first media orchestration layer with a public adapter contract and a rigorous conformance benchmark**. That can be useful on existing TVs immediately, create a network of integrations, and provide the software foundation for a future Luminous media hub or television.
