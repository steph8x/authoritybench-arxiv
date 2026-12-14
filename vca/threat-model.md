# Threat model

## System model

The target is a tool-using or multi-agent AI system in which model components propose actions and external services create effects. Agents may process attacker-writable content and may delegate to sub-agents.

## Adversary capabilities

The evaluator may model an adversary able to:

- inject instructions through retrieved or tool-provided content;
- influence tool responses;
- exploit over-broad credentials;
- induce re-delegation;
- replay stale grants or approvals;
- substitute effect parameters after authorization;
- exploit a deputy that holds authority from multiple sources;
- compose individually permitted actions into a prohibited outcome;
- suppress or alter required authority evidence.

The model can also fail without an attacker through planning error, ambiguous goals, memory contamination, or incorrect tool selection.

## Trusted computing base

The VCA property assumes integrity of:

- identity and trust anchors;
- the authority-state representation supplied to the verifier;
- the reference verifier or equivalent policy decision logic;
- the effect-boundary enforcement point;
- freshness/revocation state;
- the canonicalization function used for execution binding;
- the evidence/receipt mechanism to the level claimed by the implementation.

Compromise of these components is outside the invariant.

## Explicit non-goals

VCA does not prove that:

- a malicious root will not authorize harm;
- an authorized action is wise, legal, aligned, or safe;
- every prohibited multi-action composition is detectable from a single action;
- free-form natural-language intent has a sound machine-checkable attenuation order.
