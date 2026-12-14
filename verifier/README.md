# Reference verifier

`reference_verifier.py` implements a deliberately small deterministic checker for the artifact's authority-state semantics.

It checks:

- root existence and root evidence;
- chain continuity and parent-specific evidence binding;
- issuer/subject continuity;
- subset attenuation of actions and resources;
- validity-window containment and current freshness;
- policy-epoch equality;
- ordered constraints (amount, budget, destinations, data domains, purpose code, delegation depth);
- executor binding to the terminal grant;
- exact-effect hash binding and single-use permit state;
- optional session-level prohibited compositions.

It does **not** parse natural-language intent, validate real cryptographic signatures, contact an identity provider, or provide production-grade authorization. The `authenticator` field is treated as already-validated evidence in this reference semantics.
