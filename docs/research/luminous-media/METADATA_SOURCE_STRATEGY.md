# Luminous Media — Metadata and Availability Source Strategy

**Snapshot:** 2026-12-20  
**Status:** Research / proposed sourcing policy  
**Purpose:** Build a commercially realistic metadata spine without conflating catalog metadata with streaming availability or entitlements.

## 1. The sourcing problem

A movie/TV aggregator needs several different kinds of data. No single data source supplies all of them under one license:

- title/work/edition identity;
- descriptive metadata and people/credits;
- artwork and images;
- regional provider availability and prices;
- user-specific subscription entitlement;
- playback deep links and progress.

A source that provides metadata is not automatically a source of streaming availability. A source that lists a subscription offer does not prove that an account has entitlement. A provider's app deep link does not prove playback succeeded.

## 2. Candidate source evaluation

| Source | Useful scope | License / terms snapshot | Operational limits | Recommendation |
|---|---|---|---|---|
| Wikidata | Open work identifiers and structured metadata for films, TV, people, countries and relations | Structured data is CC0 | Public WDQS has request/time limits and comparatively low SLO; new QLever-backed WDQS v2 is rolling out | Strong bootstrap spine; prefer periodic/bulk ingestion and local indexes over live user-facing SPARQL |
| TVmaze | TV shows, episodes, people, schedules and TV-specific metadata | Public API is CC BY-SA; commercial use is possible under the license with attribution and ShareAlike compliance | Free API: at least 20 calls / 10 seconds / IP; 60-minute HTTP cache; best-effort service. Startup tier lists CC BY, 40 calls / 10 seconds / API key, 99% SLA and $250/month | Good TV-only pilot if attribution and ShareAlike obligations are acceptable; legal review before combining adapted data with proprietary catalogs |
| JustWatch | Global streaming availability, offers, prices and deep links | Paid API/export and a separate free embeddable widget have different terms | Commercial API page lists 1,500+ services / 140+ countries, from €1,500/month, four-hour refresh; widget described as always up to date | Best candidate to evaluate for availability once product demand/funding exists; free widget is not permission to build an ingested dataset |
| Reelgood | Per-title real-time availability and historical availability exports | Commercial data products / contract | API: per-title consumer lookups; S3 export: 300+ services / 25+ countries, refreshed up to twice daily | Request terms/pricing and evaluate on a fixed corpus; keep API and S3 export as different source classes |
| TMDB | Movie/TV metadata and artwork | Free API for noncommercial use with attribution; commercial projects require a commercial license | Commercial price not published in the FAQ; no SLA stated there | Do not depend on the free developer key for a commercial product; request a commercial quote before integrating |
| OMDb | Movie/TV metadata and posters | Legal terms limit contributions to personal, noncommercial use and prohibit building a business/index without written authorization | API key/patron access | Do not use as a commercial catalog source absent written permission |
| EIDR | Audiovisual work/edition identity and registry identifiers | Registry and data-access terms must be evaluated separately | Not a complete consumer metadata or availability service | Use as an identity crosswalk where registration/lookup rights are available; do not treat an identifier as a title catalog |

## 3. Current Wikidata Query Service transition

Wikidata announced general availability of its new WDQS v2 backend, built with QLever, in December 2026. The legacy WDQS v1 endpoint is expected to remain available during the transition until 30 June 2027.

The current Wikimedia technical guidance describes the public query service as a production service with an intentionally lower SLO: 95% availability and update lag below 10 minutes as a target. Public query guidance also documents a 60-second query timeout, per-client processing-time limits, query error throttling, and a five-parallel-query limit in the user manual. These limits can evolve and must be rechecked before deployment.

**Decision:** use Wikidata as an offline/bootstrap metadata source, not as the synchronous backend for every search keystroke. Evaluate WDQS v2, preserve the ability to switch endpoints, identify the query backend/version, cache responsibly, and build a local index. Do not bulk scrape or overload the public query service; consider data dumps or a separately operated query/index service for sustained scale.

References:
- https://www.wikidata.org/wiki/Wikidata:Licensing
- https://www.wikidata.org/wiki/Wikidata_talk:SPARQL_query_service/WDQS_backend_update
- https://wikitech.wikimedia.org/wiki/Wikidata_Query_Service/Technical_interactions
- https://www.mediawiki.org/wiki/Wikidata_Query_Service/Implementation

## 4. Proposed bootstrap sequence

