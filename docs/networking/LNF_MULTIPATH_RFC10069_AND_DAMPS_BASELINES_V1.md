
## Current standards and research comparator update (2026-12-20)

Multipath QUIC is now **RFC 10069, Managing Multiple Paths for a QUIC Connection**, a Proposed Standard published in November 2026. The transport specification defines multiple path management, path identifiers and per-path packet-number spaces, but does not specify address discovery/management or application packet scheduling. The LNF scheduler remains a distinct policy layer above the transport. Pin the exact two-ended RFC 10069 implementation and congestion-control mode used in each run.

DaMPS and CaDaMPS are now explicit paper-only external baselines. The December 2026 IEEE Transactions on Mobile Computing paper (DOI 10.1109/TMC.2026.3731179) reports deadline-adherence ranges of 6.37–63.05% for DaMPS and 5.32–61.44% for CaDaMPS; it reports 20–59% lower average cost per packet for CaDaMPS. These are paper-reported results under its MPQUIC/Mininet conditions. The exact implementation commit is not yet pinned/reproduced here, so do not compare those percentages directly to the current LNF model.

A fair campaign must hold workload, path trace, transport revision, congestion control, sender/receiver endpoint versions and cost model constant. Report useful on-time tasks, late useful bytes, monetary cost, energy, duplicate bytes, reordering exposure, fairness and all hard-policy violations. An aggregate-throughput win is not sufficient.

Sources:
- RFC 10069: https://www.rfc-editor.org/rfc/rfc10069.html
- RFC 10069 Datatracker: https://datatracker.ietf.org/doc/rfc10069/
- DaMPS/CaDaMPS 2026 journal paper: https://doi.org/10.1109/TMC.2026.3731179
- IEEE abstract: https://ieeexplore.ieee.org/abstract/document/11680014/authors
