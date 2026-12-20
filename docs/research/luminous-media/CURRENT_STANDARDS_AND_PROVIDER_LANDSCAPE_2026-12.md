# Luminous Media — Current Standards and Provider Landscape

**Snapshot:** 2026-12-20  
**Purpose:** Record standards and vendor-service facts that affect the architecture. Verify links and versions again before product release; standards drafts can change.

## 1. Connected-TV standards update

### HbbTV 2.0.5

The HbbTV Association reports HbbTV 2.0.5 as published by ETSI on 22 September 2026 as ETSI TS 102 796 V1.8.1 (2026-09). The HbbTV site lists a 2.0.5 specification dated 25 February 2026. It is an incremental update over 2.0.4 and includes formal DRM integration, WebAssembly recognition and fixes in accessibility and DVB-I-related areas.

**Architecture consequence:** treat HbbTV 2.0.5—not 2.0.4—as the current HbbTV integration reference in this research snapshot. A future Luminous TV or hub must evaluate certification, DRM-system support and broadcaster/operator deployment requirements as separate workstreams. HbbTV support is not a general-purpose license to play third-party subscription catalog content.

References:
- https://developer.hbbtv.org/news/hbbtv-2-0-5-specification-published-by-etsi
- https://www.hbbtv.org/resource-library/specifications/

### DVB-I A177r8

DVB lists BlueBook A177r8 (draft TS 103 770 V1.3.1) dated 30 June 2026, while the published ETSI version listed by DVB remains TS 103 770 V1.2.1 dated 5 September 2024. The June 2026 DVB update package also includes the A184r3 implementation guidelines and A185r1 accessibility implementation guidelines.

DVB-I's stated scope includes discovery of linear services delivered over broadband or broadcast, programme metadata, EPG retrieval, and integration of RF and broadband linear services into a coherent receiver presentation. It does not by itself unify subscription VOD catalogs, user entitlements or personal watchlists.

**Architecture consequence:** implement DVB-I as a specialized broadcast/linear-service source adapter. Preserve the distinction between a DVB-I service list, a programme/event, a VOD work and a commercial streaming offer. Respect service-list consent and regional regulatory/operator policy.

References:
- https://dvb.org/?standard=service-discovery-and-programme-metadata-for-dvb-i
- https://dvb.org/news/dvb-steering-board-approves-major-dvb-i-update-package/
- https://dvb.org/specifications/

### ATSC 3.0 A/300:2026

ATSC identifies A/300:2026, approved 14 April 2026, as the current ATSC 3.0 System standard in this snapshot. ATSC describes an IP-transport television system with UHD delivery capability, robust reception, emergency alerting, personalization and interactive capability. The suite consists of multiple standards and recommended practices; it is not a single codec or a replacement for every streaming-provider integration.

**Architecture consequence:** for a US hardware product, plan an optional terrestrial reception / service-information adapter and treat tuner, RF front-end, demodulation, conditional access where applicable, emergency alerting, and certification as distinct device requirements. The web-first MVP does not need a tuner.

Reference:
- https://www.atsc.org/atsc-documents/a3002019-atsc-3-0-system/

### HDMI 2.2

HDMI Licensing Administrator describes HDMI 2.2 as the latest HDMI specification in this snapshot, with up to 96 Gbps bandwidth and next-generation FRL. The HDMI organization also describes Ultra96 cable branding and supported higher-rate formats. Its August 2026 technical discussion describes Latency Indication Protocol (LIP) for connected devices to exchange latency information to improve A/V synchronization.

**Architecture consequence:** do not make HDMI 2.2 a web-MVP requirement. For a future hub, design a capability-negotiated signal chain and measure end-to-end latency and synchronization across the source, AVR/soundbar and display. LIP is an integration opportunity, not proof that the whole system is lip-sync accurate. Validate real devices and cables.

References:
- https://www.hdmi.org/spec/hdmi2
- https://www.hdmi.org/blog/detail/189

## 2. Provider and catalog data services

### JustWatch

The current commercial page describes availability coverage across 1,500+ services and 140+ countries, more than 500,000 movies/shows, and partner data products. It says its API/data-export plans begin at €1,500/month, with API data refresh every four hours, while its embeddable widget is described as always up to date. It also states attribution requirements for public pages that display offer data.

