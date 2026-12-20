# Luminous Media — local-first prototype

**Status:** Experimental software prototype. Not a production streaming service.  
**Location:** Temporary home inside luminous-platform while a dedicated luminous-media repository is established.

Luminous Media is a viewer-controlled discovery and household media layer. The first prototype deliberately proves a small, honest slice:

- deterministic local catalog search plus a conventional BM25 baseline;
- evidence-aware external identifier resolution (verified, unverified, conflicted, ambiguous);
- local-only watchlist persistence;
- explicit unknown provider availability;
- a Rust core with unit tests for ranking and playback-handoff safety;
- a Leptos 0.8 web UI that can be adapted to remote/TV navigation.

It does **not** connect to real streaming catalogs, read subscriptions, proxy paid video, bypass DRM, or claim that an external app successfully played a title.

## Product boundary

The prototype separates work identity and editions, provider offer observations, provider capabilities, user-owned watchlist state, and explicit playback handoff.

An offer being listed as available is not proof that a household has an entitlement. The handoff contract requires a supported capability, a current offer, a matching market, an allow-listed HTTPS destination, and explicit user confirmation.

## Workspace

- crates/media-core/ — dependency-light domain types, deterministic search, and handoff admission.
- apps/web/ — Leptos client-rendered prototype.
- docs/ — product decisions and benchmark protocol.

## Development

Requires Rust, the wasm32-unknown-unknown target, and Trunk.

~~~bash
cd apps/luminous-media
cargo fmt --all -- --check
cargo test -p luminous-media-core
cd apps/web
trunk serve --address 127.0.0.1
~~~

To build the web app:

~~~bash
cd apps/luminous-media/apps/web
trunk build --release
~~~

The application stores only the watchlist IDs in browser local storage. It does not store account credentials, viewing history, or provider tokens.

## Current maturity

| Capability | Status |
|---|---|
| Local fixture search | Implemented in prototype |
| Deterministic ranking baseline | Implemented in Rust core |
| Local watchlist | Implemented in browser UI |
| Provider catalog adapters | Not implemented |
| Licensed availability data | Not implemented |
| Provider entitlement check | Not implemented |
| External playback handoff | Core admission contract only; no live adapter |
| TV remote focus QA | Not yet qualified |
| Android TV / Google TV package | Not implemented |
| Hardware picture/audio testing | Research programme only |

No SOTA, production readiness, provider coverage, or playback-quality claim is made.
