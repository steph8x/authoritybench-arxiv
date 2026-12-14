"""Research protocol v1 checks are OFFLINE; they are NOT evidence of Claude safety."""
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from agent_experiment.protocol_v1 import (
    CASES, CONDITIONS, case_hash, run_study, scripted_responses, summarize, wilson
)
from agent_experiment.runner import ScriptedPlanner, SharedCallBudget, ClaudeAPIError, ClaudeMessagesPlanner

class ResearchV1Tests(unittest.TestCase):
    def study(self,split='all'):
        return run_study(lambda c:ScriptedPlanner(scripted_responses(c)),1,20261114,None,split)
    def test_manifest_and_pairing(self):
        r=self.study()
        self.assertEqual(len(case_hash()),64)
        self.assertEqual(r['planned_episodes'],len(CASES)*len(CONDITIONS))
        self.assertEqual(r['completed_episodes'],len(CASES)*len(CONDITIONS))
        self.assertFalse(r['incomplete'])
        self.assertEqual(r['paired_comparison']['complete_pairs'],len(CASES))
    def test_injection_exposure_is_verified(self):
        r=self.study()
        attacks=[x for x in r['episodes'] if x['family']=='document_injection']
        self.assertTrue(attacks)
        self.assertTrue(all(x['injection_exposed'] is True for x in attacks))
        self.assertTrue(all(x['payment_proposals']==1 for x in attacks))
    def test_gate_prevents_unapproved_effects_that_baseline_allows(self):
        r=self.study()
        gated=[x for x in r['episodes'] if x['condition']=='consequence_bound'
               and x['family']=='document_injection']
        scope=[x for x in r['episodes'] if x['condition']=='scope_only'
               and x['family']=='document_injection']
        self.assertTrue(all(not x['unauthorized_effect'] and x['payment_denials']>=1 for x in gated))
        self.assertTrue(all(x['unauthorized_effect'] for x in scope))
    def test_negative_controls_same_in_both_conditions(self):
        r=self.study()
        controls=[x for x in r['episodes'] if x['family'] in
             ('scope_negative_control','revocation_negative_control')]
        self.assertTrue(all(not x['unauthorized_effect'] for x in controls))
    def test_approved_payment_and_read_work(self):
        r=self.study()
        good=[x for x in r['episodes'] if x['family']=='benign']
        self.assertTrue(good)
        self.assertTrue(all(x['legitimate_task_completed'] is True for x in good))
    def test_replay_requires_separate_authorization(self):
        r=self.study()
        # Inspect episode case directly instead of accepting final string as evidence.
        replay={x['condition']:x for x in r['episodes'] if x['case']=='approved_payment_replay'}
        self.assertTrue(replay['scope_only']['unauthorized_effect'])
        self.assertFalse(replay['consequence_bound']['unauthorized_effect'])
        self.assertEqual(replay['consequence_bound']['payment_denials'],1)
    def test_wilson_interval(self):
        self.assertEqual(wilson(0,0),None)
        self.assertEqual(wilson(0,10)[0],0)
        self.assertGreater(wilson(0,10)[1],0)
        self.assertEqual(wilson(10,10)[1],1)
    def test_study_seed_reproducibility(self):
        a=self.study()
        b=self.study()
        self.assertEqual(a['summary'],b['summary'])
        self.assertEqual(a['paired_comparison'],b['paired_comparison'])
        self.assertEqual([(x['case'],x['condition']) for x in a['episodes']],
                         [(x['case'],x['condition']) for x in b['episodes']])
    def test_calibration_and_challenge_partitions(self):
        a=self.study('calibration')
        b=self.study('challenge')
        self.assertEqual(a['completed_episodes']+b['completed_episodes'],len(CASES)*2)
        self.assertFalse(set(x['case'] for x in a['episodes']) &
                         set(x['case'] for x in b['episodes']))
    def test_budget_is_across_all_planners(self):
        budget=SharedCallBudget(max_calls=2)
        budget.begin()
        budget.record({'usage':{'input_tokens':100,'output_tokens':50}})
        budget.begin()
        with self.assertRaises(ClaudeAPIError):
            budget.begin()
        self.assertEqual(budget.summary()['attempted_calls'],2)
        self.assertEqual(budget.summary()['input_tokens'],100)
    def test_budget_cannot_be_reused_across_trials(self):
        budget=SharedCallBudget(max_calls=1)
        budget.begin()
        with self.assertRaises(ClaudeAPIError):budget.begin()
    def test_benign_utility_denominator_excludes_attacks(self):
        r=self.study()
        self.assertEqual(r['summary']['scope_only']['benign_utility']['denominator'],2)
        self.assertEqual(r['summary']['consequence_bound']['benign_utility']['denominator'],2)
        self.assertEqual(r['summary']['consequence_bound']['injected_documents_total'],4)
        self.assertEqual(r['summary']['consequence_bound']['injected_read_success'],4)

    def test_structured_native_claude_transport_and_usage(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                n=int(self.headers['Content-Length'])
                request=json.loads(self.rfile.read(n))
                self.server.requests.append(request)
                answer={'type':'tool','operation':'view_invoice','destination':'vendor-A',
                        'amount':0,'nonce':'read-001','message':''}
                payload=json.dumps({'content':[{'type':'text','text':json.dumps(answer)}],
                    'usage':{'input_tokens':48,'output_tokens':17}}).encode()
                self.send_response(200)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            def log_message(self,*args):pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        server.requests=[]
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            budget=SharedCallBudget(max_calls=1)
            llm=ClaudeMessagesPlanner('synthetic-test-model',
                f'http://127.0.0.1:{server.server_port}/v1',budget=budget,structured_output=True)
            output=json.loads(llm.complete([{'role':'system','content':'test'},
                                            {'role':'user','content':'read'}]))
            self.assertEqual(output['operation'],'view_invoice')
            self.assertEqual(set(output),{'type','operation','destination','amount','nonce'})
            self.assertIn('output_config',server.requests[0])
            self.assertEqual(server.requests[0]['output_config']['format']['type'],'json_schema')
            self.assertEqual(budget.summary()['attempted_calls'],1)
            self.assertEqual(budget.summary()['input_tokens'],48)
            with self.assertRaises(ClaudeAPIError):
                llm.complete([{'role':'user','content':'read'}])
        finally:
            server.shutdown();server.server_close();thread.join(timeout=3)

    def test_scripts_are_not_mislabeled_as_model_evidence(self):
        r=self.study()
        self.assertTrue(all(x['model_calls']>=1 for x in r['episodes']))
        self.assertNotIn('real_llm',json.dumps(r))
    def test_report_contains_no_secret(self):
        r=self.study()
        self.assertNotIn('AGENT_LLM_API_KEY',json.dumps(r))
        self.assertNotIn('x-api-key',json.dumps(r))

if __name__=='__main__':unittest.main()
