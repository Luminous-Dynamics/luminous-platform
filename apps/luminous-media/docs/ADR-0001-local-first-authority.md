# ADR-0001: Local-First State and Explicit Provider Authority

- **Status:** Accepted for the prototype
- **Date:** 2026-12-20

## Context

A unified streaming interface is only trustworthy if it distinguishes catalog data, market availability, user entitlement, playback authorization, playback observation, and personal state.

Commercial providers control their subscription entitlements and protected playback paths. A user controls their watchlist and private preferences. A catalog source may report an offer, but that report does not prove that a particular account can play it.

## Decision

1. The first prototype is useful without a backend, provider credentials, AI service, DHT, or new hardware.
2. The watchlist is stored locally in the browser and is not transmitted.
3. Provider capabilities have three explicit states: supported, unsupported, unknown.
4. An availability observation has independent availability and freshness states.
5. External playback is only prepared for an explicitly supported capability, a current offer, matching market, valid HTTPS URL, and exact allow-listed host.
6. Prepared external handoff always requires a visible user confirmation.
7. A prepared handoff is not a playback-success receipt.
8. Raw viewing history is not published to a public DHT.
9. Symthaea may propose intent/rankings; it cannot manufacture availability, entitlement, or action authority.
10. Symtropy simulation cannot establish physical display, audio, or network performance.

## Consequences

The MVP can ship useful discovery and personal organization before commercial data contracts or platform partnerships exist. The product will initially show unknown availability rather than inventing integrations. Provider adapters and encrypted synchronization can be added behind explicit contracts later.

## Rejected alternatives

- Scrape private provider endpoints or request third-party passwords: rejected for security, contractual and reliability reasons.
- Proxy paid subscription video through a universal player: rejected without provider licensing and DRM authorization.
- Require Holochain or Symthaea for basic search/watchlist: rejected as unnecessary runtime coupling.
- Optimize recommendations for watch time: rejected in favor of explicit viewer intent and satisfaction.
