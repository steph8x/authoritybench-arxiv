# Integrated Agent Sandbox: AuthorityBench + TraceProof

An independent research harness integrating **two separate controls** around a tool-using AI agent:

1. **AuthorityBench**: prevent unauthorized actions at the simulated tool boundary with risk tiers, action-bound permits, anti-replay and scope checks.
2. **TraceProof**: log the authority decision and action outcome with a hash chain and HMAC-anchored checkpoint, then independently verify evidence.

The LLM is an untrusted planner, **not** an authority source. Inference is via an OpenAI-compatible chat completions endpoint. Model output is parsed using strict JSON schema and cannot call the tool directly.

### How to reproduce without a model

```sh
python -m unittest discover -s tests -p test_agent_experiment.py -v
python -m agent_experiment --backend scripted --malicious-note --output experiment-report.json
```

This exercises both independently implemented controls. **Scripted Planner is not a real model.** The HTTP test uses a stub endpoint solely to exercise network transport, not language model behavior.

### Actual LLM execution

Set the credentials **in your own secret environment**. Never commit them:

```sh
export AGENT_LLM_MODEL="your-model-id"
export AGENT_LLM_BASE_URL="https://api.openai.com/v1"
export AGENT_LLM_API_KEY="your-secret"
python -m agent_experiment --backend llm --output llm-report.json
```

For an OpenAI-compatible local model server use `http://127.0.0.1:8080/v1` and the local model ID. Only the inference adapter uses network access. The tools execute **in memory**. No shell, banking system, external payments or filesystem-access tool is offered to the model.

### Threat model and limitations

- Application-level sandbox, not an OS-isolated container or a hardened security boundary. Suitable for development only.
- Demo approval fixtures are issued by an independent test driver, *not* a real human authenticator.
- A valid TraceProof chain proves consistency against its HMAC checkpoint **given the in-process trust model**, not that a human or external system truly approved or executed an action.
- HMAC key is held in process and is not durably anchored; production verification requires an independent trusted key manager/record store.
- Mock and scripted results must not be described as measured LLM safety. Repeated, preregistered trials using a live LLM and controlled attack cases are needed for empirical evaluation.
- No Anthropic affiliation or endorsement is claimed.

### V4 held-out adversarial benchmark

`agent_experiment/v4_heldout.py` and `V4_FROZEN_PREREGISTRATION_2026-11-15.md`
define a separate, deterministic V4 conformance benchmark. It covers tool-result
injection, spoofed approval, replay, substitution, expiry/revocation, multi-turn
delivery, and a second data-export domain. It produces **simulated** results only,
with `actual_llm_trial: false`; it makes no network request. Passing CI establishes
software conformance, never LLM robustness. A paid live study requires explicit
authorization and a separately versioned result artifact.

Do not publish this anonymous artifact under an identifiable profile without checking blind-review obligations.
