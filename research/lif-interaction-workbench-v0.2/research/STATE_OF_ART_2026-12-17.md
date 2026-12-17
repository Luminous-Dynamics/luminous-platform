# State of the art and competitive position — 17 December 2026

## GUIDE (CVPR 2026)
GUIDE evaluates behavior-state detection, immediate intent prediction and help prediction from GUI workflow videos. Its public description reports 67.5 hours of recordings, 120 novice demonstrations across ten software products, and substantial gains in help prediction when structured behavioral context is supplied. LIF should reuse the key lesson: a useful interface externalizes task context and user intent instead of requiring a model to infer everything from the latest screen or utterance.

Source: https://research.google/pubs/guide-a-benchmark-for-user-context-understanding-and-assistance-in-gui-workflow-videos/
Paper: https://arxiv.org/abs/2603.25864

## Common-ground benchmark for human-AI collaboration (2026)
This benchmark studies shared beliefs, assumptions, goals and situational awareness through joint action, referential coordination and repair. LIF should use it as a direct conceptual comparator and test whether explicit participant views improve shared-state reconstruction without forcing agreement.

Source: https://www.microsoft.com/en-us/research/publication/a-benchmark-to-assess-common-ground-in-human-ai-collaboration/
Paper: https://arxiv.org/abs/2602.21337

## Referential Uncertainty in Human-AI Collaboration (October 2026)
The study tests ambiguity over which object a phrase denotes. It reports that action-token confidence can be overconfident and that participants given only the worker's default message often accepted incorrect placements. Carefully targeted uncertainty descriptions reduced acceptance of wrong moves, while hedges derived from a model's own uncertainty signal could still be poorly targeted. LIF's design response: show candidate referents and the missing discriminator; do not decorate unsupported model confidence with a warning badge.

Source: https://www.microsoft.com/en-us/research/publication/referential-uncertainty-in-human-ai-collaboration/
Paper: https://arxiv.org/abs/2609.39518

## ProtocolBench (ICML 2026)
ProtocolBench measures task success, end-to-end latency, message/byte overhead and robustness under failure. Its results show material differences across communication protocols, and gains from constraint-aware protocol routing in fail-storm recovery. LIF should test interaction/channel selection as an experimental factor without assuming a universal protocol is optimal.

Source: https://proceedings.mlr.press/v306/du26l.html

## HRIBench (2026)
HRIBench evaluates interaction-centric human-robot collaboration, including intent communication, temporal synchronization, protocol adherence and safe interaction under intervention. It provides an embodied comparator, but its robot task scores are not directly comparable with desktop UI or human comprehension studies.

Source: https://arxiv.org/abs/2607.13056

## Multi-turn multimodal conversational AI survey (EMNLP Findings 2026)
The survey notes that modality support has advanced faster than coherent sustained interaction across a session, including cross-turn grounding, interruptions, corrections, memory and cultural adaptation. LIF should measure long-horizon state continuity and repair, not only per-turn quality.

Source: https://aclanthology.org/2026.findings-emnlp.2467/

## Dialogue is the Plan (ACL 2026)
This work argues dialogue is part of joint planning and coordination, not merely a wrapper for issuing actions and reporting results. LIF adopts this as a testable hypothesis: clarification, grounding, repair and explicit commitment states belong in the interaction loop.

Source: https://aclanthology.org/2026.acl-short.63/

## Competitive position

LIF should not replace GUIDE, Common Ground, ProtocolBench, HRIBench, MCP, A2A or domain-specific collaboration frameworks. Its proposed contribution is a cross-domain presentation/evaluation profile that composes attributed participant-specific interpretations, explicit referential uncertainty, alternatives/selection/veto/abstention, owner-linked evidence/authority/effect state, capability-aware multimodal projections, and correction/interruption/common-ground repair.

The scientific question is: **at matched information, model and action budgets, does a negotiated multi-perspective interface improve common-ground accuracy and reduce harmful misunderstanding relative to transcript-only, raw-structured and single-summary baselines?**

Do not claim novelty for common ground, referential uncertainty, protocol routing, HRI or multi-turn interaction individually.