### Phase A — synthetic and open-data foundation

1. Keep the synthetic fixture catalog as the deterministic test baseline.
2. Define canonical local Work IDs and Work Edition IDs independently of external source identifiers.
3. Import a narrow Wikidata slice for a declared set of films and series; preserve QIDs and source revision/observation metadata.
4. Use TVmaze only for TV-specific pilot enrichment where the team can comply with CC BY-SA attribution and ShareAlike requirements.
5. Do not ingest OMDb contributions for commercial use without written permission.
6. Keep images/artwork out of the first ingestion sprint; image rights differ from structured metadata rights.

### Phase B — identity crosswalk

For each Work / Edition, store external identifiers separately:
- namespace;
- identifier value;
- source;
- observation/revision;
- evidence class;
- license/source attribution;
- verification status.

Do not auto-merge by title and release year alone. Remakes, regional titles, cuts, dubs, live events and episodes require edition-aware resolution. Ambiguous candidates should remain unresolved until corroborated.

### Phase C — commercial availability

1. Build a provider-neutral offer schema and fixture corpus first.
2. Request commercial terms from JustWatch and Reelgood.
3. Compare both suppliers on the same versioned US title/edition fixture and a second market before choosing.
4. Record exact source freshness, offer type, price, market, attribution, cache/redistribution rights, and deep-link support.
5. Keep user entitlement as a separate provider-authoritative signal. It is never inferred from the offer record.

### Phase D — local-first data service

- Periodically ingest licensed/open metadata into a local index.
- Use async refresh workers and backoff/retry for source APIs.
- Preserve raw source response digests when license terms permit retention; otherwise retain only permitted provenance fields and source references.
- Keep field-level lineage: title, release year, language, runtime and image can come from different sources with different terms.
- Make source corrections/retractions and metadata conflicts first-class events.
- Provide per-source health, freshness and license-expiry monitoring.

## 5. Field-level provenance model

A metadata property should not be a bare value. It should be represented as a value plus source evidence:

- canonical work/edition key;
- property name;
- normalized value;
- source ID and record ID;
- source revision or observation time;
- ingestion time;
- source/license identifier;
- attribution requirement;
- confidence/evidence class;
- conflict/retraction state.

This avoids the common failure mode where one source supplies a poster, another supplies a title, another supplies an availability flag, and the application loses track of which terms govern each field.

## 6. Benchmark implications

The benchmark corpus must contain source-specific labels and legal rights metadata. Report:
- identifier coverage by namespace;
- work/edition resolution precision and recall;
- false merge and false split rates;
- metadata field completeness by source;
- conflict rate and correction latency;
- source update lag;
- source outage impact;
- ingest cost per 1,000 records;
- license/attribution conformance failures (target: zero).

Never compare source coverage by a vendor's top-line service or country count alone. Compare the same works, editions, markets and observation dates.

## 7. Research references

- TVmaze API terms, endpoints, caching and public rate limits: https://www.tvmaze.com/api
- TVmaze public and paid API plans: https://www.tvmaze.com/api/plans
- TVmaze user API is a distinct premium account-data surface: https://static.tvmaze.com/apidoc/
- Wikidata structured-data licensing: https://www.wikidata.org/wiki/Wikidata:Licensing
- Wikidata Query Service v2 announcement: https://www.wikidata.org/wiki/Wikidata_talk:SPARQL_query_service/WDQS_backend_update
- Wikidata Query Service operational limits / SLO: https://wikitech.wikimedia.org/wiki/Wikidata_Query_Service/Technical_interactions
- WDQS implementation and public query limits: https://www.mediawiki.org/wiki/Wikidata_Query_Service/Implementation
- JustWatch commercial API / widget terms: https://www.justwatch.com/us/JustWatch-Streaming-API
- Reelgood data products: https://data.reelgood.com/api-docs/api-documentation/
- TMDB commercial use FAQ: https://developer.themoviedb.org/docs/faq
- OMDb terms: https://www.omdbapi.com/legal.htm

## 8. Decision

Start with a local index over synthetic fixtures plus a small CC0 Wikidata slice. Add TVmaze as an optional TV enrichment adapter only after verifying ShareAlike consequences. Do not purchase JustWatch/Reelgood data until a product pilot demonstrates need and the available budget supports it. Do not rely on TMDB's noncommercial key or OMDb's personal-use terms for a commercial Luminous product.
