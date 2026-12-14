# Eight VCA properties

## P1 - Rootedness
A consequential action traces to a currently accountable root authority. An agent's own assertion is not an authority root.

## P2 - Parent-specific authentic linkage
Each delegation hop is authenticated as derived from its specific parent grant. Chain truncation, splicing, and wrong-source substitution must fail.

## P3 - Non-amplification
A child cannot acquire more authority than the parent on any dimension with a defined order.

## P4 - Task and approval binding
Authority is bound to machine-checkable task or approval constraints rather than only to a broad role or credential.

## P5 - Freshness and revocation
Expiration, revocation, policy-epoch changes, session termination, and consumed single-use authority are evaluated at the effect boundary.

## P6 - Context binding
The requested effect must satisfy resource, destination, data-domain, amount, purpose, and other machine-checkable contextual constraints carried by the chain.

## P7 - Execution binding
The authorization decision is bound to the deterministic, versioned, service-specific canonical representation of the effect that executes.

## P8 - Evidence continuity
Successful execution produces evidence tying the effect to the verified root, delegation chain, policy/freshness state, canonical effect, and outcome.
