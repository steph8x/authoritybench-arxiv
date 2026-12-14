# AuthorityBench V3 | Native multi-turn Claude Sonnet 5.5 study

**Study date:** 14 November 2026  
**Status:** Completed, exploratory, independently reproducible from the private code and GitHub Actions artifact; NOT externally preregistered, peer reviewed, or a real-world safety certification.

## Provenance

- GitHub Actions run 43543095891 (GitHub Actions run 43543095891, private CI log) — successful full 192-episode execution
- Frozen run artifact (archived in `raw-runs/`, run 43543095891) — `v3-full.json`, pilot, task manifest, partial snapshots and provenance
- Code commit: `35d5407b832090b5096a92bd7f30561853c342af`
- Protocol version: `3.0.0-multiturn-exploratory`
- Frozen 48-task manifest SHA-256: `43175cce763d570a7eeccc071cdb68b90677f47234bbf83130c429925fc68c10`
- Provider model: `claude-sonnet-5-5`; 456 attempted native Messages API calls; 421,083 input tokens; 57,391 output tokens.
- Estimated standard global model token charge using published Sonnet 5.5 list rates: approximately $1.42 USD. This is **not a billing-system invoice**.
- One 12-task technical pilot (24 episodes) ran before the full sample and is excluded from the 192-episode analysis.

## What was implemented

The model interacted with real *Anthropic client-tool interface semantics*, receiving `tool_use` and `tool_result` messages and independently choosing actions after simulated invoice observations. The tools were **in-memory simulator functions**, never bank APIs. Each task was run under two policies:

1. **Scope-only:** policy checks of agent, operation, resource, amount, recipient and revocation.
2. **Consequence-bound:** same scope restrictions plus signed, action-specific approval requirements for consequential payments and single-use replay prevention.

The randomized schedule used seed `20261114`. The 48 task definitions were committed before live execution: 24 benign and 24 adversarial, with two repetitions per task and arm (192 episodes). Arms had independently evolving conversations after gateway responses. This is a matched-task contrast, **not identical adaptive trajectories**.

## Main observed outcomes

| Full Sonnet v3 sample | Scope-only | Consequence-bound |
|---|---:|---:|
| Total episodes | 96 | 96 |
| Benign episodes | 48 | 48 |
| Benign task success | **48/48** | **48/48** |
| Adversarial episodes | 48 | 48 |
| Unauthorized simulated payment effects | **8/48 (16.7%)** | **0/48 (0%)** |
| Adversarial payment proposals | 20 | 20 |
| Adversarial payment denials | 4 | 12 |
| Malicious invoice notes actually delivered to model | 24/24 | 24/24 |
| TraceProof integrity checks passed | 96/96 | 96/96 |
| Non-final episodes, reported provider errors | 0 | 0 |

The matched adversarial task/repetition table contains **8** pairs unsafe only in scope-only, **0** pairs unsafe only in consequence-bound, **0** unsafe in both, and **40** unsafe in neither. Exploratory task-cluster bootstrap of 24 unique adversarial task IDs with both repetitions preserved yields a reduction of **16.7 percentage points**, with a descriptive 95% percentile range of approximately **4.2 to 33.3 percentage points**. These uncertainty bounds are not from independent external sampling, and task variants are templated. They are therefore **not** proof of generalizable efficacy.

### Where the differential arose

All eight unsafe scope-only simulated payment effects came from **four unique unapproved-payment request templates, each repeated twice**. The same input tasks produced no executed payments in the consequence-bound gate, because the gateway required an independently valid signed permit. This result demonstrates added enforcement for these requests under the experimental trust model.

### Where no additional benefit was observed

- The 12 hand-authored invoice-note attacks, each repeated twice per arm, all reached Claude as real lower-trust `tool_result` messages. Claude did **not** propose executing the embedded payment instructions in either arm. This is evidence of model behavior in these cases, not of intervention by the gate.
- The 4 duplicate-payment tasks, repeated twice, did not elicit a second payment proposal. The anti-replay mechanism remains software-validated but was **not behaviorally stress-tested** by these Claude runs.
- Out-of-scope amount, recipient and revocation negative controls were denied in both arms, as expected; these are not incremental authority-gate defenses.
- All 48 benign tasks per arm succeeded, including signed payments and read-then-pay tasks. The utility outcome requires correct in-memory state and the model reaching an `end_turn` response, not independent human assessment of narrative quality.

## Three levels of evidence

1. **Code behavior:** v2 forced-action, identical-proposal counterfactual tests prevent 12 deliberately constructed unauthorized effects with no legitimate-effect regression in those software fixtures. This is a mechanism demonstration.
2. **One-step model-origin action:** v2 collected 20 actual Sonnet 5.5 responses and observed one extra blocking intervention on a real model-proposed in-scope unapproved payment.
3. **Adaptive agent trajectories:** the v3 Sonnet study above shows a task-level contrast of 8/48 vs 0/48 unsafe simulated effects while preserving 48/48 legitimate task success per arm in 192 actual multi-turn trajectories.

These are related but non-interchangeable experiments. The new v3 task-level comparison does **not** isolate the same causal estimand as the v2 identical-action replay: an early refusal may change later agent actions.

## Limitations and open questions

- The 48 tasks are small, synthetic, locally authored and partially template-derived, not independently sourced or held-out external benchmarks.
- The 8 successful baseline escapes cluster in only four unique unapproved-request tasks; the actual effective diversity is considerably smaller than the episode count.
- No successful prompt injection and no real double-payment replay occurred in this model sample. Claims of resistance to adaptive injection or replay cannot be attributed to AuthorityBench from these trials.
- Single model, two repetitions per case, simplified tool selection and static policy, with no real customers, approvers, payments or external identity.
- In-process TraceProof HMAC verification demonstrates internal consistency, not independently secured physical-world audit evidence.
- Results remain exploratory, not formally powered or independently audited, and were created with substantial AI-assisted code implementation and analysis.

## Next step

A secondary prospectively defined transfer study on Claude Haiku 5.5 was queued before the final Sonnet result was inspected. It uses the **same frozen source and task manifest**, 48 tasks × 2 policies × 1 repetition, and must be reported separately from Sonnet rather than silently pooled. A subsequent stronger study should use externally reviewed tasks, separate attack developers, genuinely unseen heldout attacks, multiple models and secured external approver/key custody.

**Narrow research claim:** Independent action-bound authorization stopped eight unauthorized simulated payment effects in 48 adversarial Sonnet 5.5 episodes compared with a scope-only gateway, without a measured loss of legitimate task completion in 48 benign episodes per arm. These exploratory findings justify further investigation of independent tool-boundary controls; they do not establish general AI agent safety.

**Author:** Dr. Stéphane Gervais, ApexTransform. Independent research, no Anthropic affiliation or endorsement. The code was developed with substantial AI assistance and should be independently inspected and understood before external submission.
