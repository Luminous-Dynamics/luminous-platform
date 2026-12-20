# LNF receiver-delivery evidence ladder v1

**Status:** design-only contract extension to the LNF end-to-end run manifest. It does not implement a receiver inbox or prove a live network delivery.

## Why a separate ladder is required

The transport stack contains several different acknowledgements that answer different questions. A message may be accepted for retransmission by an intermediate custodian, delivered to a destination BP application agent, durably stored in a receiver inbox, processed by the application, or cause an external effect. Treating these as one boolean delivered status creates false-green recovery reports.

The manifest pins the exact Mycelix main-branch source revisions for:

- SignedAuthorityDeliveryEnvelope in mycelix-desci/src/core/src/authority_delivery.rs. This is the canonical sender-side signed envelope; the DTN adapter carries it as the opaque application payload.
- SignedAuthorityDeliveryAcknowledgement in mycelix-desci/src/core/src/authority_epoch.rs. This is an independently governed witness durable mirror-retention acknowledgement. It is not receiver inbox acceptance.

The existing Mycelix sender envelope must remain the message identity and hash namespace. The DTN adapter must not invent a second authoritative sender envelope.

## Ordered receipt states

1. bpv7_custody_accepted — next hop accepted custody/retransmission responsibility. This does not mean destination delivery.
2. bpv7_destination_application_agent_delivery — BPv7 presented the ADU to the destination application agent. This does not mean the application processed it.
3. receiver_inbox_durable_acceptance — receiver verified exact sender delivery ID/hash and durably committed the payload/inbox/dedupe record. Only now may it emit the receiver acceptance receipt.
4. application_processed_or_rejected — a named application handler committed a durable, idempotent outcome for the exact delivery ID/hash and operation ID.
5. external_effect_independently_verified — a domain-specific independent observer verified the intended external effect. This is optional and never inferred from earlier states.

## Non-negotiable invariants

- Transport is at-least-once. It is not exactly-once.
- The sender remains pending until a receiver acceptance receipt bound to the exact delivery ID/hash is verified.
- Same delivery ID and same hash returns the same persisted receiver receipt; same delivery ID and different hash is rejected.
- The receiver must commit its inbox/deduplication record before acknowledging acceptance.
- If an acknowledgement is lost after commit, a retry returns the exact stored receipt; it does not create a second durable application transition.
- If the receiver crashes before commit, it must not issue acceptance; the sender remains pending and retries/reconciles.
- BPv7 custody acceptance is not BPv7 destination-agent delivery.
- BPv7 destination-agent delivery is not application processing.
- Mycelix witness mirror-retention acknowledgement is not receiver application acceptance.
- Application processing is not evidence of an external physical/business effect.
- Expired or stale identity/revocation state during a partition is not silently treated as globally current. The declared offline authorization policy determines whether the item remains pending or is rejected.

## Required negative controls

RCPT-00 through RCPT-12 cover custody accept/reject/timeout; agent-delivery-only; durable inbox commit; crash after commit before ACK; same-hash and different-hash duplicate replay; processed and rejected application outcomes; external-effect non-promotion; disk-full before commit; stale key/revocation during partition; and sequence-gap hold/reconciliation.

## Benchmark gates (proposed, not measured)

- Zero receiver acceptance receipts before durable inbox/dedupe commit.
- Zero lost messages after the receiver durable acceptance point across process-kill/reboot tests.
- Zero duplicate durable application outcomes for the same operation ID.
- 100% same-ID/same-hash retries return the same stored receipt.
- 100% same-ID/different-hash attempts reject.
- Zero promotion from custody to delivery, delivery to application processing, or application processing to external-effect verification without corresponding evidence.
- Bounded inbox/outbox/journal growth, retention and expiry under disk pressure and long partitions.

## Ownership and implementation boundary

- Mycelix owns the signed sender envelope and application/authority semantics.
- kitsune2-transport-dtn owns the DTN adapter, durable receive journal and receiver transport/inbox integration work tracked by issues #7, #8 and #11.
- BPv7/BPSec and dtn7-rs/ION remain the transport/security implementations; LNF composes their actual capabilities and records the evidence boundary.
- The run manifest remains design_fixture_only. No receipt implementation, transport run, measurement, hardware qualification, field observation or production authorization is claimed by this PR.

## Reproduction

The exact-head workflow runs the Rust manifest validator against the checked-in profile and its pinned sources. A valid manifest means its structure, source pins and declared receipt semantics passed validation; it does not mean any network scenario was executed.
