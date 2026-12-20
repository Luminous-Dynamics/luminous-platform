# Luminous Sovereign Network Appliance Stack v0.1

**Status:** proposed product architecture and research programme  
**Snapshot:** 2026-12-20  
**Related work:** [hardware candidate / profile PR #563](https://github.com/Luminous-Dynamics/luminous-platform/pull/563), [open-hardware ledger #71](https://github.com/Luminous-Dynamics/luminous-platform/issues/71), [vendor lifecycle and adapters #23](https://github.com/Luminous-Dynamics/luminous-platform/issues/23), [NET-OSI-001 #499](https://github.com/Luminous-Dynamics/luminous-platform/issues/499), [XAP #497 / PR #498](https://github.com/Luminous-Dynamics/luminous-platform/pull/498).

This is a product architecture proposal, not a claim that a Luminous network OS, firmware, hardware board, secure-boot path, radio, management adapter or field deployment is already implemented or qualified.

## 1. Product thesis

Build an **operator-sovereign network infrastructure platform**, not another closed router appliance and not a new packet-forwarding stack.

The product is a family of exact-hardware, exact-software network roles with one portable policy, evidence and lifecycle contract:

1. **Edge gateway / security appliance** — WAN, IPv4/IPv6 routing, firewall, VPN, segmentation, local services and failover.
2. **L2/L3 switch fabric** — VLANs, routing, QoS, LAG, multicast, telemetry and ASIC offload on platforms that have a supported switch abstraction and vendor SDK.
3. **Wireless access** — AP/controller functions, radio/regulatory inventory, roaming, airtime fairness and isolation as a separately qualified role.
4. **Field/remote edge** — low-power gateway, local-first services, cellular/satellite uplinks, repair/recovery and constrained energy budgets.

A BPI-R4 Pro 8X can be one candidate for the first role. It is not a substitute for a high-density 25/100/400GbE data-centre switch or an enterprise NGFW simply because its port labels include 10GbE. Hardware roles must stay explicit.

**Competitive thesis:** meet the useful performance envelope of the selected role, then outperform conventional appliances on transparent provenance, behavior verification, local resilience, repairability, change safety, evidence portability and owner control. Do not promise to beat every competitor on raw throughput or deep TLS/IPS inspection.

## 2. Paradigm shifts

### 2.1 From configuration acceptance to proven network behavior

A management API returning success is not a network outcome. A policy change is complete only when an independent observer verifies the declared postconditions:

- the correct endpoints and identities can communicate;
- forbidden endpoints cannot communicate;
- IPv4 and IPv6 behave according to the same declared policy;
- VLAN tags, routing, DNS and tunnel paths match the plan;
- the device stays reachable through a separate recovery/management path;
- the measured result is bound to the exact hardware, firmware, policy and test revisions.

The control plane should produce a **proof-carrying change receipt**: target identity, fresh pre-state, desired-state digest, authorization, compiled plan, applied actions, observed post-state, raw witness artifacts, verifier result, limitations and rollback/recovery state.

### 2.2 From one "secure boot" badge to component-complete trust

A router is a system of independently behavior-changing components. Inventory BootROM, fuses/keys, BL2, TF-A, U-Boot, kernel, rootfs, switch firmware, DSA driver/tagger, PHY firmware, Wi-Fi firmware/calibration, storage, recovery environment, power/reset controllers and debug paths.

For each component, expose separate states for source provenance, signature/authentication, measured state, anti-rollback, recovery, update owner and exact digest. Unknown is an output state, not an error to hide. A measured Linux kernel must not imply that an external switch or PHY firmware was measured.

### 2.3 From "open source" as a binary label to artifact-level openness

For an exact board revision, distinguish:
- board schematics, layout, Gerbers, BOM and manufacturing files;
- boot ROM/bootloader/TF-A/kernel/device tree and packages;
- switch/NIC/PHY/radio SDK, firmware and calibration;
- build scripts, feed snapshots, binary download locks and toolchains;
- installer/recovery tools and procedures;
- user interface, API, trademarks and commercial permissions.

Each artifact has a licence, source path, version/digest, reproducibility status, modification rights and distribution/white-label permissions. One proprietary blob does not make every GPL component proprietary; a GPL driver does not make the firmware blob redistributable.

### 2.4 From vendor fork to upstream-first, minimal delta

Prefer this lifecycle:

1. Pin the current upstream source revision and exact target support.
2. Identify what upstream already provides.
3. Keep the board-specific delta small, testable and separately licensed.
4. Submit generally useful fixes upstream.
5. Retain only necessary exact-board compatibility patches, with origin, reason, expiry/exit criteria and regression tests.
6. Re-evaluate the delta whenever upstream changes.

The reviewed BpiRouterOS v1.6.1 distribution uses OpenWrt 25.12.6, pins its feeds and includes an 87-file 8X board patch inventory. Its 41-file MxL862xx stack includes three patches labelled DO-NOT-SUBMIT. Current OpenWrt main at the reviewed commit already has Pro 8X/4E image/U-Boot/upgrade/network definitions, but still carries three MxL patches with DO NOT SUBMIT labels in the 6.18 patch tree. This is precisely why the profile pins all three baselines separately; it is not evidence that the switch path is physically qualified.

### 2.5 From cloud-dependent management to local-first operation

Cloud, AI, Mycelix/Holochain, remote identity and vendor APIs may improve fleet operations, but local packet policy and critical site services must continue when WAN, cloud, federation or AI is unavailable.

The router must be able to boot, enforce last-known-good signed policy, route local traffic, resolve local service names, expose a local recovery interface and preserve operator recovery authority without a cloud dependency. Cloud outage must not turn a local network into an unmanaged bridge or brick.

### 2.6 From a monolithic controller to independent evidence oracles

Use different tools for different claims:

- **Static model:** Batfish/PyBatfish on configuration dialects it actually parses.
- **Emulated topology:** Containerlab, FRR, Linux namespaces and netem.
- **Read-only runtime observation:** SuzieQ, gNMI Get/Subscribe and tested vendor adapters.
- **Physical behavior:** calibrated traffic generation, independent TAP/mirror and witness hosts.
- **Component appraisal:** TPM2/RATS/EAT only for components actually measured by a demonstrated hardware-rooted chain.

Do not combine these as majority-vote truth. Shared collectors, credentials, clocks, parsers and power supplies are common-cause dependencies. Disagreement or unobserved scope becomes indeterminate.

### 2.7 From throughput rankings to a Pareto frontier

Never reduce appliance quality to a single headline. Publish throughput and packet rate at each frame size, p99/p99.9 latency under load, loss, ACL/session count, VPN/inspection load, watts, joules per delivered GB, convergence, recovery time, component coverage, openness, support lifetime and repairability.

A device that forwards faster but leaks VLAN traffic, loses IPv6 policy during failover, cannot recover from a failed update or needs a cloud service for local operation is not a better appliance.

## 3. Proposed architecture

### 3.1 Four-plane appliance model

| Plane | Responsibility | Design constraint |
|---|---|---|
| Root of trust and recovery | Boot, component inventory, signed image/update validation, rollback, reset/recovery | Independent of application control; physical recovery remains possible |
| Control and policy | Interfaces, routes, ACLs, VLANs, DNS, VPN, QoS, identity, planned changes | Typed desired state; plan/apply separation; target- and pre-state-bound authority |
| Data | Linux networking, DSA/ASIC, PHYs, radios, queues and hardware offload | Deterministic fast path; no network or AI call in the packet path |
| Evidence | Receipts, telemetry, packet witnesses, build provenance, component appraisal and repair history | Separate source observation, model result, emulation, physical measurement and independent review |

Management, recovery, control and data paths are separate where practical. A control-plane fault must not remove the local out-of-band or physical recovery path.

### 3.2 Reuse the right platform for each role

**Embedded edge gateway:** start from upstream OpenWrt where the exact board and driver support are adequate. Reuse Linux, netifd, firewall4/nftables, DSA, hostapd/wpa_supplicant, FRR and supported packages. Do not fork the packet path or invent a new routing protocol. A small Luminous agent can expose the typed plan/apply/verify/evidence contract.

**x86 security gateway:** evaluate OPNsense/pfSense-class software and hardware acceleration for roles needing mature firewall/VPN/IDS services. Preserve the same policy/evidence contract, but use a separate platform adapter and matched tests.

**ASIC switch fabric:** use SONiC only on explicitly supported switch/ASIC platforms. SONiC's SAI abstraction enables multi-vendor ASIC support, but vendor SAI/SDK implementations may remain binary. A BPI MT7988/DSA device is not a generic SONiC platform.

**Management experience:** own the UI/API contract and preserve exportability. Do not make the platform depend on a proprietary vendor APK, closed API server or cloud-only controller. Local UI/API can be replaced without changing the policy model or firmware identity.

### 3.3 Change transaction

A high-impact network change follows:

**observe → model → plan → authorize → canary → apply → independently witness → commit or recover**

The authorization binds to:
- exact appliance identity and hardware revision;
- pre-state and configuration digest;
- exact desired-state/action digest;
- policy/profile revision and scope;
- actor, expiry, revocation state and risk class;
- recovery plan and independent verification requirement.

A timeout after a possible side effect is indeterminate, not failed/no-effect. Do not blindly replay non-idempotent operations. Keep the effect journal durable and customer-exportable.

### 3.4 Product ownership boundaries

- Exact device/component identity, physical ports, firmware and device test receipts belong to the hardware profile (#563).
- The exact site-wide interfaces, routes, tunnels, namespaces, IPv4/IPv6, DNS paths, enforcement points and unknown sets belong to NET-OSI-001 (#499), using the schema/template already introduced by XAP PR #498.
- Cross-layer dependencies, planes, authority and evidence relationships belong to XAP (#497/#498).
- Fleet vendor adapters and firmware lifecycle belong to #23; shared installed-package/advisory reconciliation and exact-image release admission belong to [SECOPS-001 #565](https://github.com/Luminous-Dynamics/luminous-platform/issues/565).
- Open-hardware artifact and repairability evaluation belongs to #71.

No one profile implies another is complete.

### 3.5 Composition with the existing deployable edge product

This is a **network-appliance architecture/profile**, not a second deployable fleet operations package. The product experience, NixOS composition, local status/diagnostics, offline operation, operator approval, effect boundaries and portable evidence workflow remain owned by [LP-PRODUCT-001 #301](https://github.com/Luminous-Dynamics/luminous-platform/issues/301).

The appliance plugs into the existing #301 product boundary:
- Nixward/luminous-edge compose the management and operator workstation environment; they are not replaced by another Nix deployment engine.
- OMSI maps device/profile/receipt evidence and admission; the hardware profile remains the exact board/software/physical qualification owner.
- Xenia supplies authenticated communications where available; local packet enforcement and local recovery cannot depend on Xenia, Mycelix or a cloud service being online.
- Sovereign Ops remains the operator/fleet experience where its maturity permits; this document does not introduce a second dashboard, monitoring suite, identity provider, evidence ledger, OTA updater or operations journal.
- The OpenWrt adapter is read-only first. Any later plan/apply/verify workflow reuses #23's vendor adapter capability registry and the existing broker/participant authority/effect boundary; no autonomous AI or firmware mutation is introduced here.

First demonstrator remains one controlled lab site, one NixOS host, one exact embedded Linux appliance target, local observer and independent receipt verifier. The network appliance profile contributes its exact hardware/firmware and network-behavior evidence. No production router, customer site, live critical-infrastructure mutation or autonomous rollout is in scope for this initial integration.

## 4. Product requirements that distinguish Luminous

### 4.1 IPv4/IPv6 behavioral parity

IPv6 is not a checkbox. Every feature that affects forwarding or security has a family-specific test:
- primary/backup WAN failure and upstream blackholes with carrier still up;
- DHCPv6-PD, RA, ND, default-route replacement and cleanup;
- VPN, segmentation, firewall and egress policy parity;
- DNS A/AAAA resolution plus real path reachability;
- recovery/failback without stale routes or temporary policy bypass.

A product without IPv6 failover may expose not_supported, but cannot claim full Multi-WAN parity.

### 4.2 DNS and encrypted-DNS policy honesty

Test UDP/TCP 53, DoT/DoQ (commonly port 853), and a frozen corpus of known DoH endpoints over HTTPS. Distinguish:
- blocked/redirected known endpoint;
- approved resolver;
- unknown encrypted DNS;
- arbitrary HTTPS tunnel.

Do not promise universal DoH blocking from a port-853 rule. Unknown DoH becomes indeterminate unless a tested egress allowlist or application-aware enforcement covers it. Fail closed only where the customer policy explicitly requires it and a safe local recovery path exists.

### 4.3 Identity-aware segmentation

Device names and MAC/IP addresses are identifiers, not proof of human or device identity. Where supported, test 802.1X/EAP, RADIUS, certificate-bound identity, WPA3, MACsec, device posture and VLAN/role assignment independently. Define safe behavior during RADIUS/IdP outage, certificate expiry and MAC spoofing.

### 4.4 Multi-WAN and overlay-network boundaries

Test carrier loss, upstream blackhole, DNS failure, latency/loss trigger, route convergence, session survival, failback and asymmetric paths. For WireGuard/Tailscale-style overlays, test route authorization and both directions of reachability: advertising a subnet route does not automatically prove that guest/IoT devices should be allowed to initiate traffic into other shared networks.

### 4.5 Repair and lifecycle

A product is not repairable because it has a UART header. Publish:
- exact spare parts and safe replacement procedure;
- board/PHY/SFP/radio identity before and after repair;
- factory recovery and image provenance;
- recovery time and recovery success by failure mode;
- which repairs invalidate calibration, keys, attestations or previous qualification receipts;
- end-of-support and migration/export path.

## 5. Competitive baseline

These are role-specific references, not a single league table.

| Reference | What it establishes | Correct comparison | Important caveat |
|---|---|---|---|
| OpenWrt | Flexible Linux-based embedded router ecosystem and board support | Edge routing, firewall, DSA, Wi-Fi, package/build lifecycle | Board support and a successful build do not prove the exact switch, PHY or firmware path |
| BpiRouterOS 1.6.1 | Product distribution on OpenWrt 25.12.6 with vendor-specific patches and UI | Exact 8X product features, firmware delta, usability, release/source closure | IPv4-only Multi-WAN failover, DoH bypass, bidirectional Tailscale subnet behavior and proprietary UI/API are documented product constraints |
| OPNsense | Mature firewall platform with gateway groups, failover, load balancing and policy routing | x86/edge firewall control-plane features and gateway behavior | Its own docs note dynamic gateways without a suitable family address cannot join gateway groups; exact IPv6 behavior still needs testing |
| Netgate 6100 | Vendor-published x86 gateway performance | Matched routed/firewall/IMIX/IPsec role | Published figures cite pfSense Plus 22.01; treat as dated vendor methodology, not a current independent lab result |
| MikroTik CCR2004-1G-12S+2XS | High-density optical router with 12×10G SFP+ and 2×25G SFP28 | Fiber aggregation, BGP, packet-size and IPsec envelope | Different port density, power/cooling and platform class from an 8X edge router |
| FortiGate 90G | Enterprise converged NGFW/SD-WAN with integrated security services | Threat-protection feature breadth and enterprise service comparison | Not a fair raw-throughput peer to a low-cost ARM board without matched security features |
| SONiC | Open NOS architecture with SAI and multiple ASIC platforms | Campus/DC switching, BGP, ACL, telemetry and ASIC lifecycle | Vendor ASIC SDK/SAI can still be proprietary; support is exact platform-specific |

### 5.1 Published datapoints, not Luminous results

- Netgate's 6100 page publishes 18.50 Gbps L3 iPerf3 and 6.08 Gbps IMIX, 9.93/2.73 Gbps firewall with 10k ACLs, and 1.77 Gbps / 552 Mbps IPsec. It identifies pfSense Plus 22.01 as the tested software. Freeze and repeat the same version/config/workload before ranking it against a Luminous result.
- MikroTik publishes a 12×10G SFP+ / 2×25G SFP28 port map and RFC2544-style Xena test tables. Its published routing row reports approximately 38.1 Gbps at 1518-byte frames and 6.07 Gbps at 64-byte frames; with 25 IP filter rules, the listed results fall to about 14.3 Gbps and 636 Mbps respectively. This is a strong demonstration of why feature load and packet size must be included.
- OPNsense documents multi-WAN gateway groups with failover/load balancing and policy routing. This is a useful feature benchmark for our gateway profile, not proof that all edge platforms behave identically.
- SONiC describes an open, containerized Linux NOS that uses SAI to program a vendor ASIC; the project notes that some vendor SAI implementations are binary.

### 5.2 How to outperform the SOTA credibly

Do not claim to surpass FortiGate on threat inspection or MikroTik on fiber port density with an ARM board. Aim to beat the matched class on a broader set of operator outcomes:

1. No silent degradation from IPv4 to IPv6.
2. Explicit, tested policy semantics for plaintext and encrypted DNS.
3. No configuration success without a witness for critical postconditions.
4. Full software and hardware component inventory, with unknown states visible.
5. Safe update/recovery with power-interruption testing.
6. Local operation during WAN/cloud/federation outage.
7. A usable export/migration path and open, customer-owned management plane.
8. Reproducible images and upstreamable fixes instead of an unbounded vendor patch delta.
9. Published repair time, spare/BOM data and support lifecycle.
10. A multi-axis Pareto frontier rather than cherry-picked vendor numbers.

### Security maintenance as a product capability

The OpenWrt package baseline must be maintained as a continuously reconciled supply-chain state, not a yearly kernel refresh. SECOPS-001 #565 owns the installed-package manifest, advisory feed reconciliation (including non-CVE fixes), production release block, expiring exceptions and post-update verification. A source branch with fixed commits is only source-level evidence; every built image needs an exact package manifest and digest. Proposed Luminous response targets are Critical 24 hours, High 72 hours and Moderate 14 days after confirmed product applicability.

## 6. Benchmark programme

All thresholds below are proposed engineering targets. They are not current measured results.

| Domain | Test design | Initial target |
|---|---|---|
| L2 forwarding | RFC 2544/2889-style full-duplex tests at 64/512/1518/1522/1526-byte frames, per port and direction | ≥99% of theoretical 1518-byte line rate on declared supported paths; ≥90% of theoretical 64-byte packet rate for the qualified offload profile |
| VLAN/segmentation | Full port-pair/VLAN matrix, tagged/untagged/PVID/QinQ, isolation controls and independent wire witness | Zero observed unauthorized delivery in the preregistered campaign; publish offered-frame denominators and capture integrity |
| L3 routing | IPv4/IPv6 routes, route scale, conntrack, ACLs, BGP/OSPF where supported | Publish route count, new sessions/s, established session ceiling, pps, p99/p99.9 and drops at each feature profile |
| Stateful firewall | 10/100/1,000/10,000 ACL/rule profiles; established and new sessions separated | ≥95% of matched reference throughput only with identical rules, state count, frame mix and hardware-offload state |
| NGFW/IPS | RFC 9411 methodology and NetSecOPEN corpus, with signatures, evasions, CVEs, malware and TLS inspection declared | Publish inspected throughput, true/false positives/negatives, concurrent sessions and CPU/thermal/power; no single headline score |
| IPsec/VPN | 64/512/1400/1518-byte frames; AES-GCM-128/256 and selected modern algorithms; 1/32/256 tunnels | Report per-algorithm throughput, pps, CPU, latency and watts; establish a realistic class target after first physical baseline |
| Multi-WAN | Carrier loss, carrier-up blackhole, loss/latency trigger, DNS outage, failover/failback, IPv4 and IPv6 separately | ≤3 s new-flow failover on the declared simple profile; all IPv6 scenarios match the declared IPv4 policy/SLA |
| DNS/encrypted DNS | Approved resolver, UDP/TCP 53, DoT/DoQ 853, frozen known-DoH endpoint corpus, unknown DoH and HTTPS tunnel controls | 100% of frozen declared cases meet policy; unknown encrypted paths stay indeterminate unless an explicit tested enforcement method exists |
| 10G PHY/SerDes | Both combo pairs; RJ45 and SFP+ independently; FEC/PCS/autonegotiation, direction, errors, retrains and thermal soak | Zero unplanned link-down/retrain in ≥10 minutes bidirectional load and five independent runs per frozen media tuple |
| Tail latency/QoS | Loaded latency and multi-tenant flows at 50/80/95% bottleneck load | Publish p50/p95/p99/p99.9 and fairness; initial local gateway target p99 ≤5 ms at 80% declared bottleneck load |
| Thermal/power | 2-hour sustained workload, ambient and component temperatures, calibrated wall power | ≤5% throughput degradation after thermal stabilization; publish idle/load watts and joules per successfully delivered GB |
| Local resilience | 24-hour isolation from WAN, cloud controller, public DNS and remote identity | 100% availability of declared critical local tasks; no cloud dependency for local enforcement or recovery |
| Updates/recovery | Interrupt power at every update state transition on a recoverable unit; verify previous/known-good slot | Every preregistered transition restores an authorized known-good state; publish recovery time and failures |
| Build supply chain | Two independent clean offline builders; exact sources/feeds/configs/patches/toolchain/firmware/UI locks | Matching SHA-256 for every declared critical artifact; no byte-identical claim without this test |
| Assurance | 3k/30k/300k hard-negative corpus tiers; ≥300 positive controls; held-out classes | Zero false accepts in each tier; exact one-sided 95% bounds and corpus limitations; positive-set false-reject upper bound ≤1% |

### 6.1 Statistical and comparison rules

- At least five independent runs per frozen performance configuration; randomized case order.
- Warm up for at least 30 seconds and measure steady state for at least 60 seconds.
- At least one million raw observations per scope before reporting p99.9.
- Preserve every run and raw samples; never average percentile values.
- Calibrate traffic generator, TAP, clocks and power instruments; measure generator bypass.
- Compare only the same role, hardware/firmware, packet mix, feature set, topology, security signatures and test method.
- Publish failed, skipped, unsupported and indeterminate results alongside passes.
- Zero observed loss or unauthorized frames is a finite-sample result, not an absolute proof.

## 7. Implementation roadmap

### Stage 0 — exact product and evidence baseline (current)

- Keep the BPI-R4 Pro 8X as an H0 candidate only.
- Maintain three software baselines: released upstream OpenWrt 25.12.6, pinned OpenWrt current-main snapshot and BpiRouterOS 1.6.1.
- Finish the profile schema/validator, component list, physical test list, software-only source audit and XAP/NET-OSI mapping.
- Record every software image and component digest before physical qualification.

### Stage 1 — upstream-first software MVP

- Build the exact 8X image from the pinned current-main commit in a clean tree.
- Capture all build inputs and separate any vendor patches not present upstream.
- Run host/source tests, patch-application checks and reproducible build checks without waiting on hardware.
- Submit generally reusable OpenWrt fixes upstream where appropriate; keep local patches minimal and exact.

### Stage 2 — policy and local management

- Implement a typed appliance capability manifest and read-only inventory API.
- Compile desired network policy to existing OpenWrt/netifd/nftables/FRR interfaces.
- Produce plan/apply/verify receipts and an independent witness result.
- Build local UI/API without dependency on a proprietary vendor package.

### Stage 3 — multi-oracle conformance

- Static configuration model, Containerlab/FRR emulation, runtime read-only observations, physical TAP/traffic test and independent component verifier.
- Map every result to exact profile/suite/test/config/software revisions.
- Add negative controls for stale routes, VLAN leakage, stale IPv6 state, DNS bypass, partial mutation and rollback.

### Stage 4 — hardware and site pilot

- Physical board/firmware/recovery qualification.
- Separate deployment-scope NET-OSI-001 profile and XAP assurance graph.
- Field pilot only after customer approval, radio/type-approval and ISP/service rights review, support/recovery runbook and independent review.

## 8. Decision gates and claim ceiling

| Evidence stage | What may be claimed | What may not be claimed |
|---|---|---|
| Source/schema/CI | Declared contracts and software tests pass at an exact commit | Board functionality, security certification or measured performance |
| Build/image artifact | Exact image was built from a pinned input set | Successful flash, boot or recovery |
| Emulation/static model | Modeled or emulated behavior under exact assumptions | Physical packet behavior or hardware-rooted integrity |
| Physical bench | Observed behavior for exact unit, firmware, topology, workload and interval | Universal security, fleet-wide support or whole-site completeness |
| Independent appraisal | The named measured components satisfy the named appraisal policy | Integrity of components not measured |
| Field/site qualification | Exact deployment/service passed the approved site profile | Support for other board revisions, regions, firmware or topologies |

The candidate remains draft_not_qualified; the BPI-R4 Pro 8X has no physical qualification result in this programme yet. A successful CI run validates software contracts only.

## 9. Sources and prior art

- [OpenWrt current main source tree](https://github.com/openwrt/openwrt) — the current-main snapshot in the profile pins commit cd4969f6e6867d1fe743af8c5cae6cf124bec559.
- [BpiRouterOS public source](https://github.com/BPI-SINOVOIP/bpirouteros) and [v1.6.1 release thread](https://forum.banana-pi.org/t/bpirouteros-1-6-1-official-version-released/28634).
- [BPI-R4 Pro manufacturer docs](https://docs.banana-pi.org/en/BPI-R4_Pro/BananaPi_BPI-R4_Pro).
- [OPNsense Multi-WAN docs](https://docs.opnsense.org/manual/multiwan.html) and [failover how-to](https://docs.opnsense.org/manual/how-tos/multiwan.html).
- [Netgate 6100 published performance](https://shop.netgate.com/products/6100-base-pfsense) (the page identifies pfSense Plus 22.01).
- [MikroTik CCR2004 specifications and test results](https://mikrotik.com/product/ccr2004_1g_12s_2xs).
- [FortiGate 90G series](https://www.fortinet.com/resources/data-sheets/fortigate-90g-series).
- [SONiC FAQ](https://github.com/sonic-net/SONiC/wiki/FAQ), [architecture](https://github.com/sonic-net/SONiC/wiki/Architecture) and [secure-boot design](https://github.com/sonic-net/SONiC/blob/master/doc/secure_boot/hld_secure_boot.md).
- [IETF RFC 9411](https://www.rfc-editor.org/rfc/rfc9411.html) for NGFW/NGIPS methodology.
- [NetSecOPEN](https://www.netsecopen.org/) for repeatable security feature benchmarking.
- [OpenConfig gNMI](https://github.com/openconfig/gnmi) for standard telemetry/configuration interfaces where implemented.
