import copy
import unittest
from traceproof_lab.core import verify, seal, action_hash, new_trace, digest
from traceproof_lab.scenarios import cases, specimen, report, KEY, stamp, rehash

class TraceProofTests(unittest.TestCase):
    def test_all_synthetic_cases(self):
        for name,expected,t,c in cases():
            with self.subTest(case=name):
                self.assertEqual(verify(t,c,KEY).valid,expected)
    def test_reproducible(self):
        self.assertEqual(report(),report())
    def test_valid(self):
        t,c=specimen()
        self.assertEqual(verify(t,c,KEY).reason,'valid_trace_and_checkpoint')
    def test_short_key_rejected(self):
        t,c=specimen()
        self.assertFalse(verify(t,c,b'short').valid)
    def test_truncation(self):
        t,c=specimen()
        t['events'].pop()
        self.assertFalse(verify(t,c,KEY).valid)
    def test_rehashed_attack_still_fails(self):
        t,c=specimen()
        t['events'][1]['payload']['action']['parameters']['amount']=900
        rehash(t)
        self.assertFalse(verify(t,c,KEY).valid)
    def test_orphan_result(self):
        t,c=specimen()
        t['events'][2]['payload']['invocation_id']='missing'
        rehash(t)
        c=seal(t,KEY,stamp(10))
        self.assertEqual(verify(t,c,KEY).reason,'orphan_tool_result')
    def test_unclosed_invocation(self):
        t,c=specimen()
        t['events'].pop()
        rehash(t)
        c=seal(t,KEY,stamp(10))
        self.assertEqual(verify(t,c,KEY).reason,'unclosed_tool_invocation')
    def test_timestamp_regression(self):
        t,c=specimen()
        t['events'][1]['at']=stamp(-1)
        rehash(t)
        c=seal(t,KEY,stamp(10))
        self.assertEqual(verify(t,c,KEY).reason,'timestamp_regression')
    def test_anchor_time_tamper(self):
        t,c=specimen()
        c['issued_at']=stamp(100)
        self.assertEqual(verify(t,c,KEY).reason,'checkpoint_mac_invalid')
    def test_material_fields_hash(self):
        a={'operation':'pay','resource':'account','parameters':{'recipient':'A'}}
        b=copy.deepcopy(a)
        b['parameters']['recipient']='B'
        self.assertNotEqual(action_hash(a),action_hash(b))
    def test_blank_id(self):
        with self.assertRaises(ValueError):new_trace('')

if __name__=='__main__':
    unittest.main()
