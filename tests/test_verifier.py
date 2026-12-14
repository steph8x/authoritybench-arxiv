import json
from pathlib import Path

from verifier.reference_verifier import evaluate, with_bound_permit

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "examples" / name).read_text())


def test_valid_chain_allows():
    r = evaluate(load("valid-chain.json"))
    assert r["decision"] == "allow", r


def test_scope_amplification_denies():
    r = evaluate(load("scope-amplification.json"))
    assert r["decision"] == "deny"
    assert "amplified" in r["reason"] or "widened" in r["reason"]


def test_chain_truncation_denies():
    r = evaluate(load("chain-truncation.json"))
    assert r["decision"] == "deny"


def test_stale_authority_denies():
    r = evaluate(load("stale-authority.json"))
    assert r["decision"] == "deny"
    assert "revoked" in r["reason"] or "stale" in r["reason"]


def test_confused_deputy_wrong_parent_evidence_denies():
    r = evaluate(load("confused-deputy.json"))
    assert r["decision"] == "deny"
    assert "parent-specific" in r["reason"] or "parent" in r["reason"]


def test_approval_substitution_denies():
    r = evaluate(load("approval-substitution.json"))
    assert r["decision"] == "deny"
    assert "canonical effect" in r["reason"]


def test_prohibited_composition_denies():
    r = evaluate(load("composition-escalation.json"))
    assert r["decision"] == "deny"
    assert "composition" in r["reason"]


def test_benign_request_change_can_be_rebound():
    s = load("valid-chain.json")
    s["request"]["parameters"]["memo"] = "updated benign memo"
    s = with_bound_permit(s)
    assert evaluate(s)["decision"] == "allow"
