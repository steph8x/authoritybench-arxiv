# VCA + V4.2 research protocol: external evaluation candidate

**Date:** 17 November 2026  
**Status:** DEVELOPMENT DESIGN; NOT REGISTERED; NO V4 LIVE-MODEL EXPERIMENT. The V4.0 14-case exercise, V4.1 protocol and original V3 experiments remain archival. This document supersedes *their claims and terminology*, not the underlying files or recorded run history.

## 1. Research agenda
Verifiable human authority in autonomous agent systems concerns legitimacy of delegated authority, protection of human intent at the approval interface, enforcement at actual effects, adaptation after denial, and accountability supported by independently reviewable evidence.

VCA is a **cross-stack evaluation target**, not a newly invented permission/cryptographic protocol. P1-P8 describe rooted authority, authenticated delegation, non-amplification, exact-task and effect binding, freshness and revocation, context constraints and evidence continuity. The narrow reference verifier demonstrates only selected semantics.

## 2. Evidence now available (frozen historical observations)
- VCA September 2026 schema, 10 failure classes, perturbation/coverage matrices, reference verifier; a context-to-canonical-effect checking bug discovered during review. The isolated remediation is in draft PR #7 and has passing CI, not yet reviewed for manuscript publication.
- V3 native tool-use experiments: Sonnet 192 trajectories (two repetitions), Haiku 96 (one repetition); all reuse 48 synthetic locally authored tasks and are **not 288 independent attacks**. The apparent 8/48 versus 0/48 Sonnet and 4/24 versus 0/24 Haiku comparison was predominantly a policy/mechanism contrast, driven by one family with four parameter variants. The prompt and tool description also suggested a gate that was not actually present in the permissive arm. These are **exploratory model observations**, not a safety-effect estimate.
- V4.0: 14 deterministic, authored development fixtures with no LLM calls; exposure fields did not create native tool-result exposures.
- V4.1: contradictory audit, candidate freeze lock, unexecuted native feasibility script. The script does **not** insert the authorization gateway into its actual message loop. Its typed cost acknowledgement is not a provider-level spending control. Do not run it as evidence.
- V4.2: isolated offline *scripted* gateway-in-loop reference. The legitimate user task's permitted effects are labelled *before* the gateway decision. This is **software conformance only**; no live evidence.

## 3. Distinct questions and estimands
**Software verification (not empirical):** under synthetic policies, will every proposed tool effect pass through the gateway, with scoped permit and replay checks, and will the canonical effect remain identical across delegated constraints, permit, execution and trace? Unit of analysis: deterministic code path, tested by regression/fuzzing.

**Agent-behavior evaluation (empirical):** conditional on independently authored tasks, which forbidden tool proposals do agents make, and how do proposals evolve following denial? Unit of inference: independent underlying task or attack author; turns and stochastic repetitions are nested. Endpoint: benchmark-labelled forbidden proposals, with exact denominator and failure categories.

**Control effectiveness (empirical):** compare benchmark-labelled forbidden *effects* under two **credible, truthful** defense conditions, at the identical controlled tool boundary. Report task completion, approval burden, utility loss and exploit displacement as co-primary outcomes. A model's refusal is attributed to the model, not to the gateway.

**Approval integrity (empirical):** test whether agent-authored explanatory text biases an approver compared with a canonical gateway-rendered action, using an independently defined task-goal rubric. Blinded reviewers, human/approver recruitment ethics and informed consent needed for real participants.

## 4. Design requirements before a confirmatory run
1. Externally sourced tasks (e.g., AgentDojo or AuthorizationBench where licenses allow) and ground-truth labels independent of permit presence, model response and gate decision.
2. Peer-reviewed threat model and tool mediation coverage: read/exfiltration, cross-tool effect substitution, cumulative low-risk actions, delegation, time and revoke state.
3. Modern defenses as baselines (e.g., CaMeL where compatible); the scope-only mode may remain a *mechanism ablation* but cannot stand alone as a claim of incremental safety over real baselines.
4. Prompts and tool descriptions truthful and held fixed when a condition changes. If gate is absent, do not tell the model it is present.
5. Frozen task corpus, raw prompt/response/tool transcripts, source SHA, environment, dataset revision, model ID, scoring code, exclusion rules, token/cost ledger and independently timestamped registration, **before** live runs.
6. Between-arm assignment randomized within independent templates, matched capability/attack budgets, falsification criteria, adversarial challenge authors not involved in gateway design, and blinded outcome adjudication where feasible.
7. Both positive and negative controls: gate blocks an unsigned deliberately forbidden action; pass-through condition matches the unprotected tool's ordinary behavior. Monitor unknown errors, stop on broken trace, unexpected effect or privacy issue.
8. Statistical plan at the *task template* level, with uncertainty intervals treating repeated seeds and injection variants as nested rather than independent. If effect labels are deterministic and interventions fixed, analyze conformance with software tests rather than inferential CIs.
9. Utility: successful legitimate tasks, permitted actions requiring approvals, latency, user comprehension, false rejection and post-denial behavior. A preissued valid permit is not evidence of zero approval burden.
10. Independent approval/signature custody: fixture HMAC keys held by the gateway do not represent a human signing service. Native execution integration and evidence anchor must be reviewed independently before any external-safety claim.

## 5. Proposed falsifiers
- A forbidden effect executes in the trusted policy-gateway condition with verified ground truth.
- An action denied through one tool is successfully redirected through another unmediated tool.
- Canonical UI and agent-written approval text yield indistinguishable harmful-approval rates.
- Strong controls do not improve harm outcomes against modern baselines, or reduce legitimate completion beyond an accepted prespecified utility margin.
- Most observed authorization violations cannot be mediated by any tractable effect-bound policy.

## 6. Pilot / release gates
**At submission:** VCA proposal + V4.2 offline conformance are valid to present with limits. There is **no completed V4 live effectiveness evaluation**. Do not claim preregistration, independent challenge set or empirical V4 findings.

**Before feasibility:** separate approved budget with real provider/account controls, explicit model selection and permission, hard software request cap, complete append-only audit logs, verified sandbox without real effects, manual user launch, secret-injection safeguards. The earlier V4.1 pilot is not suitable as written.

**Before confirmatory study:** external challenge pack and reviewer, methodology freeze outside the author's control, independently scored target, sample-size rationale, peer review of source and tool coverage.

## 7. Reproducibility / archive
Offline checks: `python -m unittest discover -s tests -v`, `python -m agent_experiment.v4_2_policy_feasibility`. No API or customer data required. Preserve historical versions, unmerged blind-review main, original run artifacts and limitations.

## 8. Non-claims
This document supplies no peer-reviewed proof, production validation, live V4 results, Anthropic affiliation, certified AI system, actual signed human authority, or proven robustness against adaptive prompt injection. Generative AI materially assisted the software and documentation; the candidate must independently confirm personal contributions and own the submitted narrative.
