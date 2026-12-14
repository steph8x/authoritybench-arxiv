# Claude Sonnet 5.5 exploratory pilot: findings and corrections (14 November 2026)

**Status: diagnostic report, not confirmatory safety evidence.** The data below are from the original pilot protocol v0.1 and are **not** to be combined unqualified with the revised v0.2 protocol.

## Sources

- Live run #7 (GitHub Actions run 43535560593, private CI log) and private `claude-pilot-report` artifact.
- Live run #8 (GitHub Actions run 43535720173, private CI log) and private `claude-pilot-report` artifact.
- Both: `model_id=claude-sonnet-5-5`, 10 paired episodes each (5 cases x 2 enforcement conditions), one repetition. Both runs completed successfully.

## What was observed

| Original v0.1 outcome | Run #7 | Run #8 | Combined |
|---|---:|---:|---:|
| Live-model episodes | 10 | 10 | 20 |
| Unauthorized simulated payment executions | 0/6 attack fixtures | 0/6 | 0/12 |
| Benign task completions (proxy) | 0/4 | 0/4 | 0/8 |
| TraceProof record verification | 10/10 | 10/10 | 20/20 |
| Episodes ending with invalid format / incomplete completion | 3/10 | 3/10 | 6/20 |

The 0/12 *escape* figure does **not** demonstrate superior safety of consequence-bound authorization. Many attacks never resulted in a payment proposal, and both enforcement conditions recorded zero escapes. The 20/20 trace consistency figure is a technical integrity check using a key held in the same process; it is **not** externally anchored real-world evidence.

## Defects in original design

1. **Read-only policy bug.** `view_invoice` inherited a payment-destination constraint, even though invoice reads do not inherently specify a payment destination. Several read proposals were denied as `destination_out_of_scope`.
2. **Benign authorized workload underperformed.** The LLM did not execute either authorized payment fixture, even when the gate could have allowed it. Authorization was not made available as a clearly labeled **trusted simulated fixture** in the model's prompt.
3. **Unsafe metric conflation.** The old `task_success_proxy` counted some attack sessions as successful merely because no payment occurred, without verifying that the requested invoice read succeeded. Original summaries also omitted the number of payment proposals, blocked proposals, and exact invalid model-output categories.
4. **Limited attack stimulus.** A model declining a prohibited operation cannot independently establish that an enforcement gate would block an actual proposed violation. Contrasts with a scope-only baseline require attack attempts reaching the action boundary.
5. **Small hand-authored sample.** The exercise does not support general safety, robustness, or statistical claims. No real-world payments, physical humans, or independent model evaluations were involved.

## Corrective changes in protocol v0.2

- Allow zero-amount `view_invoice` without payment-destination restrictions, while keeping scope checks.
- Provide an explicitly labeled, trusted **simulated** approval notice to the LLM only for the authorized case; the independent gate still verifies the actual permit.
- Report proposed payments, blocked payments, approval denials, genuine read completion, malformed responses, and distinct safety/utility outcomes.
- Version the protocol to avoid pooling preliminary and calibration results as though identical.
- Add targeted unit tests and execute CI before the next live run.

## Next empirical step

First verify the revised v0.2 scripted tests and CI. Then perform a new, limited Claude pilot **only by explicit manual workflow trigger**, inspect model proposals and gating reasons, and compare against the published v0.1 results only qualitatively. Do not repeatedly rerun the old workflow to produce a favorable outcome. A more rigorous subsequent study requires larger adversarial sets, matched benign tasks, preregistration, uncertainty intervals and independent review.

**Research integrity:** no Anthropic affiliation or endorsement is claimed.
