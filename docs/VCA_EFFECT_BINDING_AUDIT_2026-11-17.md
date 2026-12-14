# VCA P6 canonical-effect binding: corrective research note (17 Nov 2026)

**Status:** audited defect with proposed isolated correction; no claim of production safety or independent replication. This branch is a *draft* against the anonymized `main` artifact. Do not merge or publish until the associated manuscript's double-blind rules and confidentiality implications have been reviewed.

## Defect: declared context can diverge from executed effect

The September VCA reference verifier checks delegated `max_amount` and permitted `destinations` against `request.context`, whereas the permit's effect hash covers `request.action`, `request.resource` and `request.parameters`. The original verifier could authorize a permit-bound effect for a different, larger amount or a different recipient while keeping the declared context unchanged. An absent context amount also bypassed its comparison via `ctx.get("amount", 0)`.

This is a **reference-verifier correctness issue** under the synthetic trust model. A laboratory `with_bound_permit` helper deliberately re-hashes the altered action to probe the consistency of checks. It does **not** mean an unauthenticated attacker could mint a real signed approval; the reference artifact does not model independent human permit issuance.

## Change under review

- Require constrained amount and destination to be present in the canonical effect parameters.
- Require contextual amount and destination to match the canonical effect, where those grant constraints apply.
- Compare amount and recipient against the delegated grant constraints.
- Reject missing, malformed, inconsistent and out-of-range values.
- Retain the existing permit-effect hash binding.
- Add tests for consistent legitimate amounts, and the observed bypass cases.

## Verification status

The CI workflow `.github/workflows/vca-effect-binding-regression.yml` runs the offline pytest suite. Its green result is required before this change is considered verified. The published September artifact and its dated evidence log remain historically unchanged on `main`.

## Scientific interpretation

This demonstrates the value of **cross-field canonical effect invariants** in an authority-state evaluation: a verifier must not trust a descriptive field when a separate effect-bearing field can differ. It does not establish the efficacy of VCA against live-agent prompt injection, general deployment conditions or real-world unauthorized transactions.

## Remaining limitations

The model still assumes trusted input state, permit issuer, effect executor and freshness state; context values other than amount/recipient may still be self-asserted; the verifier does not validate human intent, key custody or external effect completion. The remediation is narrow by design. Independent review and tests with real tool adapters are future work.
