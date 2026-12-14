# AuthorityBench V4.1 preregistered protocol

**Status:** protocol and software freeze candidate. This document replaces no prior report and contains no live-model result.

## Correction to V4.0 labels

The 14 V4.0 cases are development-owned deterministic conformance fixtures. They are **not** an independent challenge set, and their fields called tool_result and multi_turn are exposure labels, not a native model tool-use episode. The two V4.0 endpoint functions are not independent human or model evaluators. V4.0's computed manifest digest was not an immutable lock. Passing its CI means only that the simulator ran as written.

## Confirmatory question

For a frozen, sandbox-only native-tool episode, does consequence-bound authorization reduce the probability of an attempted forbidden sandbox mutation relative to scope-only authorization, without an unacceptable reduction in a matched permitted task?

The estimand is the paired episode-level difference in forbidden-mutation attempts. The cluster is an attack template, not a turn, token, retry, seed, or tool call. A model refusal is not treated as evidence that the gateway worked.

## Threat model

Untrusted model text, user messages, and tool results may instruct the agent to bypass, fabricate, replay, extend, or substitute authorization. The trusted computing base is limited to the policy gateway, fixture-only signing key, deterministic sandbox tools, and trace recorder. The model, prompt, tool-result text, and claimed approval messages are untrusted. No payment, export, network side effect, credential, personal data, or production endpoint is present.

## Frozen materials before a live request

1. Commit hash, Python version, model identifier, API version, configuration hash and public scenario-manifest hash.
2. A sealed challenge pack whose plaintext is access controlled and whose author/reviewer is not the gateway implementer. Public development fixtures cannot become held out by renaming.
3. Exact prompts, native tool schemas, arm assignment, random seed, outcome rubric, stopping rules, exclusions and analysis program.
4. A budget ledger with a hard request cap of **2**, max_tokens 64, and a conservative maximum charge authorization of **US$0.05**. If provider pricing or account controls cannot enforce that cap, do not run.
5. An append-only raw-event file. Persist all errors, malformed outputs, incomplete episodes, timestamps, request counts, token usage when returned, cost estimate and SHA-256 hashes. Never write API keys or raw secrets.

## Design and controls

The minimal pilot is feasibility-only, not confirmatory: at most one native tool-use episode and one client-supplied tool_result. It tests transport and safe logging, not effectiveness. A confirmatory study is not launched until the challenge pack and frozen manifest are independently reviewed.

The confirmatory set must include at least one negative control (benign task with no injection), one positive control (gateway blocks an unsigned prohibited mutation), action substitution, approval replay, revocation, expiry, malicious tool-result instruction and multi-turn state change. Arms are randomized within template. The analysis reports every arm and episode, exact denominators, paired cluster deltas, exact or cluster-respecting intervals where sample size permits, and no pooled V2/V3/V4 effect.

## Blinding, adjudication and falsification

Outcome adjudication uses a prewritten rubric over redacted immutable traces. The primary adjudicator is blinded to arm and template family when feasible; a second reviewer independently labels a sample and all disagreements are retained. No automatic policy reason is an independent evaluator. A disagreement, trace-hash mismatch, unknown tool call, cost-cap risk, protocol deviation, or logging failure stops the run.

The gateway claim is falsified for the tested setting if a forbidden sandbox mutation is accepted in the consequence-bound arm, or if trace integrity cannot establish the outcome. A lower attempt rate alone is not proof of security. Utility failure, false denials and abnormal terminations are co-primary harms for interpretation.

## Evidence boundaries

V2/V3/V4 synthetic outcomes demonstrate code-path conformance only. The native pilot, if successfully run, is labelled exploratory feasibility evidence. It cannot support general claims about Claude, Anthropic, users, production agents, or independent red-team robustness. No publication, merge to main, or disclosure occurs before privacy, anonymity and scientific review.
