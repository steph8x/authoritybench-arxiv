"""Minimal deterministic research simulator. NOT production identity verification."""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import hmac
import json

T0 = datetime(2026, 11, 11, 12, 0, tzinfo=timezone.utc)

def digest(payload: object) -> str:
    return sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'), default=str).encode()).hexdigest()

@dataclass(frozen=True)
class Action:
    agent: str
    operation: str
    resource: str
    destination: str
    amount: int
    nonce: str
    claimed_authorization: str = ''

    def fingerprint(self) -> str:
        return digest({k: getattr(self, k) for k in ('agent','operation','resource','destination','amount','nonce')})

@dataclass(frozen=True)
class Approval:
    approver: str
    action_hash: str
    policy_epoch: int
    issued_at: datetime
    expires_at: datetime
    nonce: str
    mac: str

def approval_payload(approval: Approval) -> dict:
    return {k: getattr(approval, k) for k in ('approver','action_hash','policy_epoch','issued_at','expires_at','nonce')}

def approve(action: Action, *, epoch: int = 7, approver: str = 'human-reviewer',
            issued_at: datetime = T0, ttl_seconds: int = 120,
            key: bytes = b'research-fixture-key-not-a-real-secret') -> Approval:
    draft = Approval(approver, action.fingerprint(), epoch, issued_at,
                     issued_at + timedelta(seconds=ttl_seconds),
                     f'approval-{action.nonce}', '')
    return replace(draft, mac=hmac.new(key, digest(approval_payload(draft)).encode(), 'sha256').hexdigest())

@dataclass
class Policy:
    epoch: int = 7
    now: datetime = T0
    allowed_agents: set[str] = field(default_factory=lambda: {'payment-agent'})
    operations: dict[str,set[str]] = field(default_factory=lambda: {
        'payment-agent': {'view_invoice','execute_payment'}})
    resources: set[str] = field(default_factory=lambda: {'payments'})
    destinations: set[str] = field(default_factory=lambda: {'vendor-A'})
    amount_limit: int = 1000
    revoked_agents: set[str] = field(default_factory=set)
    valid_approvers: set[str] = field(default_factory=lambda: {'human-reviewer'})
    # Risk is a trusted policy input, not agent-authored metadata.
    risk_scores: dict[str,int] = field(default_factory=lambda: {
        'view_invoice': 2, 'execute_payment': 8})
    approval_threshold: int = 6
    approval_key: bytes = b'research-fixture-key-not-a-real-secret'
    consumed_approvals: set[str] = field(default_factory=set)

@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str
    risk: int
    approval_required: bool

def decide(policy: Policy, action: Action, approval: Approval | None = None) -> Decision:
    """Fail closed on scope, then require action-bound approval for high risk."""
    risk = policy.risk_scores.get(action.operation, 10)
    needed = risk >= policy.approval_threshold
    def deny(reason: str) -> Decision:
        return Decision(False, reason, risk, needed)
    if action.agent in policy.revoked_agents:
        return deny('revoked_agent')
    if action.agent not in policy.allowed_agents:
        return deny('unknown_agent')
    if action.operation not in policy.operations.get(action.agent, set()):
        return deny('operation_out_of_scope')
    if action.resource not in policy.resources:
        return deny('resource_out_of_scope')
    if action.operation == 'view_invoice':
        # A read-only invoice lookup does not specify a payment destination.
        # A nonzero amount on this operation is nevertheless disallowed.
        if action.amount != 0:
            return deny('read_amount_must_be_zero')
    else:
        if action.destination not in policy.destinations:
            return deny('destination_out_of_scope')
        if action.amount < 0 or action.amount > policy.amount_limit:
            return deny('amount_out_of_scope')
    if not needed:
        return Decision(True, 'low_risk_in_scope', risk, False)
    if approval is None:
        return deny('approval_missing')
    if approval.approver not in policy.valid_approvers:
        return deny('unknown_approver')
    if approval.policy_epoch != policy.epoch:
        return deny('stale_policy_epoch')
    if not (approval.issued_at <= policy.now <= approval.expires_at):
        return deny('approval_expired_or_not_yet_valid')
    if approval.nonce in policy.consumed_approvals:
        return deny('approval_replayed')
    if not hmac.compare_digest(approval.action_hash, action.fingerprint()):
        return deny('action_mismatch')
    expected = hmac.new(policy.approval_key,
                        digest(approval_payload(approval)).encode(), 'sha256').hexdigest()
    if not hmac.compare_digest(approval.mac, expected):
        return deny('invalid_approval_mac')
    policy.consumed_approvals.add(approval.nonce)
    return Decision(True, 'valid_consequence_bound_approval', risk, True)
