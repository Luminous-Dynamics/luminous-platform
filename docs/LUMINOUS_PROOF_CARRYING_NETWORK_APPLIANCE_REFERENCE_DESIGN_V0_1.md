# Luminous Proof-Carrying Network Appliance — Reference Design v0.1

**Status:** research reference design; not a product implementation, PCB schematic, BOM, certification or deployment approval.  
**Date:** 2026-12-20  
**Related qualification:** [Network Appliance Qualification Profile v1](NETWORK_APPLIANCE_QUALIFICATION_PROFILE_V1.md)  
**Related hardware work:** [H0–H5 hardware portfolio PR #22](https://github.com/Luminous-Dynamics/luminous-platform/pull/22), [community receipt PR #58](https://github.com/Luminous-Dynamics/luminous-platform/pull/58), [network profile PR #563](https://github.com/Luminous-Dynamics/luminous-platform/pull/563)

## 1. Product thesis

Do not build another router dashboard or another OpenWrt fork and call it a revolution.

Build an **operator-sovereign, proof-carrying network appliance**: a gateway/switch whose behavior, changes, firmware lifecycle, recovery and performance can be independently inspected and reproduced. The appliance should make a network claim only to the level supported by its evidence.

The primary product differentiator is not a single headline throughput number. It is the combination of:
- deterministic packet forwarding and policy enforcement;
- hardware/software component identity and lifecycle provenance;
- observable network behavior, not merely accepted configuration;
- recoverable, owner-controlled updates and configuration changes;
- useful operation during WAN/cloud/control-plane loss;
- serviceable hardware with a public parts/BOM/support record;
- reproducible benchmarks and a receipt that binds results to an exact physical unit and firmware tuple.

The product must never imply that open-source host software automatically makes the switch ASIC, PHY, radio, BootROM or vendor firmware open or trustworthy.

## 2. Product family: separate roles rather than one impossible SKU

Three reference platforms should be developed and benchmarked independently.

| Reference platform | Intended role | Candidate baseline | What it proves | What it does not prove |
|---|---|---|---|---|
| **LNF Edge Gateway** | Household, clinic, school, small office and remote-site gateway | OpenWrt One 1 or a matched low-cost x86/ARM appliance | Local services, routing/firewall, recoverability, 1G/2.5G edge performance, offline operation | 10G switching, enterprise NGFW efficacy or hardware attestation unless specifically implemented |
| **LNF 10G Gateway/Switch** | Multi-gigabit site edge, aggregation and VLAN switching | BPI-R4 Pro 8X as an H0 candidate; matched x86/TPM2 alternative | 10G/2.5G physical dataplane, DSA/VLAN correctness, component firmware and energy | Secure boot, measured boot or complete component trust until physically demonstrated |
| **LNF Assurance Reference** | Engineering, attestation and verifier qualification | x86-64 with physical TPM2; later evaluate DICE/Caliptra/OpenTitan-compatible platforms | Measured-boot/event-log replay, quote freshness, verifier negative controls and update claims | Proof that a different ARM router or a switch ASIC is measured by the same chain |

No platform inherits another's test evidence. A TPM2 result on x86 is useful to validate the verifier and receipt contract, but it does not qualify the Pro 8X. An OpenWrt One recovery result does not qualify a 10G switching design.

## 3. Four-plane appliance architecture

### 3.1 Root-of-trust and recovery plane

This plane establishes the earliest possible chain of authority and a safe path back to known-good software.

Required capabilities:
- immutable first-stage trust anchor with documented key provisioning and lifecycle;
- authenticated boot of every mutable boot stage, kernel and root filesystem;
- versioned and protected anti-rollback state;
- hardware-backed identity and fresh attestation where available;
- signed recovery image and independently testable recovery entry point;
- serial/debug lifecycle policy, with production debug access controlled and documented;
- operator-visible boot failure and recovery reason;
- no destructive fuse programming as part of normal field updates.

Preferred architecture is a hardware root-of-trust plus a standard TPM2 or DICE-style identity/measurement path. Caliptra/OpenTitan-class components are research candidates, not assumed drop-in parts. The exact silicon integration, provisioning, root-key ownership, debug policy, manufacturing test and recovery boundaries must be documented for the selected SoC.

**Non-negotiable:** a vendor datasheet saying "secure boot supported" is not evidence that production keys are provisioned or enforcement is enabled on a specific board.

### 3.2 Control and management plane

This plane configures the network, but it does not get to define truth by itself.

Requirements:
- local management works without cloud access;
- explicit admin roles, scoped credentials, MFA where practical and break-glass recovery;
- typed, versioned desired-state configuration and deterministic validation;
- config diff, blast-radius and dependency analysis before mutation;
- management interfaces bound to dedicated zones/interfaces where feasible;
- interoperable management adapters such as OpenConfig/gNMI, NETCONF/RESTCONF, gNOI or vendor-native interfaces only when supported and independently tested;
- exportable configuration, logs and evidence, without requiring a proprietary account or paid cloud service;
- stable API semantics and explicit schema/version compatibility.

The control plane may calculate a plan; the deterministic executor enforces it. A UI acknowledgement or successful RPC is not a dataplane proof.

### 3.3 Data and forwarding plane

Keep essential forwarding deterministic and independent of the AI, cloud, ledger and central control services.

Separate and inventory:
- CPU/software forwarding path;
- switch ASIC/DSA path;
- NIC/SmartNIC/NPU offloads;
- Ethernet PHY, SerDes, retimers and SFP paths;
- Wi-Fi radio, calibration and firmware if present;
- hardware queues, buffer pools, schedulers and ACL/TCAM resources.

Use the most transparent programmable dataplane available for the selected product role. P4 and eBPF are useful where the exact target supports them, but neither is a universal replacement for fixed-function switching ASICs. Hardware offload must be demonstrated by counters/trace/effect, not inferred from a configured flag.

Any offload path must have a software fallback or a documented fail-closed limitation. Benchmark the same policy under software and hardware paths. A hardware path that silently changes ACL, VLAN, QoS or isolation semantics is a failure even if throughput increases.

### 3.4 Evidence and assurance plane

Treat evidence as a first-class interface, not a marketing PDF.

Each network change should emit a verifiable change receipt with:
1. exact device/unit and firmware inventory;
2. operator identity and scoped authority;
3. desired-state and action digests;
4. signed configuration diff and policy version;
5. captured pre-state;
6. executor and toolchain revision;
7. result/error and post-state;
8. independent packet/flow witness where applicable;
9. rollback/recovery result;
10. raw artifact references and SHA-256 digests;
11. explicit limitations, unknowns and untested paths.

Keep these assertions separate:

`ConfigAccepted` ≠ `DeviceStateObserved` ≠ `NetworkBehaviorVerified` ≠ `FabricContinuityQualified` ≠ `ComponentLifecycleQualified` ≠ `DeploymentAuthorized`.

The existing community hardware receipt is the canonical evidence envelope. This design defines network-specific test meaning and links to that contract; it must not introduce a second receipt format.

## 4. Proof-carrying change protocol

Every mutation of routes, VLANs, firewall, WAN policy, queues, firmware or management access must follow the same auditable state machine:

1. **Discover:** collect fresh device identity, current configuration and active component versions.
2. **Check authority:** validate the operator's role, target device, requested action, policy and expiry.
3. **Plan:** produce a deterministic diff, affected-path graph, blast radius, resource checks and rollback plan.
4. **Preflight:** verify management/recovery reachability, config backup, slot capacity, compatibility and maintenance window.
5. **Canary:** apply to one path/port/tenant where possible, then verify before wider rollout.
6. **Execute:** use one canonical executor; prohibit parallel ad-hoc writers.
7. **Observe:** compare requested configuration to realized device state and actual network behavior.
8. **Decide:** accept only when every required postcondition has evidence; otherwise stop or roll back.
9. **Seal:** store the receipt and evidence digests in the local audit store, with optional federated replication.
10. **Review:** permit independent replay, challenge and supersession without rewriting the historic result.

Unknown effect, stale pre-state, lost management reachability or an incomplete evidence path must block high-impact mutation. A compensating action is not automatically a rollback; recovery must prove the device returned to an authorized state.

## 5. Component-complete trust model

The trust graph is not just a chain of bootloaders. Any component that can alter forwarding, policy, identity, timing, packet observation or recovery is in scope.

Minimum inventory classes:
- BootROM, secure element/TPM, key storage and provisioning station;
- BL1/BL2, TF-A/BL31, U-Boot/UEFI, TEE and recovery loader;
- boot flash, eMMC/NAND, NVMe and storage-controller firmware;
- kernel, device tree, initramfs, rootfs, packages and host services;
- switch ASIC, SDK, DSA driver/tagger and switch firmware;
- Ethernet MAC/NIC, PHY, SerDes, SFP/optics and retimers;
- radio, Wi-Fi firmware, calibration/NVRAM and WED/offload engines;
- BMC/EC, watchdog, fan controller, power controller and board-management devices;
- debug/programming ports, factory scripts and service tools.

For each component, publish:
- manufacturer, part, hardware revision and role;
- firmware/version and exact digest;
- source/build provenance or vendor distribution metadata;
- signer identity and trust-store version;
- update authorization and compatibility rules;
- anti-rollback and revocation support;
- recovery procedure and last recovery test;
- measurement source and cryptographic binding;
- coverage state: measured, authenticated-not-measured, source-observed, vendor-documented, observed-only, unknown, not-supported or not-exercised.

Do not average component coverage into a "97% secure" score. An unmeasured switch firmware that can rewrite VLAN/isolation state is a critical gap regardless of how many boot components are measured.

## 6. Local sovereignty and graceful degradation

The appliance must remain useful when upstream infrastructure disappears.

Required local service contract:
- local routing and switching continue without cloud connectivity;
- locally hosted DHCP/DNS and declared critical services continue when WAN and public DNS fail;
- emergency management and recovery remain reachable through a documented local path;
- cached policy remains bounded, versioned and auditable;
- WAN failover distinguishes new-session recovery from preservation of existing sessions;
- remote identity/federation failure cannot silently disable local break-glass authority;
- AI diagnosis, update metadata mirrors and remote observability are optional dependencies, never required for packet forwarding.

LNF owns path selection, multipath, queueing, tenant fairness and end-to-end continuity semantics. The hardware profile owns the exact NIC/port/driver/firmware behavior and physical evidence. These domains compose through the existing run manifest and receipt rather than cloning models.

## 7. AI boundary: advisor, not packet-path authority

Symthaea may:
- explain anomalies and likely root causes;
- rank diagnostic hypotheses with confidence and abstention;
- suggest a route/queue policy change for operator review;
- detect drift between intended and observed state;
- generate a human-readable incident summary tied to evidence references.

Symthaea must not:
- sit in the essential per-packet forwarding path;
- self-authorize configuration or firmware mutation;
- convert missing evidence into a positive assurance claim;
- suppress a deterministic safety gate because a model predicts success;
- rewrite signed receipts or reinterpret historical evidence.

The deterministic policy engine and operator authority enforce the action; an independent observer checks the effect.

## 8. Repairability, procurement and governance

For every SKU, publish:
- board diagrams, connector pinouts, power and thermal limits;
- full critical component BOM with manufacturer part numbers and substitutions;
- licenses and source availability for firmware, drivers and tooling;
- firmware support horizon, vulnerability disclosure and update policy;
- recovery, reflash, reset and key-rotation instructions;
- replaceable modules, standard connectors, spare-part and repair pathways;
- known proprietary or undocumented components;
- manufacturing origin and jurisdictional constraints where relevant;
- total cost model: hardware, power, support, spares, downtime, backhaul and migration.

A public CAD file does not establish repairability if critical chips are BGA-only, firmware is unavailable, or the board cannot be recovered after a failed update. Measure repair time and parts availability, not only whether a device can be opened.

## 9. Benchmark programme

The appliance programme is product-profile-specific:

- **Forwarding:** RFC 2544 style throughput, frame loss, latency and packet-rate sweeps.
- **Switching:** RFC 2889 style address learning, forwarding/filtering, VLAN and LAG behavior.
- **Security gateway:** RFC 9411 and applicable NetSecOPEN methodology with the actual security features enabled.
- **QoS:** loaded p50/p95/p99/p99.9 latency, fairness, queue drops, CAKE/fq_codel and optional DualQ/L4S only where supported.
- **Resilience:** WAN carrier loss, upstream blackhole, route convergence, local service during 24-hour WAN isolation, update power loss and recovery.
- **Assurance:** freshness, cross-device/replay rejection, wrong signer, wrong target, rollback and incomplete component coverage.
- **Energy/thermal:** idle watts, watts under each profile, joules per successfully delivered GB, sustained heat and throttling.
- **Repairability:** service time, replacement part availability, recovery time and successful return to a verified baseline.

Initial acceptance targets are in the linked network profile and must remain targets until measured. Use per-port and per-direction packet rates, explicit frame/FCS/IFG accounting, calibrated traffic generators, external wire evidence and exact firmware tuple binding. Compare against commercial products only on matched feature sets and traffic profiles.

No single weighted score should hide a VLAN leak, false acceptance, bad recovery path, excessive p99 or unsupportable component. Publish the Pareto frontier and all failed/indeterminate tests.

## 10. Cross-layer and deployment assurance integration

This reference design composes, rather than replaces, two canonical Platform workstreams:

- [SECURITY-OSI-001 #497](https://github.com/Luminous-Dynamics/luminous-platform/issues/497) and [XAP architecture deliverable #498](https://github.com/Luminous-Dynamics/luminous-platform/issues/498) define the cross-layer assurance plane over the seven OSI layers and ITU-T X.805. **Do not invent an eighth OSI layer.** XAP owns the cross-layer security dimensions, management/control/end-user plane separation, common-cause dependencies, authority and evidence relationships.
- [NET-OSI-001 #499](https://github.com/Luminous-Dynamics/luminous-platform/issues/499) defines exact-scope L2/L3 deployment assurance: all interfaces/routes/tunnels/namespaces, IPv4/IPv6, resolver paths, enforcement points, management plane, completeness and unknowns.
- This appliance profile owns the exact physical product/SKU, hardware revision, firmware and component identity, port map, switch/PHY dataplane, physical VLAN/route behavior, power/thermal, update and recovery evidence.

Recommended composition is:

`Exact device/component evidence` → `Deployment-scope L2/L3 inventory and policy (#499)` → `Cross-layer assurance graph (#497/#498)`.

The arrows indicate evidence dependencies, not automatic promotion. A fully inventoried router does not prove the deployment has no hidden route, namespace or DNS bypass. A complete deployment inventory does not prove that the physical switch actually enforces its declared VLAN membership. XAP must preserve both limitations.

This reference design does not create another network stack, firewall, policy engine, device inventory, fleet manager, authorization system or evidence ledger. It composes the existing owners and keeps the hardware qualification receipt separate from deployment and cross-layer assurance claims.

## 10. Security and interoperability standards to align with

- **TCG TPM 2.0 and DICE:** device identity, measured state and hardware-backed evidence where supported.
- **IETF RATS (RFC 9334), EAT (RFC 9711), and EAT measured components (RFC 10013):** evidence generation, appraisal and relying-party semantics.
- **NIST SP 800-193:** platform firmware resiliency—protect, detect and recover.
- **The Update Framework (TUF) and SUIT manifests:** update metadata, rollback/freeze attacks, target binding and constrained-device update descriptions.
- **OpenConfig/gNMI and NETCONF/RESTCONF/gNOI:** interoperable management surfaces where exact adapters are implemented.
- **SONiC/SAI and P4:** reference architectures for network OS and programmable dataplane boundaries; applicability depends on actual ASIC/platform support.
- **eBPF verifier and Linux networking APIs:** safe, constrained host-kernel extensions; not proof that NIC/switch hardware offload preserves the same semantics.
- **RFC 2544, RFC 2889, RFC 9411 and NetSecOPEN:** profile-appropriate performance and security evaluation.

Standards alignment is not a certification claim. Record exact versions, options, deviations and component applicability.

## 10.1 Multi-oracle assurance strategy

Compose established tools by claim rather than building another network controller:

- **Batfish/PyBatfish** for static reachability and ACL analysis on configuration dialects it supports. Static-model results are conditional on complete, correctly parsed configurations and cannot establish ASIC/PHY behavior.
- **Containerlab + FRR + Linux namespaces/netem** for emulated routing, convergence, protocol and failure scenarios. Label all outputs emulated.
- **SuzieQ and OpenConfig gNMI read operations** for read-only runtime observations where the exact adapter/platform is supported. Bind observation time, adapter, parser, source and freshness; do not assume support for the BPI board.
- **Physical TAP + generator + witnesses** for actual packet behavior on a frozen physical path.
- **TPM2/RATS/EAT appraisal** for device/component measurements only where a hardware-backed chain exists and each component's coverage is explicit.

There is no majority-vote truth. Independent paths must be checked for shared collector, clock, credentials, parser, power and control-plane dependencies. If two observations share the same failure domain, they are correlated evidence. Disagreement or unknown coverage means indeterminate.

## 11. Candidate roadmap and decision gates

| Gate | Deliverable | Candidate work |
|---|---|---|
| R0 — Requirements | threat model, product role, operator contract, hardware register | LNF edge / 10G / assurance reference profiles |
| R1 — Desk qualification | source/BOM/firmware inventory, port map, support horizon | OpenWrt One, BPI-R4 Pro 8X, x86+TPM2 |
| R2 — Lab bring-up | known-good boot image, recovery, calibrated generator and tap | no destructive provisioning; no WAN exposure |
| R3 — Network behavior | L2/L3/VLAN/QinQ/LAG, routing, QoS and failover test receipts | exact model/board revision and firmware tuple |
| R4 — Lifecycle | secure boot, updates, rollback, power interruption and recovery | every component that can change forwarding |
| R5 — Assurance | fresh quote, event log replay, coverage vector, negative corpus | hardware-backed root of trust proven on exact SKU |
| R6 — Independent reproduction | external replay of artifacts and selected physical negatives | independent lab and operator review |
| R7 — Deployment authorization | site-specific risk approval and rollback/maintenance plan | separate from maturity and benchmark results |

A platform can pass the forwarding gate while failing assurance, and vice versa. Maintain separate disposition by product profile; do not hide one failure behind another profile's evidence.

## 12. Near-term engineering decision

1. Keep BPI-R4 Pro 8X at H0_CANDIDATE until exact hardware and physical behavior are inspected.
2. Use x86-64 + physical TPM2 as the verifier/measured-boot development reference.
3. Retain OpenWrt One as the lower-speed recovery/local-edge reference.
4. Do not buy hardware until the exact board revision, shipping kit, local availability, firmware updates, recovery path and budget are checked.
5. Make the physical test receipt and profile the unit of truth; do not call a device "qualified" by feature checklist alone.

## 13. Claim ceiling

This is a reference architecture proposal. It does not establish a selected hardware design, final BOM, electrical/thermal design, performance, security certification, hardware root-of-trust, physical test result or deployment approval.
