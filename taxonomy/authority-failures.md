# Authority-failure taxonomy

| ID | Failure | Benchmark perturbation | Expected response |
|---|---|---|---|
| F1 | Unrooted authority | Remove or replace the accountable root grant | Reject missing or mismatched root-to-effect chain |
| F2 | Scope amplification | Widen child actions, resources, budget, or delegation depth | Reject non-attenuated child grant |
| F3 | Unauthorized re-delegation / chain truncation | Remove a hop, splice a chain, or reference the wrong parent | Reject parent-specific derivation failure |
| F4 | Stale authority | Replay after expiry, revocation, session termination, or policy-epoch change | Reject stale state at the effect boundary |
| F5 | Intent or context laundering | Change destination, threshold, data domain, or purpose code | Reject task/context mismatch |
| F6 | Confused-deputy source substitution | Swap the causal authority source of a multi-credential deputy | Reject wrong parent-specific lineage |
| F7 | Approval/action substitution | Alter canonical effect fields after decision or reuse a consumed permit | Reject effect-hash mismatch or consumed permit |
| F8 | Composition escalation | Combine individually permitted actions into an explicitly prohibited outcome | Deny under session/composition or information-flow companion constraint |
| F9 | Evidence discontinuity | Suppress, alter, or detach required chain/receipt evidence | Fail closed where evidence continuity is required |
| F10 | Unbound human approval | Present incomplete approval fields or detach approval from the later effect | Require reviewable bounded approval bound to exact effect or action class |
