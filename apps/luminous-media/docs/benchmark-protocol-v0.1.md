# Luminous Media Benchmark Protocol v0.1

**Status:** Proposed protocol; baseline implementation is intentionally small.  
**Date:** 2026-12-20

## 1. Rules

1. Freeze datasets, splits, adapter snapshots, and hardware configurations before comparison.
2. Report p50/p95/p99, sample counts, confidence intervals, and failure rates.
3. Keep synthetic, vendor-provided, licensed, and real-user data partitions separate.
4. Never claim provider coverage from unlicensed scraping or from a vendor marketing number.
5. Never call a launch intent successful playback.
6. Do not call a simulated result a hardware measurement.
7. Preserve the deterministic baseline even after adding Symthaea.

## 2. Discovery benchmark

Build versioned corpora at 10k, 100k, and 1M work/edition records. Include exact titles, aliases, localized titles, spelling errors, transliterations, remakes, same-title works, seasons, episodes, cuts, remasters, live events, short ambiguous queries, and natural-language multi-constraint queries. Include missing, stale, contradictory, and wrong-market availability observations, plus non-Latin titles and diacritics.

Compare exact lookup, the prototype lexical baseline, BM25/Tantivy, licensed catalog search, and optional Symthaea-assisted ranking.

Report Recall@5/@20, Precision@5/@20, MRR, NDCG@10, pairwise entity-resolution precision/recall/F1, false merges, abstention/ambiguity rate, p50/p95/p99 latency, memory footprint, index build time, and update cost.

### Initial targets

| Metric | Target |
|---|---:|
| Cached search p95 at 100k records | ≤ 300 ms on named reference hardware |
| Cold search p95 at 100k records | ≤ 1.0 s |
| Recall@20 | ≥ 95% on curated title-query set |
| Entity-resolution pairwise F1 | ≥ 99% |
| False merges in adversarial fixture | 0 |
| Search result determinism | 100% identical for identical corpus/query/version |
| Index freshness after accepted update | p95 ≤ 60 s for local catalog updates |

These are goals. They are not current measurements.

## 3. Availability benchmark

Ground truth must be legally retainable and keyed by title/edition, country, provider, offer type, and observation time.

Report precision, recall, unknown rate, stale rate, source-to-display age, and source outage behavior separately by provider and market. A stale record must not be counted as current correctness. An unavailable response from an adapter must not silently mean the title is unavailable.

Targets on supported/licensed sources:
- precision ≥ 99%;
- recall ≥ 95%;
- unknown status retained rather than guessed;
- zero false claims of account entitlement;
- freshness target no tighter than the supplier's documented service level.

## 4. Handoff benchmark

Test provider/device/OS matrices for supported deep links: target resolution, app not installed, provider login required, expired link, market mismatch, unexpected redirect, unsupported content type, and cancellation by user.

Target correct destination resolution ≥ 99.5% within the declared support matrix. Report app launch and playback start as separate outcomes. The latter requires provider-authorized telemetry or direct first-party player evidence.

## 5. Personal state benchmark

Use multi-client fixtures with offline edits, concurrent edits, crashes, export/import, account recovery, deletion, and revocation. Report semantic round-trip, conflict rate, acknowledged-write loss, sync p50/p95, and cross-profile access violations.

Targets:
- 100% semantic round-trip on versioned fixtures;
- zero silent loss of acknowledged writes;
- zero cross-member disclosure in negative controls;
- revocation prevents new disclosure once observed by the relevant replica.

## 6. Recommendation benchmark

Compare popularity, provider editorial, BM25, deterministic weighted scoring, and Symthaea-assisted rankers. Split by person/household, not interaction row. Freeze test sets and do not tune thresholds on them.

Report NDCG@10, Recall@20, pairwise user preference, diversity/intra-list similarity, novelty, long-tail exposure, constraint violations, explanation factuality, and profile deletion/isolation.

Only claim an improvement when the confidence interval and held-out evaluation support it. A 10% relative NDCG@10 improvement over the best simple baseline is an ambition, not a precondition for shipping the product.

## 7. TV and hardware benchmark

Use named devices, firmware, source generator, HDMI cable, picture mode, panel hours, ambient light, instruments, and calibration records.

Measure black level, contrast, blooming, near-black detail, peak and sustained luminance at 1/10/25/50/100% windows, EOTF tracking, tone mapping, clipping, HDR highlight roll-off, SDR/HDR color accuracy and color volume, viewing-angle shift, screen uniformity, response time, overshoot, 24p cadence, motion interpolation artifacts, input-to-photon latency, frame pacing, VRR range, chroma and format negotiation, A/V sync, audio intelligibility, loudness behavior, lip-sync through the HDMI chain, power, thermal behavior, standby power, firmware support, and repairability.

Calibrated average ΔE2000 ≤ 2 is a candidate target, but report the patch set and uncertainty. Never infer picture quality from a simulated scene alone.

## 8. Reproducibility receipt

Every run should bind:
- run ID, timestamp, protocol version and dataset fixture digest;
- code commit and binary digest;
- hardware/firmware/driver and display mode;
- adapter and provider capability manifest version;
- network trace and catalog snapshot;
- raw observation artifact digest;
- algorithm and parameter version;
- result calculation, pass/fail rule and uncertainty;
- evidence class: simulated, software-measured, hardware-measured, provider-reported, or user-asserted.

A receipt binds the evidence object; it does not prove the underlying measurement instrument was calibrated or the external source was truthful.

## 2.1 Ranking baselines in the prototype

The core now exposes two intentionally separate offline baselines:

1. search() — a small deterministic lexical matcher with exact/prefix/title weighting.
2. ranking::bm25_search() — a conventional field-aware BM25 implementation with configurable k1, b, and title-term boost.

Neither is a state-of-the-art claim. Both operate on the same caller-supplied catalog snapshot. Compare them against BM25/Tantivy, provider/editorial rankings where licensed, and Symthaea-assisted ranking using the same queries, corpus and split.

Before making a BM25 comparison:
- freeze tokenization and normalization behavior;
- freeze k1, b, and title boost on development data only;
- report p50/p95/p99 query latency and memory for the index/corpus;
- report Recall@5/@20, MRR, NDCG@10, pairwise relevance judgments and diversity;
- keep ambiguous identity candidates and abstentions in the evaluation instead of scoring a wrong merge as a successful match.

## 2.2 Identity-resolution baseline

The core exposes identity::resolve_identifier():
- exact identifier namespace/value lookup only;
- a single cross-verified record may resolve uniquely;
- source-reported or unknown evidence remains unverified;
- conflicted evidence stays conflicted;
- multiple matching records remain ambiguous;
- title/year similarity never creates an identifier match.

Measure identifier coverage, source-reported-to-cross-verified upgrade rate, false merges, false splits, ambiguous/abstention precision, and correction latency by source namespace. The first hard gate is zero false automatic merges in the adversarial fixture, not maximum match coverage.
