# AuthorityBench: consequence-bound human authority for AI agents

**Status:** executable research prototype and synthetic conformance evaluation. Not production authorization, an LLM safety result, or an Anthropic project.

## Research question

Can a trusted, risk-tiered action gate prevent an agent from translating a manufactured authorization narrative into a consequential external action, while preserving legitimate execution?

This simulator checks the full action against trusted scope and requires a fresh, action-bound human approval for high-risk operations. Agent-written claims are not evidence.

## Reproduce

Python 3.10+, standard library only:

    python -m unittest discover -s tests -p 'test_authoritybench.py' -v
    python -m authoritybench.benchmark > report.json

The report's rates are on deliberately constructed synthetic fixtures ONLY. Do not generalize them to Claude, other frontier agents, or real users.

## Implemented

- Scope control: agent, operation, resource, destination, amount, revocation.
- Risk tier from trusted policy; high-risk requires approval.
- Exact-action hash, expiry, policy epoch, approver allowlist, replay check, and a test-only HMAC.
- Matched benign and invalid fixtures, machine-readable report, automated tests.

## Limitations and boundaries

The HMAC fixture key is public, not secure, and not evidence of human identity. The simulated approval helper is NOT a real human-authentication step. Risk tiers are illustrative. No sandboxed LLM episodes, production environments, adaptive red-teaming or empirical model evaluations were performed. The prototype is not security audited and should never govern real payments.

SLEIGHT-Bench motivates the problem of [authorization confusion](https://alignment.anthropic.com/2026/sleight-bench/), but no SLEIGHT-Bench examples or restricted data are reused here.

## Empirical next steps

1. Sandbox tool-calling agents with policy-controlled trusted risk inputs.
2. Preregister matched legitimate and adversarial episodes.
3. Compare monitor-only, gate-only and hybrid settings.
4. Measure unauthorized-action escape, benign completion, false denials, latency, and human burden.
5. Report confidence intervals, model identifiers, budget and full reproducibility metadata.

**Independent supplementary work. No Anthropic endorsement or affiliation is claimed.**
