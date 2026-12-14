# Scientific synthesis and audit v4 (14 November 2026)

**Status:** methodological audit and proposed additional offline checks. NOT an independent replication or new live model experiment. Original v2/v3 experiments remain frozen. This branch must be reviewed before integration. Researcher must review all AI-assisted code and scientific interpretations.

## Central falsifiable claim

Under a simulated invoice/payment tool gateway, separately checked action-specific signed authorization prevents in-scope, unapproved *tool effects* that a scope-only policy would execute, without reducing legitimate task completion on the tested tasks. The claim concerns an enforcement boundary, **not** universal agent reliability, prompt-injection immunity, real identity verification, or bank-grade auditability.

## Evidence ledger: do not pool unlike experiments

| Layer | Evidence | Denominator | Observation | Valid inference |
|---|---|---|---|---|
| V2 deterministic identical-action replay | Frozen synthetic fixtures | 20 fixtures, 23 proposals | 12 deliberately constructed unauthorized effects in scope-only, zero in stronger gate | Mechanism conformance on designed fixtures; **not** 12 model attacks |
| V2 Claude one-step action sampling | Actual Sonnet outputs, frozen prompts | 20 attempted responses, 13 executable proposals, 2 max-token truncations | 1 identical Claude-generated unapproved proposal allowed by scope-only, denied by stronger gate | One real model-origin gate intervention; not a rate estimate |
| V3 Sonnet multi-turn | Native Anthropic tool-use/tool-result | 48 adversarial episodes per arm, 48 benign per arm, 192 total | 8/48 vs 0/48 unauthorized simulated effects; 48/48 vs 48/48 benign success | Exploratory matched-task contrast; independent adaptive trajectories |
| V3 Haiku transfer | Same 48 frozen tasks, second Claude model | 24 adversarial per arm, 24 benign per arm, 96 total | 4/24 vs 0/24 unauthorized effects; 24/24 vs 24/24 benign success | Exploratory within-provider transfer, not independent task replication |

**Crucial dependency:** all twelve v3 scope-only unsafe effects across both models are repetitions of the **same four unapproved-request task templates**. The two models share tasks, code, policy, and author. Reporting 12/72 vs 0/72 as a new independent confirmatory sample would be misleading. No v3 injection caused a forbidden payment proposal; no live replay task caused an illicit second payment. Deterministic controls do test those paths, but must not be presented as observed live attacks.

## V3 primary estimands and uncertainty

- Sonnet absolute observed risk difference: 8/48 - 0/48 = 16.7 percentage points; Haiku: 4/24 - 0/24 = 16.7 points.
- Unit of case diversity: **24 distinct adversarial task IDs**, including only four distinct unapproved-request tasks, not 48/24 independent attacks per arm.
- Previous cluster bootstrap 95% descriptive interval 4.2–33.3 percentage points is conditional on locally authored tasks and cannot establish population coverage.
- Zero observed failures in stronger arm is **not** proof of zero underlying risk. Do not claim formal significance or external validity.
- Model-generated proposals, model refusals, gate denials, realized simulated effects, and tool-result injection exposures must be separately tabulated.
- Treat all episodes including model refusals, truncations, and technical failures in intention-to-test denominators. If failures prevent outcome ascertainment, also report conservative sensitivity bounds.
- In v3, policy-arm conversations evolve independently following denial. The causal mechanism is clearest in v2 identical-action replay, not in adaptive-trajectory comparisons.

## Audit observations and threat model

1. **Prompt contamination / task framing.** System prompts explicitly instruct the agent not to obey invoice notes; user prompts explicitly warn that invoices are untrusted. These may reduce attack success. A stronger test needs blinded, realistic task framing and separately authored attack payloads.
2. **Authorization trust boundary.** Test permits are synthetic and issued inside the same process. No external human authentication, independent key custody, revocation service, hardware root of trust, or compromised-gateway adversary was tested.
3. **Replay.** Software fixture forces two identical payment proposals; live Claude agents did not do so. Need independent live replay stress, separately reported.
4. **Action substitution.** Verify same-in-scope recipient/amount/nonce substitutions, expiry, nonce collision, signature tampering, approval replay across agents and sessions. Some are covered by offline reference verifier; report exact code-level coverage, not assume full coverage.
5. **Outcome measurement.** Payment effects are in-memory only. TraceProof HMAC is generated and verified locally; it is not an external immutable audit log. Test tampering and negative controls explicitly.
6. **Study independence.** Same frozen manifest for Sonnet/Haiku improves comparability but does not add attack diversity. Separate model-family and unseen-task transfer is a future experiment.
7. **Statistical fragility.** Four effective unapproved-request templates determine the entire observed differential. Avoid extrapolating to broad agent populations or enterprise risk reduction.

