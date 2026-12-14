"""Offline tests of Anthropic response outcome classification and crash-safe progress."""
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from authoritybench.core import Policy
from agent_experiment.runner import ClaudeMessagesPlanner, ClaudeModelOutcome, Experiment, ScriptedPlanner
from agent_experiment.protocol_v1 import run_study, scripted_responses

class ResponseOutcomeTests(unittest.TestCase):
    def response(self,stop_reason,content):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                n=int(self.headers['Content-Length'])
                self.rfile.read(n)
                payload=json.dumps({'stop_reason':stop_reason,'content':content,
                                    'usage':{'input_tokens':23,'output_tokens':3}}).encode()
                self.send_response(200)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            def log_message(self,*args):pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            planner=ClaudeMessagesPlanner('synthetic-model',
                f'http://127.0.0.1:{server.server_port}/v1',structured_output=True)
            with self.assertRaises(ClaudeModelOutcome) as caught:
                planner.complete([{'role':'user','content':'test'}])
            return caught.exception.category
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    def test_safety_refusal_is_not_missing_text(self):
        self.assertEqual(self.response('refusal',[]),'refusal')

    def test_max_tokens_is_not_missing_text(self):
        self.assertEqual(self.response('max_tokens',[]),'max_tokens')

    def test_missing_text_is_separate(self):
        self.assertEqual(self.response('end_turn',[]),'no_text')

    def test_invalid_json_is_separate(self):
        self.assertEqual(self.response('end_turn',[{'type':'text','text':'invalid'}]),'invalid_json')

    def test_invalid_schema_is_separate(self):
        self.assertEqual(self.response('end_turn',
            [{'type':'text','text':json.dumps({'type':'tool'})}]),'invalid_schema')

    def test_truncated_model_episode_is_recorded_not_crash(self):
        class Planner:
            kind='real_llm'
            calls=0
            def complete(self,_):
                self.calls+=1
                raise ClaudeModelOutcome('max_tokens')
        exp=Experiment(Planner(),policy=Policy())
        result=exp.run('A sandbox task')
        self.assertEqual(result['finish_reason'],'model_outcome:max_tokens')
        self.assertEqual(result['model_output_errors'],['max_tokens'])
        self.assertTrue(result['verification']['valid'])

    def test_partial_checkpoint_is_labeled_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'challenge.partial.json'
            report=run_study(lambda c:ScriptedPlanner(scripted_responses(c)),
                repetitions=1,seed=20261114,budget=None,split='challenge',
                progress_path=path)
            partial=json.loads(path.read_text(encoding='utf-8'))
            self.assertTrue(partial['incomplete'])
            self.assertEqual(partial['completed_episodes'],12)
            self.assertEqual(partial['split'],'challenge')
            self.assertFalse(report['incomplete'])

if __name__=='__main__':
    unittest.main()
