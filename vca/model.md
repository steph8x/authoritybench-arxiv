# Verifiable Chain of Authority model

## Authority grant

An authority grant is represented as:

`g = <issuer, subject, actions, resources, constraints, validity, parent_id, evidence>`

The benchmark representation uses stable grant identifiers. A non-root grant must identify the exact parent grant from which it is derived.

## Action request

An action request is represented as:

`q = <executor, action, resource, parameters, execution_time, context>`

The effectful service deterministically canonicalizes the effect-relevant fields. The authorization permit is bound to the digest of that canonical representation.

## Parent-specific derivation

A child grant is not considered linked merely because its issuer also possesses the putative parent. The evidence for the child must bind:

1. the child grant identifier and contents;
2. the issuer and subject;
3. the stable identifier of the specific parent grant.

This prevents a multi-credential deputy from presenting a narrow parent in the visible chain while actually exercising authority obtained from an unrelated broader grant.

## Attenuation

This artifact defines attenuation only over deterministic fields:

- child action set must be a subset of the parent action set;
- child resource set must be a subset of the parent resource set;
- child validity interval must be contained in the parent interval;
- child budget cannot exceed parent budget when both are present;
- child destination and data-domain sets cannot widen parent sets;
- a child's declared delegation-depth bound cannot exceed the parent's bound, and the realized chain must remain within every ancestor's bound;
- a machine-readable purpose code must match or be narrowed by an explicitly configured relation.

The artifact does not attempt to prove attenuation for unconstrained natural-language purpose.

## VCA-supported action

A request is VCA-supported when all of the following hold:

1. the chain begins at a root explicitly accepted as accountable by the benchmark or deployment policy;
2. every child is authentically and specifically derived from its stated parent;
3. every child is attenuated from its parent on defined ordered dimensions;
4. task and approval constraints admit the requested effect;
5. no grant in the chain is expired or revoked at the point of action;
6. context constraints admit the execution context;
7. the permit is bound to the canonical representation of the effect that executes;
8. the enforcement path guarantees that successful execution produces durable evidence causally tying the effect to the verified chain, policy state, and outcome.

The verifier returns `allow` only when these checks pass.
