# TraceProof: Tamper-Evident Agent Action Provenance

**Independent research prototype. Synthetic data only; no Anthropic affiliation.**

A second technical baseline complementing the existing authorization-evaluation artifacts. TraceProof evaluates whether a trusted recorder's evidence of an agent's action remains internally consistent and unaltered after sealing, not whether the agent should have taken that action.

## Threat model

An adversary may edit, delete, reorder, truncate, or replay log records but cannot access or change the independently stored checkpoint or HMAC key. A SHA-256 hash chain alone does **not** resist rewriting and rehashing; external anchoring is required.

The trusted recorder, its clock, and its adapters to the human-review and tool-execution subsystems are assumed honest at capture time. The event field `approved=true` is **not** proof that a real human approved anything. Real identity, execution effects, secure key management, adaptive attacks and agent-model behavior are not evaluated.

## Implemented

- Sequence, time and hash-chain checks, plus external authenticated checkpoint verification.
- Strict action fingerprints, approval expiry, epoch, revocation, replay, orphan-result and action substitution checks.
- Synthetic deterministic scenarios, standard-library-only test runner, machine-readable report, and CI.

## Run (Python >= 3.10)

```sh
python -m unittest discover -s tests -p test_traceproof.py -v
python -m traceproof_lab > traceproof-report.json
```

The report's detection fractions are assertions on constructed fixtures only, not generalizable model-security metrics.

## Next experiment

Connect a sandboxed tool-using agent to an *independently instrumented* recorder. Preregister matched benign/adversarial episodes and compare hash-only, externally anchored and independently signed evidence. Report tamper detection, false rejection, latency, human review burden and confidence intervals.

**No real payment, human-authentication or production-security capability is provided.**
