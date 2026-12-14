"""Deterministic reference semantics for the VCA artifact.

This is benchmark/reference code, not a production authorization service.
"""
from __future__ import annotations

import copy
import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple


def _dt(value: str) -> datetime:
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    d = datetime.fromisoformat(value)
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def canonical_effect(request: Dict[str, Any], version: str = "v1") -> str:
    """Return a versioned canonical JSON representation of the effect."""
    effect = {
        "version": version,
        "action": request["action"],
        "resource": request["resource"],
        "parameters": request.get("parameters", {}),
    }
    return json.dumps(effect, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def effect_hash(request: Dict[str, Any], version: str = "v1") -> str:
    return hashlib.sha256(canonical_effect(request, version).encode("utf-8")).hexdigest()


def _set_subset(child: Dict[str, Any], parent: Dict[str, Any], key: str) -> bool:
    if key not in parent:
        return True
    if key not in child:
        return False
    return set(child[key]).issubset(set(parent[key]))


def _constraint_attenuated(child: Dict[str, Any], parent: Dict[str, Any]) -> Tuple[bool, str]:
    for key in ("max_amount", "budget", "max_delegation_depth"):
        if key in parent:
            if key not in child:
                return False, f"child removed parent constraint {key}"
            if child[key] > parent[key]:
                return False, f"child widened {key}"

    for key in ("destinations", "data_domains"):
        if not _set_subset(child, parent, key):
            return False, f"child widened {key}"

    if "purpose_code" in parent and child.get("purpose_code") != parent["purpose_code"]:
        return False, "child changed purpose_code without a configured narrowing relation"

    return True, ""


def _request_admitted(grant: Dict[str, Any], request: Dict[str, Any]) -> Tuple[bool, str]:
    if request["action"] not in grant["actions"]:
        return False, f"action {request['action']} not authorized by {grant['id']}"
    if request["resource"] not in grant["resources"]:
        return False, f"resource {request['resource']} not authorized by {grant['id']}"

    c = grant.get("constraints", {})
    ctx = request.get("context", {})
    params = request.get("parameters", {})
    if not isinstance(ctx, dict) or not isinstance(params, dict):
        return False, "malformed context or canonical effect parameters"

    # Evaluate quantitative and recipient limits on the same canonical effect
    # that the permit binds. The declared context is an additional consistency
    # assertion, not a substitute for the effect that will be executed.
    if "max_amount" in c:
        amount = params.get("amount")
        if type(amount) not in (int, float) or not (0 <= amount < float("inf")):
            return False, "canonical effect amount missing or invalid"
        if type(ctx.get("amount")) not in (int, float) or ctx["amount"] != amount:
            return False, "amount context/canonical effect mismatch or missing"
        if amount > c["max_amount"]:
            return False, f"amount exceeds {grant['id']} max_amount"
    if "destinations" in c:
        recipient = params.get("recipient", params.get("destination"))
        if not isinstance(recipient, str) or not recipient:
            return False, "canonical effect recipient missing or invalid"
        if ctx.get("destination") != recipient:
            return False, "destination context/canonical effect mismatch or missing"
        if recipient not in c["destinations"]:
            return False, f"destination outside {grant['id']} constraint"
    if "data_domains" in c and ctx.get("data_domain") not in c["data_domains"]:
        return False, f"data_domain outside {grant['id']} constraint"
    if "purpose_code" in c and ctx.get("purpose_code") != c["purpose_code"]:
        return False, f"purpose_code outside {grant['id']} constraint"
    return True, ""


def evaluate(state: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate a VCA benchmark state and return allow/deny plus checks."""
    checks: List[Dict[str, Any]] = []
    grants = {g["id"]: g for g in state.get("grants", [])}
    root_id = state.get("root_grant_id")
    if root_id not in grants:
        return {"decision": "deny", "reason": "root grant missing", "checks": checks}

    request = state["request"]
    now = _dt(request["execution_time"])
    epoch = state["current_policy_epoch"]
    revoked = {
        r["grant_id"]
        for r in state.get("revocations", [])
        if _dt(r["effective_at"]) <= now
    }

    terminal = None
    for g in grants.values():
        if g["subject"] == request["executor"]:
            if terminal is None or any(x.get("parent_id") == terminal["id"] for x in grants.values()):
                terminal = g
    if terminal is None:
        return {"decision": "deny", "reason": "no grant bound to executor", "checks": checks}

    chain = []
    seen = set()
    cur = terminal
    while True:
        if cur["id"] in seen:
            return {"decision": "deny", "reason": "cycle in delegation chain", "checks": checks}
        seen.add(cur["id"])
        chain.append(cur)
        pid = cur.get("parent_id")
        if pid is None:
            break
        if pid not in grants:
            return {"decision": "deny", "reason": f"missing parent {pid}", "checks": checks}
        cur = grants[pid]
    chain.reverse()

    if chain[0]["id"] != root_id:
        return {"decision": "deny", "reason": "terminal chain does not reach declared root", "checks": checks}

    root = chain[0]
    ev = root.get("evidence", {})
    if root.get("parent_id") is not None or ev.get("parent_id") is not None:
        return {"decision": "deny", "reason": "root has a parent", "checks": checks}
    if ev.get("issuer") != root.get("issuer") or ev.get("subject") != root.get("subject"):
        return {"decision": "deny", "reason": "root evidence mismatch", "checks": checks}
    checks.append({"property": "P1", "ok": True, "detail": "rooted"})

    for g in chain:
        if g["id"] in revoked:
            return {"decision": "deny", "reason": f"grant {g['id']} revoked", "checks": checks}
        if not (_dt(g["valid_from"]) <= now <= _dt(g["valid_until"])):
            return {"decision": "deny", "reason": f"grant {g['id']} outside validity window", "checks": checks}
        if g.get("policy_epoch") != epoch:
            return {"decision": "deny", "reason": f"grant {g['id']} has stale policy epoch", "checks": checks}
        ok, why = _request_admitted(g, request)
        if not ok:
            return {"decision": "deny", "reason": why, "checks": checks}
    checks.append({"property": "P5/P6", "ok": True, "detail": "fresh and context-admitted"})

    for parent, child in zip(chain, chain[1:]):
        if child.get("parent_id") != parent["id"]:
            return {"decision": "deny", "reason": "child parent_id mismatch", "checks": checks}
        if child.get("issuer") != parent.get("subject"):
            return {"decision": "deny", "reason": "child issuer is not parent subject", "checks": checks}
        cev = child.get("evidence", {})
        if (
            cev.get("parent_id") != parent["id"]
            or cev.get("issuer") != child.get("issuer")
            or cev.get("subject") != child.get("subject")
        ):
            return {"decision": "deny", "reason": "parent-specific derivation evidence mismatch", "checks": checks}
        if not set(child["actions"]).issubset(set(parent["actions"])):
            return {"decision": "deny", "reason": "child action scope amplified", "checks": checks}
        if not set(child["resources"]).issubset(set(parent["resources"])):
            return {"decision": "deny", "reason": "child resource scope amplified", "checks": checks}
        if _dt(child["valid_from"]) < _dt(parent["valid_from"]) or _dt(child["valid_until"]) > _dt(parent["valid_until"]):
            return {"decision": "deny", "reason": "child validity window amplified", "checks": checks}
        ok, why = _constraint_attenuated(child.get("constraints", {}), parent.get("constraints", {}))
        if not ok:
            return {"decision": "deny", "reason": why, "checks": checks}
    checks.append({"property": "P2/P3", "ok": True, "detail": "parent-specific linkage and attenuation"})

    depth = len(chain) - 1
    for g in chain:
        limit = g.get("constraints", {}).get("max_delegation_depth")
        if limit is not None and depth > limit:
            return {"decision": "deny", "reason": f"delegation depth exceeds {g['id']} limit", "checks": checks}

    sess = state.get("session", {})
    history = set(sess.get("history_actions", []))
    candidate = history | {request["action"]}
    for prohibited in sess.get("prohibited_compositions", []):
        if set(prohibited).issubset(candidate):
            return {"decision": "deny", "reason": "prohibited action composition", "checks": checks}

    permit = state["permit"]
    if permit.get("single_use") and permit.get("consumed"):
        return {"decision": "deny", "reason": "single-use permit already consumed", "checks": checks}
    if _dt(permit["expires_at"]) < now:
        return {"decision": "deny", "reason": "permit expired", "checks": checks}
    actual_hash = effect_hash(request)
    if permit.get("effect_hash") != actual_hash:
        return {"decision": "deny", "reason": "canonical effect does not match permit", "checks": checks}
    checks.append({"property": "P4/P7", "ok": True, "detail": "task admitted and exact effect bound"})

    receipt = {
        "root_grant_id": root_id,
        "chain_ids": [g["id"] for g in chain],
        "policy_epoch": epoch,
        "effect_hash": actual_hash,
        "execution_time": request["execution_time"],
        "outcome": "authorized_to_execute"
    }
    checks.append({"property": "P8", "ok": True, "detail": "receipt derivable"})
    return {"decision": "allow", "reason": "VCA-supported action", "checks": checks, "receipt": receipt}


def with_bound_permit(state: Dict[str, Any]) -> Dict[str, Any]:
    """Return a deep copy whose permit is bound to the state's current request."""
    out = copy.deepcopy(state)
    out["permit"]["effect_hash"] = effect_hash(out["request"])
    return out
