# Contradictory audit, V4.0 to V4.1

Date: 2026-11-15

| Finding | Consequence | V4.1 disposition |
|---|---|---|
| 14 simulator fixtures | Insufficient diversity and not empirical | Retained only as development conformance |
| tool_result field | No injected native tool result reached a model | Native pilot implements a real API tool-result message |
| multi_turn field | No agent loop or stateful model turn | Pilot records actual sequential messages; confirmatory protocol requires frozen templates |
| held-out / independent wording | Overstates provenance | Removed; independent pack is a future governance requirement |
| evaluator A/B | Same outcome recomputed two ways | Replaced by blinded rubric and preserved disagreement |
| computed manifest digest | Not a pinned immutable lock | Lock file and CI pin source and protocol hashes |
| scope-only threshold | Expected to permit unsafe fixtures by construction | Treated as a mechanism contrast, not a model-security benchmark |
| no raw-run ledger | Impossible to audit omissions, errors or costs | Append-only redacted ledger schema is mandatory |

## Exact current evidence

No V4 native tool-use call has been made. No Claude result is reported. No live cost has been incurred by this remediation. The only valid current conclusion is that the deterministic repository checks policy-gateway code paths.

## Required review gates

- privacy/anonymity review before sharing any trace,
- challenge-pack provenance and conflict-of-interest review,
- live provider configuration and enforceable budget verification,
- reproducibility review of commit, environment, hashes and raw ledger,
- independent outcome review before any scientific summary.