These are vendor-published product claims and terms, not independent measurements of completeness or accuracy. The same page distinguishes API/data-export rights from the free widget. A free widget does not automatically confer a right to ingest, cache, transform, or redistribute the underlying dataset.

**Architecture consequence:** record supplier product mode, license scope, market/service scope, refresh SLA, attribution, caching rights and redistribution rights per adapter. Use the supplier's actual SLA instead of hardcoding one universal freshness threshold.

Reference:
- https://www.justwatch.com/us/JustWatch-Streaming-API

### Reelgood

The current Reelgood for Business documentation distinguishes:
- an API for real-time, consumer-facing per-title lookups;
- an S3 export for analysis/historical data, described as covering 300+ services and 25+ countries and refreshed up to twice daily.

The API and historical export do not provide the same query or temporal semantics. The stated coverage is vendor-published and not a directly comparable accuracy score against JustWatch.

**Architecture consequence:** model the adapter's delivery mode and freshness separately. A near-real-time title API cannot be treated as a historical availability dataset; a twice-daily export cannot be presented as real-time. Build a supplier-neutral record and retain the source observation time and ingestion time.

Reference:
- https://data.reelgood.com/api-docs/api-documentation/

### TMDB

TMDB distinguishes noncommercial developer use from commercial use and requires commercial licensing for commercial products.

**Architecture consequence:** no production dependency on an assumed free commercial TMDB entitlement. Add a metadata adapter only after the applicable license, attribution, caching, and redistribution scope is established.

Reference:
- https://developer.themoviedb.org/docs/faq

## 3. App platform integration precedents

### Apple TV app

Apple's integration materials explain that participating apps supply feeds, subscription registration/entitlement information, deep links, and Now Playing / playback information. Apple describes play links and resume-time handling for entitled VOD content.

**Architecture consequence:** use this as a precedent for what true provider integration looks like: metadata feeds plus entitlement plus playback reporting plus deep linking. It is not a client-side API that lets an unrelated app read every user's Apple TV/streaming subscriptions.

References:
- https://developer.apple.com/videos/play/tech-talks/509/
- https://help.apple.com/itc/tvpumcstyleguide/en.lproj/static.html

### Android TV / Google TV

Android's TV discovery documentation describes app integration and content discovery concepts. Implementations depend on platform version, app integration, device capabilities and supported discovery mechanisms.

**Architecture consequence:** treat Android TV / Google TV as an endpoint integration, not the canonical data store. Keep watchlists exportable and preserve capability distinctions across Android TV, Apple TV, browser, personal libraries and future Luminous hardware.

References:
- https://developer.android.com/training/tv/discovery
- https://developer.android.com/training/tv/get-started/google-tv

## 4. Leptos implementation baseline

The docs.rs current Leptos documentation reports version 0.8.23 and describes SPA, MPA, and progressively enhanced server-rendered application modes in the same framework.

**Architecture consequence:** begin with CSR for the local-only prototype and use a separate API boundary when licensed integrations arrive. Evaluate SSR/hydration when server-side catalog search, SEO, authenticated sync or TV/browser performance justify it. Do not introduce SSR infrastructure before it solves a measured product problem.

Reference:
- https://docs.rs/leptos/latest/leptos/

## 5. Consequences for our research programme

1. Keep provider capability, entitlement, offer availability, and playback observation separate.
2. Use HbbTV 2.0.5, DVB-I A177r8, ATSC A/300:2026, and HDMI 2.2 as distinct standards adapters / hardware capability work, not as one universal playback stack.
3. Store observed_at, ingested_at, source, market, offer type, supplier product mode, freshness, license and attribution requirements.
4. Use a per-source freshness policy. Daily, four-hour, twice-daily and per-request services are not interchangeable.
5. Do not scrape private provider endpoints or store third-party streaming passwords.
6. Do not claim better coverage than JustWatch/Reelgood until the same legally retained, frozen, per-market corpus demonstrates it.
7. Our near-term advantage should be user-owned state, truthful unknowns, privacy, portability, source transparency, local-library integration and a public adapter conformance suite.
