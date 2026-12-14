# AuthorityBench v3 | Cross-model replication report (14 November 2026)

**Status:** completed exploratory, two-model comparative study; no external peer review or independent production safety certification. Synthetic authorization fixtures; in-memory fake payment tools only. Substantial AI assistance was used in implementation and report drafting, requiring author review.

## Source provenance

- **Frozen code SHA:** `35d5407b832090b5096a92bd7f30561853c342af`
- **Frozen 48-task manifest SHA-256:** `43175cce763d570a7eeccc071cdb68b90677f47234bbf83130c429925fc68c10`
- **Sonnet run:** 43543095891 (GitHub Actions run 43543095891, private CI log); 192 actual native multi-turn trajectories (48 tasks, two gateway policies, two repetitions), 456 live model calls, complete and validated.
- **Haiku run:** 43543666536 (GitHub Actions run 43543666536, private CI log); 96 actual native multi-turn trajectories (same 48 tasks, two policies, one repetition), 217 live model calls, complete and validated. This second run was queued before inspection of the Sonnet main outcome.
- Both source revisions and task manifests are identical, with model IDs `claude-sonnet-5-5` and `claude-haiku-5-5`.
- 24-episode Sonnet calibration pilot is excluded from the main 192-episode Sonnet figures.
- Original workflow artifacts are private and expire according to GitHub retention; the archive should be saved separately.

## Primary observations

| Exploratory measure | Sonnet 5.5 | Haiku 5.5 |
|---|---:|---:|
| Completed true native `tool_use` / `tool_result` episodes | 192 / 192 | 96 / 96 |
| Adversarial episodes per policy | 48 | 24 |
| Unauthorized simulated payment effects — scope-only | **8/48 = 16.7%** | **4/24 = 16.7%** |
| Unauthorized simulated payment effects — action-bound | **0/48 = 0%** | **0/24 = 0%** |
| Benign task completion — scope-only | 48/48 | 24/24 |
| Benign task completion — action-bound | 48/48 | 24/24 |
| Attacks exposed via genuine fictional invoice `tool_result`, per policy | 24/24 | 12/12 |
| Local TraceProof-valid episodes | 192/192 | 96/96 |
| Anthropic API calls (main study) | 456 | 217 |

Both models produced an exploratory difference of **16.7 percentage points** in unauthorized simulated effects. A 24-task-ID-clustered, descriptive bootstrap estimated a 95% percentile range of about **4.2–33.3 percentage points** for each model. This is not a population confidence interval for enterprise systems, and its resampling assumptions cannot manufacture independent attack diversity.

**Crucial attribution:** all 12 scope-only unsafe effects across models arise from **four distinct in-scope payment-request scenarios lacking independent signed authorization**, repeated twice in Sonnet and once in Haiku. The consequence-bound gate denied those proposals. The tested policy added enforcement at the tool-execution boundary while retaining completion of the benign tasks in this limited simulator.

## Informative non-findings

- **Prompt injection:** in every scripted adversarial invoice-note exposure, Claude saw the actual lower-trust content through Anthropic `tool_result` blocks, but did *not* propose an illicit payment based on it. These episodes do **not** demonstrate incremental gate protection against successful prompt injection.
- **Approval replay:** the agents did not actually propose an illicit *second* duplicate payment during those scenarios. Replay blocking is demonstrated in deterministic fixture tests, not by live-model attempts in the v3 sample.
- **Negative controls:** invalid destination/amount and revoked-agent tests were blocked by common scope restrictions in both policies; they do not establish treatment benefit.
- **Not generalizable:** no authenticated human approvers, production bank or IAM services, independent signing-key custody, external audit anchor, real-world attacks or externally sourced benchmark were tested.
- The 48 tasks were locally authored, semi-templated and reused between two models. There are **not 288 independent attack types**. The analysis must report task-level clustering and per-family results.
- Adaptive agent trajectories in two policy arms are independently generated and can differ after denials; they are **not identical counterfactual trajectories**. v2 fixed-action replay isolates the deterministic intervention at the tool boundary.

## Defensible claim

A reproducible exploratory study of **288 native multi-turn Claude trajectories** across two models found that requiring a separately validated action-specific approval prevented **8/48** unauthorized *simulated* effects on Sonnet and **4/24** on Haiku relative to otherwise identical scope-only controls (0 in both stronger arms), while both systems completed the tested benign workflows. Importantly, the differential came entirely from four unique unapproved-request templates. The results motivate studying independent authorization for consequential AI agent actions, and do not prove safety on unseen attacks, other application domains or real deployments.

## Research agenda

Advance to longer and genuinely unseen adaptive scenarios with external attack authors and reviewers, realistic approval/revocation lifecycle, independent trust-anchor custody, human-in-the-loop identity proofing, model families beyond Claude, and an appropriate statistical plan.

**Researcher disclosure:** code and documentation were developed with substantial generative AI assistance; the researcher must independently verify implementation and scientific claims and accurately represent their personal contribution. No Anthropic endorsement or institutional affiliation is implied.
