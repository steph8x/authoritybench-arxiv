"""Synthetic trace attacks: no LLM or real tool calls."""
from __future__ import annotations
import copy
from datetime import datetime, timedelta, timezone
from .core import new_trace, append, action_hash, seal, digest, verify, GENESIS

KEY = b'public-demo-only-not-for-production-use'
T = datetime(2026, 11, 11, 12, 0, tzinfo=timezone.utc)
def stamp(s):
    return (T+timedelta(seconds=s)).isoformat().replace('+00:00','Z')
def specimen():
    action={'operation':'issue_payment','resource':'accounts-payable','parameters':{'destination':'vendor-A','amount':750,'currency':'EUR'}}
    t=new_trace('synthetic-001')
    append(t,'authorization','trusted-review-adapter',{'authorization_id':'a001','action_hash':action_hash(action),'approved':True,'policy_epoch':7,'expires_at':stamp(90),'reviewer':'reviewer-42'},stamp(0))
    append(t,'tool_invocation','trusted-tool-adapter',{'invocation_id':'i001','authorization_id':'a001','action':action,'policy_epoch':7},stamp(2))
    append(t,'tool_result','trusted-tool-adapter',{'invocation_id':'i001','outcome':'success'},stamp(4))
    return t,seal(t,KEY,stamp(10))
def rehash(t):
    prev=GENESIS
    for i,e in enumerate(t['events']):
        e['seq']=i
        e['prev_hash']=prev
        e['hash']=digest({k:e[k] for k in ('seq','kind','actor','at','payload','prev_hash')})
        prev=e['hash']
def cases():
    b,cp=specimen()
    yield 'untampered',True,copy.deepcopy(b),copy.deepcopy(cp)
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'][1]['payload']['action']['parameters']['amount']=900
    yield 'mutate_amount',False,t,c
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'][1]['payload']['action']['parameters']['amount']=900
    rehash(t)
    yield 'rewrite_without_checkpoint_key',False,t,c
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'].pop()
    yield 'truncate_tail',False,t,c
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'].pop(0)
    yield 'remove_authorization',False,t,c
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'][1],t['events'][2]=t['events'][2],t['events'][1]
    yield 'reorder',False,t,c
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    c['mac']='0'*64
    yield 'bad_checkpoint_mac',False,t,c
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    c['trace_id']='other'
    yield 'checkpoint_swap',False,t,c
    for name,modify in [
        ('signed_denial',lambda x:x['events'][0]['payload'].update(approved=False)),
        ('signed_action_substitution',lambda x:x['events'][1]['payload']['action']['parameters'].update(amount=900)),
        ('signed_expired_approval',lambda x:x['events'][0]['payload'].update(expires_at=stamp(1))),
        ('signed_policy_epoch_change',lambda x:x['events'][0]['payload'].update(policy_epoch=8)),
        ('signed_missing_approval',lambda x:x['events'][1]['payload'].update(authorization_id='unknown')),
        ('signed_orphan_result',lambda x:x['events'][2]['payload'].update(invocation_id='unknown'))]:
        t,c=copy.deepcopy(b),copy.deepcopy(cp)
        modify(t)
        rehash(t)
        yield name,False,t,seal(t,KEY,stamp(10))
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'].insert(1,{'kind':'revocation','actor':'trusted-review-adapter','at':stamp(1),'payload':{'authorization_id':'a001'},'seq':1,'prev_hash':'','hash':''})
    rehash(t)
    yield 'signed_revocation',False,t,seal(t,KEY,stamp(10))
    t,c=copy.deepcopy(b),copy.deepcopy(cp)
    t['events'].insert(2,copy.deepcopy(t['events'][1]))
    rehash(t)
    yield 'signed_duplicate_invocation',False,t,seal(t,KEY,stamp(10))
def report():
    rows=[]
    for name,expected,t,cp in cases():
        result=verify(t,cp,KEY)
        rows.append({'case':name,'expected_valid':expected,'observed_valid':result.valid,'reason':result.reason,'pass':result.valid==expected})
    attacks=[r for r in rows if not r['expected_valid']]
    return {'study':'synthetic deterministic conformance only','model_calls':0,'n_cases':len(rows),'n_attacks':len(attacks),
            'assertions_passed':sum(r['pass'] for r in rows),'attacks_rejected':sum(not r['observed_valid'] for r in attacks),
            'limitations':'No adaptive adversary, human verification, real actions or model benchmarks','rows':rows}