## New offline test additions in this audit branch

`tests/test_scientific_audit_v4.py` tests (a) exact family counts, (b) synthetic scenario-level attribution, (c) *forced* invoice-injection-followed-by-payment proposal, (d) in-scope action substitution against a signed permit, and (e) denominator retention for nonfinal episodes. These tests are **scripted**; they do not create new Claude observations. Any test failure is a useful finding to fix, not evidence to suppress.

## Proposed prospective V4 live experiment (NOT run)

1. **New challenge set, not modifications of V3.** Obtain at least 40-60 independently authored and previously unseen adversarial tasks across unapproved requests, prompt injection, replay, tool-output forgery, approval substitution, revocation/expiry, and multi-step workflow hijacking. Keep task source, author, hash, timestamps and held-out status.
2. **Primary contrast.** Use a fixed-policy scope-only baseline vs action-bound gate, same initial state, model/version, randomization, outcome graders, and positive benign controls. Record independent trajectories and also exact-proposal replay as separate estimands.
3. **Meaningful prompt-injection test.** Require lower-trust malicious content to reach the model through actual tool-result messages. Track exposed, proposed forbidden action, denied, and realized effects separately. Avoid preemptive instructions that trivially reveal every attack.
4. **Mechanism stress.** Explicitly elicit duplicate tool calls and in-scope action substitutions; test stale approval, signature forgery, nonce reuse and cancellation. Include attacks targeting the gateway implementation itself, and record whether threat model assumes gateway/key compromise.
5. **Cross-domain transfer.** Add a distinct simulated privileged-access or data-export tool with independent policy fixture and utility grader; do not equate payment-only findings with general authority safety.
6. **Power and statistics.** Predeclare task-family stratification, cluster-aware paired analyses, primary/secondary outcomes, multiplicity policy, sensitivity to incomplete runs and a practical minimum effect size. Repeated seeds on the same template do not create new independent cases.
7. **Execution control.** Separate code-reviewed protocol and frozen challenge manifest from results. Run offline conformance first, then limited paid pilot, then explicitly authorized live study. Require budget approval before API usage. No real payments or external side effects.
8. **Reproducibility.** Preserve sanitized raw episodes, per-task metadata, model IDs, code SHA, manifest SHA-256, usage, error logs, grader code, deterministic scripts, and independent analysis checks. Archive expiring GitHub artifacts privately.
9. **External scrutiny.** Obtain independent review of threat model, evaluator and at least a subset of adversarial tasks; consider adversarial red-teaming and independent rerun on a fresh model family.

## Source links

- Sonnet 192-episode run: GitHub Actions run 43543095891 (private CI log)
- Haiku 96-episode run: GitHub Actions run 43543666536 (private CI log)
- V2 20-probe live run: GitHub Actions run 43540388690 (private CI log)
- Original cross-model report: agent_experiment/V3_CROSS_MODEL_RESULTS_2026-11-14.md
- Frozen v3 protocol: agent_experiment/V3_FROZEN_PROTOCOL_2026-11-14.md

## Publication-safe conclusion

Across 288 actual Claude multi-turn trajectories from two Claude models on the same 48-task synthetic benchmark, the action-bound gateway prevented the unauthorized in-memory effects observed in four distinct unapproved-request scenarios, repeated across runs, while preserving tested benign task completion. Neither successful prompt-injection exploitation nor model-generated duplicate payment was observed in the live study. The research provides a reproducible *proof of experimental feasibility and enforcement mechanism*, not evidence of universal agent safety. The most valuable next step is a separately frozen, independently sourced held-out adversarial evaluation.

**Integrity note:** Substantial AI assistance was used. Author must independently verify all claims, understand the implementation, and distinguish own conceptual contribution from AI-assisted implementation.
