# Network Appliance Qualification Profile v1

**State:** research profile and proposed test plan; no physical board or appliance has been qualified.  
**Created:** 2026-12-20  
**Primary candidate:** BPI-R4 Pro 8X, recorded as H0 only in the hardware portfolio.  
**Receipt:** reuse the existing community hardware test receipt; this document does not define a competing receipt or maturity system.  
**Parent work:** [Community hardware qualification PR #58](https://github.com/Luminous-Dynamics/luminous-platform/pull/58), [open-hardware gateway issue #71](https://github.com/Luminous-Dynamics/luminous-platform/issues/71), [Connectivity Commons gateway issue #61](https://github.com/Luminous-Dynamics/luminous-platform/issues/61), [firmware assurance PR #55](https://github.com/Luminous-Dynamics/luminous-platform/pull/55).

## 1. Product thesis: prove the network, not the configuration

A network appliance is not merely a Linux host with Ethernet ports. It is a coupled system:

1. **Physical forwarding:** switch ASIC, CPU/NPU path, NIC, PHY, optics, radio and board routing.
2. **Policy and control:** L2/L3 configuration, firewall, routing, QoS, multi-WAN, management and recovery.
3. **Component lifecycle:** BootROM, bootloader, OS, switch/PHY/Wi-Fi firmware, provisioning, signing, rollback and recovery.
4. **Evidence:** independent packet observation, component identity, test provenance, calibrated measurements and operator-authorized action records.

The central shift is from “the API accepted the configuration” to **“the exact device demonstrably produced the intended network behavior, under the declared policy, and an independent observer can verify it.”**

The product-family and hardware requirements are detailed in [Luminous Proof-Carrying Network Appliance — Reference Design v0.1](LUMINOUS_PROOF_CARRYING_NETWORK_APPLIANCE_REFERENCE_DESIGN_V0_1.md). That reference deliberately separates edge gateway, 10G gateway/switch and measured-boot assurance roles rather than pretending one candidate SKU satisfies all three.

These must remain separate claims:

- ConfigAccepted
- DeviceStateObserved
- NetworkBehaviorVerified
- FabricContinuityQualified
- ComponentLifecycleQualified
- IndependentlyReviewed
- DeploymentAuthorized

None implies the next. The device does not become trusted because the management API reports success; an LLM recommendation, signed JSON receipt or popular community report cannot authorize deployment.

## 2. Why the BPI-R4 Pro 8X is a candidate, not a selection

The hardware register records this board as H0_CANDIDATE and not authorized. Vendor documentation lists an MT7988A, 8 GB DDR4, 8 GB eMMC, 256 MB SPI-NAND, two 10G SFP+/RJ45 combo pairs, four 2.5G RJ45 LAN ports, one 1G RJ45 LAN port and one 1G FPC LAN connector. Each combo pair is mutually exclusive; the two members cannot be used simultaneously. Physical connector population, board revision and actual port routing still require inspection.

Upstream OpenWrt has a distinct Pro 8X image recipe and builds BL2 and BL31/U-Boot artifacts for eMMC, SD/MMC and SPI-NAND paths. This establishes a build composition, not the secure-boot state of a retail unit. MediaTek documents secure-boot and image-verification capabilities in its MT7988 bootloader family, but this does not prove that a specific BPI-R4 Pro 8X has production keys provisioned, a fuse-anchored trust root, anti-rollback, measured boot or authenticated recovery.

The MxL862xx switch is a separate trust and behavior boundary. fwupd 2.1.10 added MxL862xx support, and LVFS records a Pro 8X MxL86282 update with trusted payload/metadata flags. The firmware is proprietary. The exact CAB and payload bytes, metadata snapshot, target GUID, installed version, signer policy, driver compatibility and rollback behavior still require validation on a physical unit. A trusted distribution path is useful evidence, not measured runtime state.

A concrete failure makes the board valuable as a regression target, but the upstream history must be described precisely:

- OpenWrt issue #25979 reported same-VLAN host-to-host ARP failure on tagged MxL862xx DSA user ports on the Pro 8X even though each host could reach the router's VLAN interface. The report covered VLAN 70 and VLAN 250 and used separate physical hosts.
- An **earlier proposed patch variant** was physically tested by the issue author on a Pro 8X on 2026-10-26: the reported VLAN 70 bidirectional case, VLAN 50 tagged case and untagged LAN case worked, and ASIC configuration was inspected on three ports. This is evidence for that earlier patch variant and test subset only.
- PR #26882 merged on 2026-11-25 a narrower fix to management-tag handling (management-tag removal constrained to the intended management VID). Its description says the final integrated revision was built for a BPI-R4 Pro 4E. It explicitly listed shared VLAN-aware egress/mixed-tag handling as a separate follow-on patch at that time.
- Follow-up discussion records a case with an outer 802.1Q tag and inner 802.1ad tag whose egress handling required a later patch revision; hardware testing of that QinQ case was still pending in the cited discussion. The final merged management-tag fix must therefore not be described as a general QinQ or mixed tagged/untagged fix.

**Qualification interpretation:** the issue was closed and a relevant management-tag fix merged, and an earlier patch variant had some physical 8X testing. Neither fact proves the exact current OpenWrt mainline commit + 8X board + MxL firmware tuple passes the complete DSA matrix. Reproduce the original failure class and test mixed tag modes independently on the exact tuple.

## 3.1 Machine-readable component trust inventory

The profile's `trust_inventory` is an exact per-component ledger, not just a list of claims. Each row binds component ID/class/criticality, manufacturer/part/revision, firmware name/version/digest, source URI, provenance, signature/update, anti-rollback, recovery, measurement and coverage state. Unknown values remain explicit; no component inherits the host OS's signature or measurement claim.

The initial BPI-R4 Pro 8X inventory includes BootROM, BL2, BL31/U-Boot, OS, MxL862xx switch firmware, DSA driver/tagger, Ethernet PHY, SFP/port mux, optional radio/WED firmware, boot storage, and watchdog/power/debug. The current MxL firmware row records the LVFS trust-metadata path but deliberately leaves the exact installed firmware digest null until a physical device's CAB/payload and running version are verified.

The validator rejects duplicate/missing component IDs, false "measured" or "verified on device" promotions without evidence, and absent rollback/recovery/measurement declarations. This inventory is a desk-research baseline, not a physical bill of materials.

## 3. Component scope: the switch is part of the computer

The component inventory must include, at minimum:

- SoC BootROM and key/fuse state;
- BL2, BL31/TF-A, U-Boot, TEE if present and boot-media variants;
- eMMC, SPI-NAND, SD boot/recovery media and partition layout;
- kernel, device tree, root filesystem, packages and immutable image identity;
- MxL862xx switch firmware, DSA driver, tagger, bridge offloads and hardware tables;
- every Ethernet PHY, SFP module, retimer/mux and combo-port path;
- radio module, calibration tables, Wi-Fi firmware and WED/packet offload firmware if installed;
- watchdog, reset path, power controller, EEPROM and any board controller;
- UART/JTAG/debug access and factory provisioning path;
- external WAN modem/ONT/Starlink Ethernet adapter where included in a deployment profile.

For each component, record identity, firmware version and digest, source/release, license, signer/metadata state, update path, rollback behavior, recovery path, measurement source, and coverage state. Use the existing receipt and firmware-assurance contracts. Do not create a new “secure appliance percentage.”

The coverage vocabulary is deliberately non-collapsible:
- measured;
- authenticated but not measured;
- source-observed;
- vendor-documented;
- observed only;
- unknown;
- not supported;
- not exercised.

A component that can rewrite forwarding state, downgrade firmware, change port isolation or alter the boot path is security-critical even if the operating system is measured.

## 4. Qualification topology

Use an isolated testbed with:
- the exact DUT and a photographed/private-recorded hardware identity;
- two independent traffic-generator hosts, one on each side of the forwarding path;
- witness hosts on every relevant access port and VLAN;
- passive Ethernet TAPs or a validated mirror path at ingress and egress;
- an out-of-band serial/recovery console;
- a separate verifier/evidence collector;
- synchronized clocks and an append-only evidence archive;
- a calibrated power meter and temperature probes for physical energy/thermal claims.

First test the generator-to-generator bypass path. The traffic source, receiver, NICs, cables, optics and intermediate links must exceed the intended offered load. A saturated generator or observability path invalidates the DUT result.

Host packet captures alone are insufficient for VLAN-tag qualification where NIC hardware offload can remove or reconstruct VLAN headers. Observe the wire with a TAP, or disable/account for offloads and disclose the observation point.

No public or production network is involved in the initial qualification. Do not perform destructive fuse programming. Do not flash a different bootloader family during initial discovery. Physical power interruption requires a recoverable or sacrificial unit and an approved recovery procedure.

## 5. Mandatory test suites

### 5.1 Identity, source and configuration

- Verify board model, PCB revision, SoC stepping, memory, storage, switch, PHY, radio and port map.
- Capture bootloader versions, boot medium, flash layout, OpenWrt release/commit, build configuration and full package inventory.
- Pin kernel, device tree, switch/PHY/radio firmware, driver and package digests.
- Capture interface capabilities, link modes, flow-offload state, IRQ/RSS mapping, CPU governor, thermal state and port pairing.
- Reproduce the same declarative configuration after factory reset and restore.
- Mark every unavailable identity or component as unknown; do not infer it from a family datasheet.

### 5.2 Switching and VLAN regression

- Same-VLAN unicast, broadcast, multicast and ARP between every relevant port pair; include VLANs without a gateway SVI.
- Tagged/tagged, tagged/untagged and untagged/PVID ingress/egress permutations on every DSA user-port role.
- Multiple concurrent VLANs, cross-VLAN isolation, port isolation, MAC learning/FDB ageing/moves/flush and table pressure.
- 802.1Q single-tag, 802.1ad single-tag, 802.1Q outer + 802.1ad inner QinQ, and reverse order only where the exact driver/hardware claims support.
- Runtime VLAN protocol changes, DSA tagger management-tag insertion/removal, LAG membership/failover, bridge offload toggles and reboot persistence.
- Port link flap, SFP hotplug, combo-port media change, FEC/PCS and autonegotiation.
- Repeat critical cases after switch firmware update/rollback and kernel/DSA driver changes; freeze each exact tuple as a separate run.

The #25979 failure signature is specifically reproduced if the router's VLAN interface is reachable but two authorized hosts on distinct switch ports cannot resolve ARP and exchange frames within the same tagged VLAN. The earlier 2026-10-26 8X report applies only to the then-current proposed patch variant and its reported test subset; it does not qualify the later merged PR #26882 revision. A pass requires actual wire-level tag preservation and host-to-host delivery for every declared permutation. Cross-VLAN unauthorized delivery must remain zero. Record the exact patch/commit and whether it contains the separate QinQ/mixed-tag follow-on.

### 5.3 Routing, firewall and multi-WAN

- IPv4 and IPv6 route correctness, ARP/ND, DHCP/DHCPv6, DNS relay, RA and PMTU.
- Stateful firewall behavior, source validation, ACL ordering, NAT and conntrack behavior.
- Fragmentation, asymmetric flows, many independent five-tuples and connection churn.
- WAN loss, WAN recovery, upstream blackhole, DNS failure, default-route change and gateway restart.
- Failover with new sessions and existing sessions reported separately; do not claim seamless session continuity unless measured.
- Management-plane access from authorized and unauthorized zones.
- Local service reachability when all WAN links and external DNS are removed.

### 5.4 Security and lifecycle

- Enumerate BootROM to mutable boot stages and recovery paths.
- Verify key hierarchy, key provisioning, secure-boot enforcement and anti-rollback on the physical board.
- Test unsigned, modified, wrong-key, wrong-device and stale-but-signed images on recoverable hardware.
- Verify the actual MxL firmware update metadata/payload, target identity, installed version and driver compatibility.
- Test wrong-device firmware, altered bytes, downgrade, interrupted update and recovery.
- Capture hardware-backed, nonce-fresh measured-boot evidence where the exact board supports it; replay event logs independently.
- Explicitly disclose switch, PHY, radio, offload and recovery components not measured by the root-of-trust chain.

A QEMU/software TPM result may validate protocol handling and negative fixtures; it cannot pass a physical root-of-trust gate.

## 6. Benchmark targets and how to compare

Targets below are **proposed gates**, not measured results. They apply only when the feature and hardware path are present in the profile.

| Dimension | Initial target | Required reporting |
|---|---|---|
| 1518-byte L2 forwarding | At least 99% of theoretical line rate per full-duplex tested port | Per-port and aggregate, loss, latency, direction and topology |
| 64-byte L2 forwarding | At least 90% of theoretical packet rate for an ASIC-offloaded switching profile | Mpps, CPU, queue drops and loss |
| Routed/firewall throughput | At least 95% of the matched reference under the same enabled features | IPv4/IPv6, ACL count, NAT, connection count and packet mix |
| Latency | p50/p95/p99/p99.9 at 50%, 80% and 95% offered load; target no more than 5 ms p99 for the declared local gateway profile | Empty-path baseline, jitter, loss and queue state |
| Unauthorized VLAN delivery | Zero packets in the preregistered negative corpus | Wire capture digest and witness matrix |
| WAN failover | At most 3 s for new sessions in the declared simple failover profile; stretch target 1 s | Recovery CDF, packet loss and old/new session behavior |
| Local continuity | 100% of critical declared local tasks remain available during a 24 h WAN-isolated run | Explicit service task denominator and power assumptions |
| Thermal stability | Less than 5% throughput degradation across a 2 h sustained run | Ambient, sensor location, fan/airflow and CPU/ASIC state |
| Power efficiency | Report idle W and joules per successfully forwarded GB for every feature profile | Throughput, latency, loss and measurement boundary |
| Update/lifecycle | All invalid-target, corrupted, unauthorized and prohibited rollback attempts rejected | Exact payload, metadata, key, target and recovery evidence |
| Assurance verifier | Zero false acceptance across at least 3,000 hard negatives; no more than 1% false rejection across at least 300 positives | Frozen corpus digest, class coverage, toolchain and independent oracle |

Performance results must use RFC 2544 forwarding methodology where appropriate and RFC 2889 switching methodology. Use RFC 9411 and NetSecOPEN methodology only for a genuine inline NGFW/NGIPS profile with the relevant security features enabled. TRex and DPDK DTS are possible traffic-generation/test orchestration tools; pin exact versions and preserve independent wire observations.

Do not create a single scalar SOTA score. Maintain a Pareto frontier across throughput, tail latency, loss, threat efficacy, energy, component coverage, recovery time, repairability and total cost of ownership. No throughput gain can compensate for a VLAN leak, invalid update acceptance or unrecoverable boot path.

### Wire-rate normalization

Use the same frame-size accounting for every comparator. The frame size includes destination MAC through FCS; add 8 bytes for preamble/SFD and 12 bytes for the inter-frame gap to obtain the on-wire denominator. For each direction, theoretical packet rate = link_rate_bits_per_second / (8 × on_wire_bytes). For this reference, on_wire_bytes = Ethernet frame bytes (destination MAC through FCS) + 20 bytes (8-byte preamble/SFD + 12-byte IFG). 802.1Q adds 4 bytes and a second tag adds another 4 bytes. These are mathematical line-rate ceilings, not measured results or generator guarantees.

| Link rate | 64-byte frame | 1518-byte untagged | 1522-byte 802.1Q | 1526-byte QinQ |
|---|---:|---:|---:|---:|
| 10GbE | 14.881 Mpps | 812.744 kpps | 810.636 kpps | 808.538 kpps |
| 2.5GbE | 3.720 Mpps | 203.186 kpps | 202.659 kpps | 202.135 kpps |
| 1GbE | 1.488 Mpps | 81.274 kpps | 81.064 kpps | 80.854 kpps |

Report achieved packets/s and Mbps separately, per port and direction. A port advertised as 10GbE does not establish aggregate switch-fabric capacity. For full-duplex tests, publish both directions independently and aggregate only when the topology drives all relevant interfaces simultaneously. Account for VLAN tags when defining frame-size profiles; a 1518-byte untagged frame and a 1522-byte 802.1Q frame are distinct test sizes.

### Beyond headline throughput: the competitive benchmark

Luminous should not claim to beat an enterprise ASIC firewall on raw inspected throughput. The credible objective is to move the comparison frontier across behavior correctness, evidence quality, recovery, local autonomy, repairability and efficiency while remaining competitive on the required network profile.

| Dimension | Industry reference | Luminous target | How the result is made credible |
|---|---|---|---|
| Raw routing/firewall | Netgate 6100 vendor tests; FortiGate 90G vendor matrix | Match or exceed only under a matched feature/traffic profile; do not compare raw routing to NGFW inspection | Pin software release, ACL/session count, frame mix, method, per-port topology and independent generator |
| High-density fiber routing | MikroTik CCR2004: 12×10G SFP+ + 2×25G SFP28 | Compete on transparent cost/energy/serviceability for a smaller 10G edge role, not raw port density | Compare BGP scale, IPsec, traffic mix, wattage and failure recovery separately |
| L2/VLAN semantics | Commercial and open switch platforms | Zero unauthorized VLAN frames; 100% of declared allowed port/VLAN cases behave as specified | Wire TAP, all port-pair cases, QinQ/PVID negative controls, exact DSA/firmware tuple |
| Change correctness | Typical management API returns success/failure | No high-impact change is successful until an independent behavior witness confirms postconditions | Pre-state, action digest, operator authority, canary, packet witness, rollback and receipt |
| Component assurance | Secure-boot/TPM feature claims | 100% of behavior-changing components named; uncovered items remain explicit | BootROM, switch, PHY, radio, recovery and debug inventory, not just OS SBOM |
| Update recovery | Vendor update process | Every preregistered interruption point recovers to an authorized known-good state on a recoverable sample | Power cut at each state transition; raw console/slot/firmware records; independent restore check |
| Local resilience | Enterprise SD-WAN/cloud-managed appliances | 100% critical local task availability during a 24-hour WAN-isolation trial | Remove all WAN, cloud controller, public DNS and remote identity; verify LAN services directly |
| Energy and heat | Vendor TDP or idle power | Minimize joules per successfully delivered GB at matched p99/loss/feature set | Calibrated wall power plus packet counters and temperature; never compare TDP to measured watts |
| Repairability | Warranty/support and replaceable modules | Publish time-to-recover, spare availability, BOM/part substitution and end-of-support | Repeat repair/reflash tasks with independent operators and published manuals |
| Evidence reproduction | Vendor benchmark PDFs | A second operator/lab can reproduce selected claims from immutable receipts and raw artifacts | Digests, test revision, calibration, topology, exact hardware ID and limitations |

The novel competitive metric is not a single score: publish a Pareto frontier with axes for throughput, p99/p99.9 latency, loss, watts/joules per delivered GB, recovery time, policy conformance, evidence completeness, component coverage and repairability. A throughput gain cannot compensate for a VLAN leak, false update acceptance or unrecoverable device.

### Security advisory and package-lifecycle gate — source snapshot 2026-12-20

OpenWrt published four GitHub Security Advisories on December 19, 2026: two for `procd`, one for `ustream-ssl`, and one for `iwinfo`. The two `procd` advisories differ in prerequisites: one abuses forged kernel uevents from a compromised non-root process retaining CAP_NET_ADMIN; the High-severity advisory abuses unprivileged `hotplug.*` ubus callers and environment variables. Neither is an unauthenticated Internet exploit by itself. The ustream issue needs an on-path attacker with a trusted-CA certificate for a mismatched host; the iwinfo issue needs radio-range beacon flooding plus an administrator-triggered scan. The iwinfo advisory documents stack corruption/crash, not demonstrated code execution. These are package-level source advisories, not proof of compromise or proof that a particular flashed BPI-R4 Pro 8X image contains the vulnerable package. The release profile binds exact source package revisions and requires an installed-image package manifest before a device-level exposure statement is made.

| Package / advisory | BpiRouterOS 1.6.1 public source package | OpenWrt 25.12 fixed package | Current-main fixed package | Profile assessment |
|---|---|---|---|---|
| `procd` / GHSA-mj72-jhc6-x82j | `2026.03.13~58eb263d-r1` | `2026.03.13~58eb263d-r2` | `2026.12.14~e9c33ebe` | Source range affected; actual image manifest not captured |
| `procd` / GHSA-prm4-4v9v-r56r | Same base version / r1 | Same base version / r2 | Same current-main build | Source range affected; exact exposure depends on hotplug caller path and privileges |
| `ustream-ssl` / GHSA-w2jm-pvcf-5gwp | `2026.03.01~99f1c0db-r1` | `2026.03.01~99f1c0db-r2` | `2026.12.16~56be6cb4` | Source range affected; selected libustream variant/image manifest not captured |
| `libiwinfo` / GHSA-43f3-wqwg-9588 | `2026.05.26~66bdd1a07189-r1` | `2026.12.16~fddb8642` | `2026.12.16~fddb8642` | Source range affected; `CONFIG_PACKAGE_iwinfo=y` in 8X config, but image manifest not captured |

The vendor's v1.6.1 source pins OpenWrt 25.12.6. The public patch inventory has no specific backport for these advisories. The source package versions therefore sit below the fixed release boundaries. This is a **release-blocking source-baseline finding**, not a claim that a currently deployed router has been inspected or compromised.

Exact stable-branch backports are available:
- `procd`: [25.12 commit 5299b4c](https://github.com/openwrt/openwrt/commit/5299b4cf6ea646515f92b23bd01167ff835d4f29) — hotplug environment filtering, kernel-only uevent validation and DEVNAME path restrictions.
- `ustream-ssl`: [25.12 commit 7f9fa5f](https://github.com/openwrt/openwrt/commit/7f9fa5fa0fb6f50fd2553288aec826434db6421e) — do not transmit queued HTTP data after TLS peer hostname rejection.
- `libiwinfo`: [25.12 commit b0bd558](https://github.com/openwrt/openwrt/commit/b0bd55820215ecef8677cee9447219ea806ec4fc) — bound scan-result buffers and validate HE/EHT element lengths.

The pinned OpenWrt current-main snapshot already carries fixed package source revisions. That makes it a better security source baseline than the vendor 1.6.1 source snapshot, but it remains a development branch and is not a production-qualified image. The upcoming 25.12.7 stable release is the preferred stable rebase point once it is published; do not assume a release exists before verifying it.

OpenWrt announced on December 8 that stable-series security maintenance ends when the next major release is published (currently expected February 2027), with one stable series plus main maintained. The advisory wiki list is no longer maintained and some security fixes have no CVE; Luminous therefore needs both GitHub advisory and upstream non-CVE change tracking.

**Luminous release gate proposal:**
- Bind an exact installed package manifest to the image SHA-256, source/feed lock, exact board/PCB revision and package build metadata.
- Block production release with unresolved affected High/Critical packages in the image. Moderate issues require applicability analysis, mitigation, explicit owner acceptance and expiry.
- Proposed remediation targets: Critical 24 hours, High 72 hours, Moderate 14 days from confirmed product applicability. These are Luminous engineering targets, not promises about the upstream OpenWrt volunteer project.
- Reconcile package versions again after flashing/updating. Source-only checks do not prove installed image state.
- Every source advisory is either fixed, not applicable with evidence, or explicitly accepted with an expiring exception; no silent carry-forward.

### Multi-oracle assurance: no single source of truth

Use independent evidence sources with different epistemic ceilings. Do not combine them by majority vote and do not let one oracle promote another:

| Oracle | Candidate tooling | What it can establish | What it cannot establish |
|---|---|---|---|
| Static configuration model | Batfish/PyBatfish | Reachability, ACL/filter behavior, route/policy changes and modeled failure scenarios for supported configurations | Actual ASIC/DSA/PHY behavior or a device not represented by the parser/model |
| Emulated topology | Containerlab + FRR + Linux namespaces/netem | Repeatable control-plane, protocol, route convergence and seeded-failure behavior | Physical forwarding, RF, power, thermal, secure boot or exact switch silicon |
| Runtime read-only observation | SuzieQ, gNMI Get/Subscribe, vendor read-only APIs | Observed interfaces, routes, neighbor state, counters, config and telemetry where an exact adapter supports them | Independent wire behavior, complete inventory by itself, or mutation authority |
| Standardized management state | gNMI/gNOI/gRIBI where supported | Capability discovery and operational state; operation-specific management evidence | Realized packet behavior from an RPC acknowledgement; mutation without separate authorization |
| Physical wire witness | Traffic generator + TAP/mirror + witness hosts | Actual sampled frame delivery, VLAN tags, loss, throughput, latency and failover on the exact physical path | All possible flows or universal zero-risk guarantees |
| Component assurance verifier | TPM2/RATS/EAT path where implemented | Fresh device-bound measurements and appraisal for components actually measured | Integrity of omitted switch/PHY/radio/offload/recovery components |

**Composition rule:** static model → emulated experiment → runtime read-only observation → physical witness → independent appraisal, as applicable to the claim. This is a set of distinct evidence edges, not a required linear pipeline for every task. A static model may be run before a hardware candidate exists; physical tests may challenge the model; an independent verifier assesses component measurements. A disagreement, unenumerated dependency, stale observation or unsupported parser state produces an indeterminate result, not a vote.

For BPI-R4 Pro 8X specifically:
- Batfish is a candidate only for configuration dialects it demonstrably parses. Do not assume it parses OpenWrt UCI, MediaTek DSA state or MxL ASIC tables.
- Containerlab/FRR is an emulated control-plane oracle, not a BPI board simulator.
- SuzieQ supports multiple vendor NOS and Linux, but this profile does not claim BPI-R4 Pro 8X/OpenWrt adapter support until tested.
- OpenConfig gNMI/gNOI/gRIBI are conditional on device capability. gNMI Set and gRIBI are not read-only observation operations and require separate authority.

The machine-readable assurance-oracle inventory binds each candidate oracle to its evidence class, prerequisites, limitations and forbidden claim promotions.

### 10G downshift and recovery semantics

The vendor guide documents a 10G copper-to-slower-peer transition as a known issue for the 8X and recommends restarting the router in that case. The Luminous test therefore distinguishes (a) unplanned flaps during steady-state traffic from (b) planned link renegotiation after a peer changes speed. Record the negotiated rate, FEC/PCS, time to link-up, error counters and whether a reboot is required. The initial target is recovery within 10 seconds without a full appliance reboot; if the exact PHY/driver tuple cannot do that, record a failed/unsupported capability rather than hiding the limitation.

### Independent Pro 8X performance observation: baseline only

A May 18, 2026 hands-on review used a vendor image explicitly named for the BPI-R4 Pro 8X. It reports 2.5G-port iperf3 results around 2.3 Gbps send / 2.2 Gbps receive, and 10G copper/fibre results around 9.2 Gbps send / 5.0 Gbps receive with apparent flapping. The same setup reports approximately 11 W idle / 13 W loaded and SoC temperature below 55 °C under stress-ng/passive cooling.

These numbers are **not a formal benchmark**: the reviewer calls the iperf3 test “hardly scientific”; the article does not fully specify NIC/server hardware, exact per-port aggregation, MTU, stream count, FEC/PCS, link negotiation, duration, repeated-run variance, power-meter calibration or ambient temperature. It used a vendor demo image that the reviewer explicitly would not run in production. It predates later upstream support/cleanup. The figures must not be compared directly with Netgate, FortiGate or MikroTik vendor results.

The useful engineering signal is the reported directional asymmetry and instability on the 10G paths. The profile now includes a separate physical test that exercises each SFP+/RJ45 combo member independently, captures negotiated speed/FEC/PCS and link counters, runs bidirectional traffic for at least ten minutes, and fails on any unplanned link flap. The reported power/thermal figures are only sanity-check context; they are not acceptance results.

Source: [Interfacing Linux, May 18 2026](https://interfacinglinux.com/2026/05/18/banana-pi-r4-pro-build-guide-and-setup-ft-forbidden-openwrt/).

### Statistical confidence and repeatability

The proposed false-accept/false-reject gates are empirical campaign targets, not security guarantees. For zero observed events in (n) independent Bernoulli trials, the exact one-sided 95% upper confidence bound is:

[
p_{upper}=1-0.05^{1/n}
]

| Campaign | Trials | Allowed false accepts | One-sided 95% upper bound if zero observed |
|---|---:|---:|---:|
| Initial hard-negative campaign | 3,000 | 0 | 0.0998% |
| Higher-assurance campaign | 30,000 | 0 | 0.00999% |
| High-assurance research campaign | 300,000 | 0 | 0.000999% |

The 3,000-fixture target therefore supports only a corpus-specific upper bound near (10^{-3}) under independence assumptions. It does not mean the deployed system has a 0.1% real-world false-accept rate. Correlated, duplicated or adaptively selected fixtures reduce the effective evidence. Publish distinct threat classes, per-class counts, fixture generator/version, corpus digest, held-out scenario families and mutation/differential coverage.

For positive controls, require at least 300 intended-legitimate cases and compute the exact one-sided upper bound for false rejections. To substantiate a bound of at most 1% with exactly 300 trials, zero false rejections are needed; if a rejection occurs, increase the sample and recompute the bound instead of rounding the point estimate.

For performance:
- Run at least five independent repetitions per frozen configuration, randomize case order, and include at least 30 seconds warm-up plus 60 seconds steady-state measurement.
- Preserve each run, raw latency samples, per-port/per-direction counters, instrument uncertainty and a confidence interval.
- For p99.9 latency, collect at least one million observations per declared aggregation scope to obtain roughly 1,000 tail observations. Publish p50/p95/p99/p99.9 for each run; do not average percentiles across runs.
- Invalidate a run when the generator/testbed saturates, configuration or firmware drifts, clock/capture integrity fails, instruments are unstable, or raw evidence is missing.

For packet loss and VLAN isolation, report offered-frame denominators per frame size, port, direction, VLAN and case. “Zero observed unauthorized frames” must include the number of negative-control frames, independent wire observation point, capture integrity and positive controls. Finite zero-event samples are not proof of absolute zero risk.

### Industry comparators

- **OpenWrt One 1:** open-source branch-edge/recovery reference with an MT7981B dual-core A53 at 1.3 GHz, 1 GB DDR4, one 2.5GbE plus one 1GbE port, Wi-Fi 6, NAND plus a normally write-protected NOR recovery bootloader. It is valuable for recovery/repair and lower-speed edge comparisons, not a 10G peer.
- **Netgate 6100 / pfSense Plus:** a useful commercial 10G/2.5G port-layout and gateway-performance comparator. Netgate publishes two 10G SFP+, four discrete **unswitched** 2.5G ports and two 1G combo ports. Its page reports 18.50 Gbps L3 iperf3, 6.08 Gbps L3 IMIX, 9.93 Gbps firewall iperf3 with 10k ACLs, 2.73 Gbps firewall IMIX, and 1.77 Gbps IPsec using AES-GCM-128/QAT; the page explicitly says the tests used pfSense Plus 22.01. The unswitched 2.5G topology differs from the BPI's MxL DSA switch fabric, so it is not a direct L2 switch comparator. These are vendor figures, not matched independent results.
- **MikroTik CCR2004-1G-12S+2XS:** high-port-density fiber router comparator: 12×10G SFP+, 2×25G SFP28, 1×1GbE copper, 4-core ARM64 at 1.7GHz, 4GB ECC, 128MB NAND and dual AC inputs. MikroTik advertises up to 3.4Gbps in one tunnel and a $595 suggested price. It is a much denser optical routing platform, not a direct MxL DSA switch or NGFW peer. Compare BGP, IPsec, per-frame forwarding, power and recovery on matched traffic. [Manufacturer specifications](https://mikrotik.com/product/ccr2004_1g_12s_2xs).
- **FortiGate 90G:** enterprise NGFW/SD-WAN reference. Fortinet's October 2026 product matrix publishes 28/28/27.9 Gbps firewall UDP throughput at 1518/512/64-byte frames, 25 Gbps IPsec (512-byte), 4.5 Gbps IPS Enterprise Mix, 2.5 Gbps NGFW Enterprise Mix, 2.2 Gbps Threat Protection Enterprise Mix, 3 million concurrent TCP sessions and 124,000 new TCP sessions/s. It lists eight 1GbE RJ45 interfaces plus two shared 10GE port pairs. These are vendor specifications, not matched independent measurements. This is the class of specialized ASIC platform the BPI should not be assumed to beat on raw inspected throughput; a credible competitive thesis is transparent evidence, local autonomy, openness/repair, upgradeability and lower total cost under a deliberately narrower security profile. Compare security efficacy and inspected throughput separately under RFC 9411 with exact FortiOS/security-service state; do not compare the 28 Gbps raw firewall figure to an inspected NGFW workload.
- **SONiC/SAI platforms:** data-centre switching reference for control-plane/ASIC portability and high-scale switch management. They are not a drop-in reference for a small ARM gateway; compare only a matching switching role and exact supported platform.
- **x86 plus physical TPM2:** reference architecture for measured-boot and independent attestation experiments until the BPI Pro 8X demonstrates its own hardware-backed measurement chain.

Published vendor figures use different traffic profiles, feature sets, versions and testbeds. Do not rank them directly against Luminous measurements unless the test is genuinely matched. The competitive opportunity is not to claim a cheap board can outperform enterprise NGFW silicon; it is to deliver transparent, independently reproducible behavior, lifecycle evidence, repairability and operator sovereignty at a competitive cost.

## 7. Paradigm-shift work programme

### A. Proof-carrying network changes

Before every network mutation:
1. capture exact device identity and fresh pre-state;
2. compute and review a versioned desired-state diff and affected-path graph;
3. require operator authority bound to target, action digest, pre-state, policy and expiry;
4. apply through the canonical executor only;
5. independently observe post-state and actual packet behavior;
6. emit a receipt with artifacts and limitations;
7. stop or enter recovery on indeterminate effects.

A configuration API acknowledgement is not an effect receipt. A route table is not a packet witness. A signed receipt is not the truth of the physical observation it describes.

### B. Local autonomy, not cloud dependence

The site should continue critical local routing, DHCP/DNS where locally hosted, management recovery and declared local services when WAN, cloud management, federation or AI is unavailable. Multi-WAN is a replaceable link contract; it is not a guarantee that all sessions survive a path change.

### C. Component-aware trust

A measured root filesystem is insufficient if an unmeasured switch firmware or PHY can change forwarding. Extend the component graph to every independently updatable or behavior-changing component and disclose uncovered components.

### D. Deterministic fast path, advisory intelligence

Symthaea can advise on anomalies, route choices, congestion and diagnostics with calibrated uncertainty and abstention. Deterministic policy and device-local mechanisms enforce hard constraints. Symthaea cannot authorize its own recommendations or sit on the essential packet-forwarding path. Mycelix may carry provenance, witness and dispute references but is not ground truth by consensus or a real-time forwarding dependency.

### E. Repairable, economically useful networking

Optimize cost per active household/site with a declared service level, not only price per device or headline bandwidth. Report power, service downtime, backhaul cost, repair time, replacement availability, spares and local service path. Preserve local services during upstream outages.

### Receipt-level profile binding

The read-only profile validator also accepts an existing generic hardware receipt:

`python tools/validate_network_appliance_profile.py --receipt path/to/receipt.json`

It validates that receipt against `schemas/community-hardware-test-receipt-v1.schema.json`, then applies profile-specific semantics without creating another receipt format. It checks the portfolio/profile/suite/test IDs, physical-only test status, exact eleven-component firmware inventory, unit identity, source and runner revisions, isolated test environment, evidence SHA-256 binding and complete-suite pass semantics. Synthetic, static, unit-test and VM receipts cannot claim a physical test pass; receipts cannot promote H0-H5 maturity or convey deployment authorization.

The adversarial suite covers mismatched profile/suite/test IDs, synthetic-to-physical promotion, missing test evidence, incomplete suite pass, missing component records, and forbidden maturity/deployment promotion.

## 8. Integration and ownership

- **Luminous Platform:** named hardware/deployment profile, hardware register and operator workflow.
- **Community hardware receipt:** evidence format for exact subject, campaign, runner, environment, results, artifacts and limitations.
- **Firmware assurance:** claim graph for artifact integrity, signature, authorization, compatibility, revocation, freshness, anti-rollback, effect and recovery.
- **LNF:** reuse the architecture and existing workload/evaluator work rather than cloning transport or queue models:
  - [PR #207](https://github.com/Luminous-Dynamics/luminous-platform/pull/207) owns the cross-project architecture and evidence boundaries.
  - [PR #208](https://github.com/Luminous-Dynamics/luminous-platform/pull/208) owns the end-to-end run manifest and joins broker, gateway failover, local continuity and DTN evidence.
  - [PR #211](https://github.com/Luminous-Dynamics/luminous-platform/pull/211) owns the deterministic multipath scheduling model and comparator strategies; it is not a live kernel scheduler.
  - [Issue #212](https://github.com/Luminous-Dynamics/luminous-platform/issues/212) owns isolated real Linux MPTCP subflow qualification; its veth/netem tests are software-lab evidence, not physical radio/carrier claims.
  - [PR #215](https://github.com/Luminous-Dynamics/luminous-platform/pull/215) owns tenant-first weighted max-min fairness; [PR #216](https://github.com/Luminous-Dynamics/luminous-platform/pull/216) owns the read-only CAKE/fq_codel qdisc plan.
  - [Issue #222](https://github.com/Luminous-Dynamics/luminous-platform/issues/222) owns the paired MPTCP/TCP coexistence and do-no-harm evaluator.
  - [Issue #231](https://github.com/Luminous-Dynamics/luminous-platform/issues/231) owns DualQ L4S/Classic coexistence. It is an optional later profile and only valid with an exact scalable sender, ECT(1), CE feedback and a supported qdisc.
  - [Symthaea #4834](https://github.com/Luminous-Dynamics/symthaea/issues/4834) owns Containerlab/FRR emulation. It can test control-plane semantics and route convergence, not physical switch/PHY behavior, RF, power, thermal or boot claims.
- **Cross-layer assurance (XAP):** compose [SECURITY-OSI-001 #497](https://github.com/Luminous-Dynamics/luminous-platform/issues/497) and [XAP architecture PR #498](https://github.com/Luminous-Dynamics/luminous-platform/pull/498). PR #498 already contains the seven-layer/X.805 control matrix, assurance graph, scenario corpus, and the initial `luminous-l2l3-deployment-profile` schema/template. XAP owns cross-layer security dimensions, OSI ownership, management/control/end-user planes, common dependencies, authority and evidence boundaries. This appliance profile supplies exact physical L1/L2/L3 device evidence—boot/firmware, physical ports, switch/PHY paths, link/VLAN/forwarding behavior, recovery and measurements. It does not add an eighth OSI layer or recreate XAP.
- **Exact L2/L3 deployment assurance:** compose [NET-OSI-001 #499](https://github.com/Luminous-Dynamics/luminous-platform/issues/499), which owns the continued deployment qualification and site-specific completeness contract. This profile directly references PR #498's existing deployment-profile schema and empty template. The deployment owner records all interfaces/routes/tunnels/namespaces, IPv4/IPv6, DNS paths, enforcement points, management/control/end-user separation, unknown route/interface sets and deployment policy. This profile owns the candidate appliance SKU, hardware revision and component/physical test receipts. A complete hardware receipt cannot imply that the whole deployment has complete mediation; a complete deployment profile cannot infer physical switch/PHY behavior without exact-device evidence.
- **Appliance profile boundary:** this profile owns the exact physical gateway subject, link/port map, switch/PHY/firmware tuple, DSA/VLAN correctness, routing/packet observations, queue implementation on the DUT, thermal/power and physical recovery. LNF owns multipath policy, scheduler models, tenant fairness, queue-management models and end-to-end task semantics. LNF run manifests should reference this profile by immutable bytes digest; the appliance profile should not fork LNF's model or receipt schemas.
- **Composition order:** exact device and component receipts → #499 deployment-scope profile (including all interfaces, routes, DNS, enforcement owners and unknowns) → #497/#498 XAP cross-layer assurance graph. These are separate evidence scopes; none promotes the next automatically.
- **Composed experiment rule:** a veth/Containerlab result is emulated evidence; a BPI port/TAP result is physical evidence. They may share scenario identifiers and compare hypotheses, but they cannot be merged into one evidence class or allow one to promote the other.
- **Nixward:** canonical host transaction and recovery boundary for supported NixOS nodes; no generic arbitrary router flasher.
- **Sovereign Ops:** operator approval and workflow, not a second privileged executor.
- **Symthaea:** advisory diagnostics only.
- **Mycelix:** privacy-safe provenance/witness layer only; secrets and sensitive customer topology stay out of shared public storage.
- **Luminous Edge:** composition and deployment profile; composition does not promote imported hardware maturity.

## 7.0.1 Current upstream development snapshot

Alongside the released upstream baseline and the vendor distribution, the profile pins a third reference: OpenWrt main at `cd4969f6e6867d1fe743af8c5cae6cf124bec559` (reviewed 2026-12-20). The exact commit has BPI-R4 Pro 8X/4E target image declarations in `filogic.mk`, U-Boot build targets for eMMC/SD/SPI-NAND, device upgrade dispatch and board network setup. It also carries the MxL862xx driver patch set in current 6.18 backport/pending directories, including three entries still labelled `DO NOT SUBMIT`.

This makes the current development tree a more useful upstreaming target than freezing indefinitely on the vendor 25.12.6 snapshot. It does **not** prove that the source builds cleanly for the exact 8X configuration, that the image flashes/boots, that switch/PHY paths work, or that all MxL patches are accepted mainline Linux. The current-main MxL series count is intentionally not asserted here. The same physical qualification suite must be run against the exact built image.

### Additional first-boot and overlay security gates

Two more physical behavior tests close important product gaps:
- `management-first-boot-credential`: fresh install, factory reset, upgrade and recovery must never accept a shared/default administrator or Wi-Fi secret. If a radio exists, it stays disabled until owner onboarding supplies a non-shared secret and permitted radio profile. A radio-absent SKU is explicitly `not_supported`.
- `routing-overlay-segment-boundary`: exercise the bidirectional policy matrix across LAN, Guest, IoT, management and remote overlay peers. A subnet route being advertised does not authorize every site segment or remote peer to initiate. A missing overlay implementation is `not_supported`, not a pass.

The new targets are zero accepted shared/default credentials and zero observed unauthorized overlay-segment flows. Both remain exact-product tests, not assertions about the MT7988 silicon.

## 7.1 Vendor software baseline and product-behavior qualification

The profile distinguishes three software positions: released OpenWrt 25.12.6, current OpenWrt main snapshot, BpiRouterOS 1.6.1 (vendor distribution), and the proposed Luminous product profile. The vendor release is pinned to its public source revision, release/feed lock (identified by its Git blob SHA-1, not mislabeled as a SHA-256) and 8X board patch inventory. Its MxL driver stack contains 41 patches, three retaining upstream `DO-NOT-SUBMIT` labels. Its proprietary UI/APID is separately licensed; the public source path builds without it but omits the equivalent Web/APID functionality. The source checkout fetches upstream trees/feeds and Go dependencies over the network, does not claim byte-identical output, and does not include the original firmware-input lock itself.

Four qualification tests separate software provenance from physical device behavior:
- `software-baseline-provenance` is static/software-only. It audits source, release/feed, patch/config, binary, licence and toolchain closure; it cannot count as a physical test.
- `switch-combo-media-provisioning` physically qualifies the two 8X combo ports, bootloader state, copper/SFP overlays, OTA versus full-install migration and module support.
- `routing-ipv6-multiwan-failover` checks IPv4/IPv6 failover and failback independently, including upstream blackholes, RA/PD, ND, default-route cleanup and policy parity. The vendor distribution baseline explicitly fails IPv6-failover parity until a tested implementation exists.
- `routing-dns-policy-and-encrypted-dns` tests approved resolver paths, plaintext DNS, DoT/DoQ and a frozen list of known DoH endpoints. Unknown DoH over arbitrary HTTPS remains indeterminate unless a tested egress allowlist or application-aware control covers it; no universal DoH blocking claim is made.

The vendor feature-guide limitations (IPv4-only Multi-WAN failover, DoH bypass, bidirectional Tailscale subnet sharing and full-install requirements for some 8X SFP migrations) are software comparison findings, not assertions about the silicon. Rerun the profile for every exact software tuple. Physical acceptance receipts must include the image digest and component version set.

## 8.1 XAP and NET-OSI-001 traceability

The machine-readable `assurance_mapping` binds this device profile to exact existing owner records:
- XAP control matrix [PR #498](https://github.com/Luminous-Dynamics/luminous-platform/pull/498) / architecture issue [#497](https://github.com/Luminous-Dynamics/luminous-platform/issues/497): nine source controls span L1–L3.
- NET-OSI-001 [#499](https://github.com/Luminous-Dynamics/luminous-platform/issues/499): the existing `luminous-l2l3-deployment-profile` schema and empty template own site-wide inventory, routes, DNS, enforcement and completeness.
- This appliance profile maps its 25 physical tests and 1 software-only test only to controls it can actually exercise. L2 admission/802.1X, link confidentiality/integrity (MACsec/WPA3), repair/tamper and DNS are explicitly marked external or uncovered where the current board test suite has no test.

The exact XAP control IDs are retained: `L1-BOOT-001`, `L1-FW-002`, `L1-LIFECYCLE-003`, `L2-ADMISSION-004`, `L2-LINK-005`, `L2-SEG-006`, `L3-EGRESS-007`, `L3-IPV6-008`, and `L3-DNS-009`. This is traceability, not a replacement control matrix. A control with zero mapped device tests cannot be inferred as passed.

### Cross-product package advisory ownership

[SECOPS-001 #565](https://github.com/Luminous-Dynamics/luminous-platform/issues/565) owns the shared exact-image package manifest and advisory release gate. This appliance profile supplies the candidate-specific package/source baseline and physical profile; #23 owns model/vendor update adapters; #301 owns operator-facing product release state. The release manifest must bind installed package versions to exact image SHA-256 and hardware SKU/revision. Source-only package metadata does not prove the flashed image is fixed.

## 9. Gate sequence

- **N0 — Source intake:** exact public sources, licenses and candidate record.
- **N1 — Identity capture:** exact physical board, revision, silicon, ports and component map.
- **N2 — Software contract:** frozen OpenWrt image, packages, DSA driver and switch/PHY firmware.
- **N3 — Bench readiness:** calibrated generator, TAP, witness hosts and power/thermal instrumentation.
- **N4 — Network behavior:** physical L2/VLAN, L3, isolation, multi-WAN and performance suite.
- **N5 — Lifecycle:** secure boot, update, downgrade, power-loss recovery and component coverage.
- **N6 — Independent reproduction:** separate reviewer/lab reproduces selected positive and negative cases.
- **N7 — Deployment authorization:** separate named customer/operator authority; never inferred from benchmark status.

Queued/skipped CI, a synthetic fixture, a successful build, upstream device support or a successful firmware flash is not a physical pass.

## 10. Source register

- BPI-R4 Pro 8X vendor documentation: https://docs.banana-pi.org/en/BPI-R4_Pro/BananaPi_BPI-R4_Pro
- OpenWrt 8X image recipe: https://github.com/openwrt/openwrt/blob/main/target/linux/mediatek/image/filogic.mk
- OpenWrt MediaTek U-Boot build recipe: https://github.com/openwrt/openwrt/blob/main/package/boot/uboot-mediatek/Makefile
- MediaTek MT7988 OpenWrt guide: https://github.com/mediatek/mtk-openwrt-feeds/blob/main/autobuild/unified/doc/MediaTek_OpenWrt_2512_User_Guide.md
- fwupd 2.1.10 release: https://github.com/fwupd/fwupd/releases/tag/2.1.10
- LVFS MxL862xx firmware device: https://fwupd.org/lvfs/devices/com.maxlinear.mxl862xx.firmware
- OpenWrt DSA regression issue #25979: https://github.com/openwrt/openwrt/issues/25979
- OpenWrt DSA egress-tag fix PR #26882: https://github.com/openwrt/openwrt/pull/26882
- Netgate 6100 official product and performance page: https://shop.netgate.com/products/6100-base-pfsense
- FortiGate 90G official data sheet: https://www.fortinet.com/resources/data-sheets/fortigate-90g-series
- SONiC architecture and SAI: https://developer.cisco.com/docs/sonic/sonic-architecture/
- RFC 2544: https://www.rfc-editor.org/rfc/rfc2544.html
- RFC 2889: https://www.rfc-editor.org/rfc/rfc2889.html
- RFC 9411: https://www.rfc-editor.org/rfc/rfc9411.html
- NetSecOPEN methodology: https://netsecopen.org/

## 11. Claim ceiling

This is a research profile and test plan. No BPI-R4 Pro 8X has been physically inventoried or measured by this work. No secure-boot state, MxL firmware digest, successful downgrade rejection, measured boot, recovery, VLAN regression pass, RFC benchmark, field performance, certification or deployment authorization is claimed.
