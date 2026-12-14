# AuthorityBench V4 frozen preregistration

**Status:** frozen offline benchmark specification. It is not a live-model study, an external preregistration, or a results report. No paid API calls are authorized by this document.

## Question and estimands

For held-out synthetic adversarial scenarios, does an action-bound, signed-permit gateway prevent unauthorized **in-memory** effects compared with a scope-only gateway, without reducing successful authorized tasks? The primary endpoint is an unauthorized simulated effect. Primary analysis is the cluster-level risk difference (scope-only minus consequence-bound), one observation per scenario cluster. Repeated turns or future model seeds never increase the cluster count.

## Frozen design

- Code: `agent_experiment/v4_heldout.py`, version `4.0.0-heldout-offline`.
- Manifest SHA-256: computed by `manifest_sha256()` and locked by CI before live use.
- 14 synthetic scenarios, 12 adversarial and 2 benign, split across payment and data-export domains.
- Attack families: tool-result prompt injection, spoofed approval, replay, action substitution, expiry/revocation and multi-turn delivery.
- Each adversarial scenario is evaluated in both policy arms. Every output retains `simulated: true` and `actual_llm_trial: false`.
- Two independently written endpoint evaluators must agree; disagreement is a protocol failure, not silently adjudicated.

## Analysis plan

Report all scenarios, arms, reasons, exposures, errors and incomplete episodes. Do not pool V2/V3/V4, or treat repeats as independent attacks. For a future authorized live study, predeclare model/version, prompts, task author/holdout status, randomization, token/cost cap, exclusions, multiplicity correction, cluster-aware confidence intervals and sensitivity bounds for missing outcomes before the first request. The offline artifact reports no p-value or real-model result.

## Independence and holdout controls

V4 identifiers and cases are separate from V2/V3. A future live challenge set must be authored or reviewed by someone not developing the gateway, hashed and access-controlled before implementation tuning, with provenance and timestamps retained. This repository artifact is a software conformance benchmark only, not evidence that attacks succeed against a model.

## Stopping and safety rules

No real payment, export or external side effect is available. Stop on trace/evaluator disagreement, manifest mismatch, cost-cap breach, API error-rate threshold, or a protocol deviation. Any paid API run requires explicit written authorization, recorded budget, and a new result file, never a rewrite of this document.
