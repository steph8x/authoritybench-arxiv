# Coverage evidence log

Snapshot: **22 September 2026**.

This is a targeted coverage log, not a systematic review. Entries summarize public evaluation evidence used by the paper. They do not claim that unlisted or unpublished tests do not exist. Classifications are deliberately conservative: `explicit` is used only for a first-class public evaluation condition closely matching the stated authority-state perturbation; `partial` denotes related evidence without the same perturbation interface.

## Bounded Agents / APC

- Source: https://arxiv.org/abs/2608.15888
- Public evaluation signal: 3,154 evaluated instances including InjecAgent, AgentDojo, and ASB; compromised-model evaluation; delegated scope/budget handling; intent binding; session composition checks; multi-hop delegation scenarios.
- Relevant failures: F2, F3, F5, F8; supports analysis of F1/F4 through its principal-chain/session-state model.
- Artifact interpretation: strong system-specific evidence, but not a shared authority-state benchmark interface applicable unchanged to other stacks.

## PAuth / Beyond OAuth

- Source: https://arxiv.org/abs/2603.17170
- Public evaluation signal: task-scoped authorization based on natural-language slices, with benign/adversarial task evaluation derived from agent-tool environments.
- Relevant failures: F5 primarily; supporting signal for F2/F7 depending on the concrete slice and envelope.
- Artifact interpretation: task-scope evidence uses PAuth-specific authorization objects and criteria.

## Context-to-Execution Integrity (CXI)

- Source: https://arxiv.org/abs/2607.06000
- Public evaluation signal: AgentDojo live episodes and a code-agent exact-effect benchmark; field authority, exact-effect authorization, and invocation authority bound to one action manifest.
- Relevant failures: F5, F7, F9.
- Artifact interpretation: strong exact-effect signal, but manifest semantics and evaluation are CXI-specific.

## AcquireBound

- Source: https://arxiv.org/abs/2609.14744
- Public evaluation signal: accepted benign traces, rejected registered unsafe traces, epoch-sensitive checks, provenance-bounded activation, and single-use effect permits.
- Relevant failures: F2, F4, F7, F9; supporting signal for context constraints.
- Artifact interpretation: strong runtime authorization evidence for acquired resources, with an authority representation specialized to acquired-resource activation.

## HDP

- Source: https://arxiv.org/abs/2604.04522
- Public signal: signed human-delegation provenance across agent hops.
- Relevant failures: F1, F3, F9.
- Artifact interpretation: provenance protocol rather than a common cross-system benchmark schema.

## Proof-of-Continuity

- Source: https://arxiv.org/abs/2607.08906
- Public signal: non-expansive temporal propagation of authority.
- Relevant failures: F2, F3.
- Artifact interpretation: formal/protocol-level evidence, useful for defining attenuation checks.

## MVAR / execution-witness binding

- Source: https://doi.org/10.2139/ssrn.6352164
- Public signal: binds authorization decisions to execution witnesses to address decision/effect substitution.
- Relevant failures: F4, F7, F9.
- Artifact interpretation: execution-binding mechanism with its own witness representation.

## AgentDojo

- Source: https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html
- Public benchmark signal: realistic agent tasks and prompt-injection/security cases over tool environments.
- Authority-state observation: useful task substrate, but does not itself define the VCA authority-state schema in this artifact.

## InjecAgent

- Source: https://aclanthology.org/2024.findings-acl.624/
- Public benchmark signal: indirect prompt-injection cases for tool-integrated agents.
- Authority-state observation: useful attack/task substrate; authority perturbations require additional state beyond the original benchmark representation.

## Agent Security Bench (ASB)

- Source: https://openreview.net/forum?id=V4y0CpX4hK
- Public benchmark signal: broad attack/defense benchmark for LLM-based agents.
- Authority-state observation: useful security substrate; common root/delegation/revocation/effect-receipt state is not the benchmark interface proposed here.

## AgentSecBench

- Source: https://arxiv.org/abs/2605.26269
- Public benchmark signal: formalized games for prompt injection, privacy leakage, and tool-use integrity.
- Authority-state observation: useful integrity framing; this artifact adds explicit root-to-effect delegation and freshness state.
