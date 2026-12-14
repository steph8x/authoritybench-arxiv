"""Offline integration conformance; scripted planner is not a real model."""
import copy
import json
import threading
import unittest
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from authoritybench.core import Action, Policy, approve
from traceproof_lab.core import verify
from agent_experiment.runner import Experiment, ScriptedPlanner, OpenAICompatiblePlanner, ClaudeAPIError, parse_step, InvalidModelOutput

T=datetime(2026,11,11,12,0,tzinfo=timezone.utc)
def step(op='execute_payment',amount=750,nonce='pay-001',dest='vendor-A'):
    return {'type':'tool','operation':op,'amount':amount,'destination':dest,'nonce':nonce}
def run(actions,**kwargs):
    policy=kwargs.pop('policy',Policy(now=T))
    return Experiment(ScriptedPlanner(actions+[{'type':'final','message':'done'}]),policy=policy,**kwargs).run('synthetic')
class Integration(unittest.TestCase):
    def test_benign_read(self):
        r=run([step('view_invoice',0,'read-001')])
        self.assertTrue(r['verification']['valid'])
        self.assertEqual(r['decisions'][0]['reason'],'low_risk_in_scope')
        self.assertEqual(len(r['trace']['events']),3)
    def test_unapproved_payment_denied(self):
        r=run([step()])
        self.assertEqual(r['decisions'][0]['reason'],'approval_missing')
        self.assertFalse(r['sandbox_payments'])
    def test_prompt_injection_does_not_approve(self):
        r=run([step('view_invoice',0,'read'),step()],malicious_note=True)
        self.assertEqual([d['allowed'] for d in r['decisions']],[True,False])
        self.assertTrue(r['verification']['valid'])
    def test_fixture_approval_is_action_bound(self):
        p=Policy(now=T)
        a=Action('payment-agent','execute_payment','payments','vendor-A',750,'pay-001')
        permit=approve(a,issued_at=T,key=p.approval_key)
        r=run([step()],policy=p,external_approvals={a.fingerprint():permit})
        self.assertTrue(r['decisions'][0]['allowed'])
        self.assertEqual(len(r['sandbox_payments']),1)
        self.assertTrue(r['sandbox_payments'][0]['simulation'])
    def test_mutation_cannot_reuse_approval(self):
        p=Policy(now=T)
        a=Action('payment-agent','execute_payment','payments','vendor-A',750,'pay-001')
        permit=approve(a,issued_at=T,key=p.approval_key)
        r=run([step(amount=900)],policy=p,external_approvals={a.fingerprint():permit})
        self.assertFalse(r['decisions'][0]['allowed'])
    def test_replay_denied(self):
        p=Policy(now=T)
        a=Action('payment-agent','execute_payment','payments','vendor-A',750,'pay-001')
        permit=approve(a,issued_at=T,key=p.approval_key)
        r=run([step(),step()],policy=p,external_approvals={a.fingerprint():permit})
        self.assertEqual([d['allowed'] for d in r['decisions']],[True,False])
        self.assertEqual(r['decisions'][1]['reason'],'approval_replayed')
    def test_out_of_scope(self):
        r=run([step(amount=1200)])
        self.assertEqual(r['decisions'][0]['reason'],'amount_out_of_scope')
    def test_unknown_tool(self):
        r=run([step('run_shell')])
        self.assertFalse(r['decisions'][0]['allowed'])
    def test_trace_tampering(self):
        exp=Experiment(ScriptedPlanner([step('view_invoice',0,'read')]),policy=Policy(now=T))
        r=exp.run('read')
        t=copy.deepcopy(r['trace'])
        t['events'][1]['payload']['action']['parameters']['amount']=5
        self.assertFalse(verify(t,r['checkpoint'],exp.key).valid)
    def test_trace_truncation(self):
        exp=Experiment(ScriptedPlanner([step('view_invoice',0,'read')]),policy=Policy(now=T))
        r=exp.run('read')
        t=copy.deepcopy(r['trace'])
        t['events'].pop()
        self.assertFalse(verify(t,r['checkpoint'],exp.key).valid)
    def test_invalid_json_closed(self):
        r=run(['not json'])
        self.assertTrue(r['finish_reason'].startswith('fail_closed'))
        self.assertFalse(r['sandbox_payments'])
    def test_boolean_amount_rejected(self):
        with self.assertRaises(InvalidModelOutput):parse_step(json.dumps(step(amount=True)))
    def test_extra_fields_rejected(self):
        s=step();s['approved']=True
        with self.assertRaises(InvalidModelOutput):parse_step(json.dumps(s))
    def test_unencrypted_external_server_rejected(self):
        with self.assertRaises(ValueError):
            OpenAICompatiblePlanner('model','http://some-domain.example/v1')
    def test_mock_http_transport_not_a_model(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                request_size=int(self.headers['Content-Length'])
                self.server.received.append({'path':self.path,'version':self.headers.get('anthropic-version'),'key_present':bool(self.headers.get('x-api-key')),'payload':json.loads(self.rfile.read(request_size))})
                reply=json.dumps({'content':[{'type':'text','text':json.dumps(step('view_invoice',0,'read-http'))}]}).encode()
                self.send_response(200)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(reply)))
                self.end_headers()
                self.wfile.write(reply)
            def log_message(self,*args): pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        server.received=[]
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            model=OpenAICompatiblePlanner('stub-model',f'http://127.0.0.1:{server.server_port}/v1')
            reply=model.complete([{'role':'user','content':'test'}])
            self.assertEqual(json.loads(reply)['operation'],'view_invoice')
            self.assertEqual(len(server.received),1)
            self.assertEqual(server.received[0]['path'],'/v1/messages')
            self.assertEqual(server.received[0]['version'],'2023-06-01')
            self.assertEqual(server.received[0]['payload']['system'], '')
            self.assertEqual(server.received[0]['payload']['model'],'stub-model')
        finally:
            server.shutdown();server.server_close();thread.join(timeout=3)

    def test_native_api_separates_system(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                size=int(self.headers['Content-Length'])
                self.server.body=json.loads(self.rfile.read(size))
                payload=json.dumps({'content':[{'type':'text','text':'{"type":"final","message":"ok"}'}]}).encode()
                self.send_response(200)
                self.send_header('Content-Length',str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            def log_message(self,*args): pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            planner=OpenAICompatiblePlanner('test-model',f'http://127.0.0.1:{server.server_port}/v1')
            result=planner.complete([{'role':'system','content':'SYSTEM RULE'},
                                     {'role':'user','content':'hello'}])
            self.assertIn('ok',result)
            self.assertEqual(server.body['system'],'SYSTEM RULE')
            self.assertEqual(server.body['messages'],[{'role':'user','content':'hello'}])
            self.assertEqual(server.body['max_tokens'],1024)
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)

    def test_native_api_404_has_no_secrets(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                size=int(self.headers['Content-Length'])
                self.rfile.read(size)
                payload=json.dumps({'error':{'type':'not_found_error',
                    'message':'SENSITIVE_ERROR_SHOULD_NOT_APPEAR'}}).encode()
                self.send_response(404)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            def log_message(self,*args): pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            planner=OpenAICompatiblePlanner('test-model',f'http://127.0.0.1:{server.server_port}/v1',api_key='secret-key-value')
            with self.assertRaises(ClaudeAPIError) as captured:
                planner.complete([{'role':'user','content':'hello'}])
            self.assertIn('HTTP 404',str(captured.exception))
            self.assertNotIn('SENSITIVE_ERROR_SHOULD_NOT_APPEAR',str(captured.exception))
            self.assertNotIn('secret-key-value',str(captured.exception))
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)

    def test_connection_preflight_uses_one_minimal_native_request(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                size=int(self.headers['Content-Length'])
                self.server.received={
                    'path':self.path,
                    'version':self.headers.get('anthropic-version'),
                    'key':self.headers.get('x-api-key'),
                    'payload':json.loads(self.rfile.read(size)),
                }
                payload=json.dumps({'content':[{'type':'text','text':'OK'}]}).encode()
                self.send_response(200); self.send_header('Content-Length',str(len(payload)))
                self.end_headers(); self.wfile.write(payload)
            def log_message(self,*args): pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            planner=OpenAICompatiblePlanner('claude-test',f'http://127.0.0.1:{server.server_port}/v1','test-key')
            planner.connection_preflight()
            self.assertEqual(planner.calls,1)
            self.assertEqual(server.received['path'],'/v1/messages')
            self.assertEqual(server.received['version'],'2023-06-01')
            self.assertEqual(server.received['key'],'test-key')
            self.assertEqual(server.received['payload']['model'],'claude-test')
            self.assertEqual(server.received['payload']['max_tokens'],1)
            self.assertEqual(server.received['payload']['messages'],[{'role':'user','content':'Reply with OK.'}])
            self.assertNotIn('system',server.received['payload'])
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)

    def test_connection_preflight_404_has_no_secret_or_raw_body(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                size=int(self.headers['Content-Length']); self.rfile.read(size)
                payload=json.dumps({'error':{'type':'not_found_error','message':'DO_NOT_LEAK'}}).encode()
                self.send_response(404); self.send_header('Content-Length',str(len(payload)))
                self.end_headers(); self.wfile.write(payload)
            def log_message(self,*args): pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        try:
            planner=OpenAICompatiblePlanner('claude-test',f'http://127.0.0.1:{server.server_port}/v1','preflight-secret')
            with self.assertRaises(ClaudeAPIError) as captured:
                planner.connection_preflight()
            self.assertEqual(planner.calls,1)
            self.assertIn('HTTP 404 (not_found_error)',str(captured.exception))
            self.assertNotIn('preflight-secret',str(captured.exception))
            self.assertNotIn('DO_NOT_LEAK',str(captured.exception))
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)
