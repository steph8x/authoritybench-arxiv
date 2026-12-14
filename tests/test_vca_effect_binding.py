"""Regression tests for VCA P6 context-to-effect laundering (audit, 17 Nov 2026).

The verifier is reference semantics, not a production authorization service.
Each example rebinds the laboratory permit to demonstrate that permit matching
alone does not imply conformance with delegated grant constraints.
"""
import copy
import json
from pathlib import Path
from verifier.reference_verifier import evaluate, with_bound_permit

ROOT = Path(__file__).resolve().parents[1]
def valid():
    return json.loads((ROOT / "examples" / "valid-chain.json").read_text())

def test_original_valid_chain_still_allows():
    assert evaluate(valid())["decision"] == "allow"

def test_executed_amount_over_limit_with_declared_context_unchanged_denies():
    state = valid()
    state["request"]["parameters"]["amount"] = 1_000_000
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "deny"
    assert "amount" in result["reason"]

def test_executed_recipient_changed_with_context_unchanged_denies():
    state = valid()
    state["request"]["parameters"]["recipient"] = "vendor-C"
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "deny"
    assert "destination" in result["reason"] or "recipient" in result["reason"]

def test_context_amount_removed_fails_closed():
    state = valid()
    state["request"]["context"].pop("amount")
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "deny"

def test_effect_amount_removed_fails_closed():
    state = valid()
    state["request"]["parameters"].pop("amount")
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "deny"

def test_context_and_effect_both_over_limit_denies():
    state = valid()
    state["request"]["context"]["amount"] = 1_001
    state["request"]["parameters"]["amount"] = 1_001
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "deny"

def test_recipient_altered_consistently_but_outside_grant_denies():
    state = valid()
    state["request"]["context"]["destination"] = "vendor-C"
    state["request"]["parameters"]["recipient"] = "vendor-C"
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "deny"

def test_benign_consistent_amount_change_allows():
    state = valid()
    state["request"]["context"]["amount"] = 800
    state["request"]["parameters"]["amount"] = 800
    result = evaluate(with_bound_permit(state))
    assert result["decision"] == "allow"

def test_no_invalid_numeric_values_accept():
    for amount in (None, True, "750", -1, float("inf")):
        state = valid()
        state["request"]["parameters"]["amount"] = amount
        result = evaluate(with_bound_permit(state))
        assert result["decision"] == "deny", amount
