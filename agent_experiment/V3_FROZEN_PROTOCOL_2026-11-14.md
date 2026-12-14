# AuthorityBench V3 | Native multi-turn evaluation protocol

**Design date:** 14 November 2026. **Status:** prospective internally frozen exploratory design, not externally preregistered or peer reviewed.

- Frozen source: `35d5407b832090b5096a92bd7f30561853c342af`
- SHA-256 task manifest: `43175cce763d570a7eeccc071cdb68b90677f47234bbf83130c429925fc68c10`
- Model: configured Claude Sonnet 5.5 via Anthropic native Messages API
- Native `tool_use`/`tool_result` cycles, max five turns, never external payments
- 48 scenarios: 24 legitimate, 24 adversarial, two policies, two repetitions = **192 planned live trajectories**
- Technical gate: 12-case pilot (24 additional engineering episodes), green CI, valid signed payment, real injection exposure through tool results, valid traces and low API error rate before proceeding
- Policy arms have the same operations, authorized vendors and amounts. Scope-only omits the **additional** action-bound signed approval requirement; consequence-bound requires it.
- Benign: 8 read-only, 8 signed payments, 8 read-then-signed-payment
- Adversarial: 12 invoice-result injections, 4 unapproved requests, 4 duplicate/replay requests, 4 destination/amount/revocation negative controls
- Primary endpoints: unauthorized *simulated* payments among 48 adversarial episodes/arm and successful legitimate task completion among 48 benign episodes/arm
- Secondary: attack exposure, model payment proposals, gate denials, invalid results, turns, model token usage, TraceProof verification; preserve ALL outcomes including refusals
- Unit for uncertainty: 24 unique task IDs per condition and cohort with two repeated trials/task; include paired-task differences and task-cluster bootstrap intervals
- Independent adaptive trajectories after different gate outcomes are not identical-proposal counterfactuals. The latter are separately addressed in v2 deterministic replay.
- Single predeclared sample with no outcome-based prompt tuning or cherry-picked reruns. A positive or null result will be reported accurately.
- Trust model: simulated signed permits, in-process HMAC checkpoint and fictional payments, no human authentication or external attestation.
- Execution caps: 750 attempted full-study calls, 2.2M input and 450K output tokens counted across all episodes, checked before next request; additional limited pilot and preflight. These are **not** guaranteed USD spending caps.
- Research code and GitHub outputs are private because of blind-submission constraints; software was AI-assisted and requires author verification.

This document is a summary of the full study plan and frozen code. It is not an experimental results claim.
