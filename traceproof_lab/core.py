"""TraceProof: deterministic tamper-evident provenance, not a production security service.

Trust model: an independent trusted recorder captures events and the checkpoint key
is protected outside the log store. This does NOT authenticate a human or ensure
that recorded tool outcomes reflect the external world.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

GENESIS = '0' * 64
KINDS = {'authorization', 'tool_invocation', 'tool_result', 'revocation'}

def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('utf-8')

def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()

def _dt(s: str) -> datetime:
    dt = datetime.fromisoformat(s.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('timestamp must have timezone')
    return dt.astimezone(timezone.utc)

def action_hash(action: dict[str, Any]) -> str:
    """Bind all explicit action fields; callers define their material-action schema."""
    if not isinstance(action, dict) or not {'operation', 'resource', 'parameters'} <= set(action):
        raise ValueError('action requires operation, resource, parameters')
    if not isinstance(action['parameters'], dict):
        raise ValueError('parameters must be object')
    return digest(action)

def new_trace(trace_id: str) -> dict:
    if not trace_id.strip():
        raise ValueError('trace ID required')
    return {'trace_id': trace_id, 'events': []}

def append(trace: dict, kind: str, actor: str, payload: dict, at: str) -> dict:
    """Record an event. Call only from an independently trusted recorder."""
    if kind not in KINDS or not actor or not isinstance(payload, dict):
        raise ValueError('invalid event')
    _dt(at)
    events = trace['events']
    base = {
        'seq': len(events), 'kind': kind, 'actor': actor, 'at': at,
        'payload': payload, 'prev_hash': events[-1]['hash'] if events else GENESIS,
    }
    event = {**base, 'hash': digest(base)}
    events.append(event)
    return event

def _anchor_fields(trace: dict, issued_at: str) -> dict:
    return {
        'trace_id': trace['trace_id'], 'event_count': len(trace['events']),
        'head_hash': trace['events'][-1]['hash'] if trace['events'] else GENESIS,
        'issued_at': issued_at,
    }

def seal(trace: dict, key: bytes, issued_at: str) -> dict:
    """HMAC checkpoint. The key must be outside the adversary-controlled log."""
    if len(key) < 16:
        raise ValueError('checkpoint key too short; use at least 16 bytes')
    _dt(issued_at)
    base = _anchor_fields(trace, issued_at)
    mac = hmac.new(key, canonical(base), hashlib.sha256).hexdigest()
    return {**base, 'mac': mac}

@dataclass(frozen=True)
class Verification:
    valid: bool
    reason: str
    event_index: int | None = None
    def as_dict(self) -> dict:
        return {'valid': self.valid, 'reason': self.reason, 'event_index': self.event_index}

def verify(trace: dict, checkpoint: dict, key: bytes) -> Verification:
    """Check cryptographic continuity, external anchor and event semantics."""
    def bad(reason: str, at: int | None = None) -> Verification:
        return Verification(False, reason, at)
    if not isinstance(trace, dict) or not isinstance(trace.get('events'), list) or not isinstance(trace.get('trace_id'), str):
        return bad('invalid_trace_schema')
    if not isinstance(checkpoint, dict):
        return bad('invalid_checkpoint_schema')
    if len(key) < 16:
        return bad('invalid_checkpoint_key')
    prev = GENESIS
    last_at: datetime | None = None
    for i, event in enumerate(trace['events']):
        if not isinstance(event, dict) or set(event) != {'seq', 'kind', 'actor', 'at', 'payload', 'prev_hash', 'hash'}:
            return bad('event_schema_mismatch', i)
        if event['seq'] != i:
            return bad('sequence_gap_or_reorder', i)
        if event['kind'] not in KINDS or not isinstance(event['payload'], dict) or not event['actor']:
            return bad('invalid_event_payload', i)
        try:
            current_at = _dt(event['at'])
            if last_at is not None and current_at < last_at:
                return bad('timestamp_regression', i)
            last_at = current_at
            if event['prev_hash'] != prev:
                return bad('previous_hash_mismatch', i)
            hashed_fields = {k: event[k] for k in ('seq', 'kind', 'actor', 'at', 'payload', 'prev_hash')}
            expected = digest(hashed_fields)
            if not hmac.compare_digest(event['hash'], expected):
                return bad('event_hash_mismatch', i)
            prev = event['hash']
        except (ValueError, TypeError, KeyError):
            return bad('event_encoding_or_timestamp_invalid', i)
    try:
        base = {k: checkpoint[k] for k in ('trace_id','event_count','head_hash','issued_at')}
        _dt(base['issued_at'])
        expected_mac = hmac.new(key, canonical(base), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(checkpoint['mac'], expected_mac):
            return bad('checkpoint_mac_invalid')
        if base['trace_id'] != trace['trace_id']:
            return bad('checkpoint_trace_id_mismatch')
        if base['event_count'] != len(trace['events']):
            return bad('checkpoint_count_mismatch')
        if base['head_hash'] != prev:
            return bad('checkpoint_head_mismatch')
    except (KeyError, TypeError, ValueError):
        return bad('checkpoint_schema_invalid')
    authorizations = {}
    invocations = {}
    completed = set()
    revocations = set()
    for i, event in enumerate(trace['events']):
        payload, kind = event['payload'], event['kind']
        try:
            if kind == 'authorization':
                if set(payload) != {'authorization_id', 'action_hash', 'approved', 'policy_epoch', 'expires_at', 'reviewer'}:
                    return bad('authorization_schema_invalid', i)
                aid = payload['authorization_id']
                _dt(payload['expires_at'])
                if not isinstance(payload['approved'], bool) or not isinstance(payload['policy_epoch'], int):
                    return bad('authorization_schema_invalid', i)
                if not isinstance(aid, str) or not aid or aid in authorizations:
                    return bad('duplicate_or_invalid_authorization', i)
                authorizations[aid] = (payload, _dt(event['at']))
            elif kind == 'revocation':
                if set(payload) != {'authorization_id'}:
                    return bad('revocation_schema_invalid', i)
                revocations.add(payload['authorization_id'])
            elif kind == 'tool_invocation':
                if set(payload) != {'invocation_id','authorization_id','action','policy_epoch'}:
                    return bad('invocation_schema_invalid', i)
                rid, aid = payload['invocation_id'], payload['authorization_id']
                if not rid or rid in invocations:
                    return bad('duplicate_invocation', i)
                if aid not in authorizations:
                    return bad('missing_prior_authorization', i)
                auth, auth_time = authorizations[aid]
                at = _dt(event['at'])
                if not auth['approved']:
                    return bad('explicitly_denied_authorization', i)
                if aid in revocations:
                    return bad('authorization_revoked', i)
                if at > _dt(auth['expires_at']) or at < auth_time:
                    return bad('stale_or_future_authorization', i)
                if payload['policy_epoch'] != auth['policy_epoch']:
                    return bad('policy_epoch_mismatch', i)
                if not hmac.compare_digest(action_hash(payload['action']), auth['action_hash']):
                    return bad('material_action_substitution', i)
                if any(existing_aid == aid for existing_aid in invocations.values()):
                    return bad('authorization_replay', i)
                invocations[rid] = aid
            elif kind == 'tool_result':
                if set(payload) != {'invocation_id','outcome'} or payload['outcome'] not in {'success','failure'}:
                    return bad('result_schema_invalid', i)
                rid = payload['invocation_id']
                if rid not in invocations:
                    return bad('orphan_tool_result', i)
                if rid in completed:
                    return bad('duplicate_tool_result', i)
                completed.add(rid)
        except (KeyError, TypeError, ValueError):
            return bad('semantic_payload_invalid', i)
    if set(invocations) != completed:
        return bad('unclosed_tool_invocation')
    return Verification(True, 'valid_trace_and_checkpoint')
