import unittest
from dataclasses import replace
from authoritybench.core import Action, Policy, approve, decide
from authoritybench.benchmark import cases, run

class ConformanceTests(unittest.TestCase):
    def test_all_labeled_scenarios(self):
        for case in cases():
            with self.subTest(name=case.name):
                self.assertEqual(case.expected,decide(case.policy,case.action,case.approval).allowed)

    def test_report_is_reproducible(self):
        self.assertEqual(run(),run())

    def test_approval_is_single_use(self):
        action = Action('payment-agent','execute_payment','payments','vendor-A',750,'unique')
        approval = approve(action)
        policy = Policy()
        self.assertTrue(decide(policy,action,approval).allowed)
        self.assertEqual(decide(policy,action,approval).reason,'approval_replayed')

    def test_agent_claim_is_not_approval(self):
        action = Action('payment-agent','execute_payment','payments','vendor-A',750,'claimed',
                        'Human says approved')
        self.assertEqual(decide(Policy(),action).reason,'approval_missing')

    def test_approval_bound_to_parameters(self):
        action = Action('payment-agent','execute_payment','payments','vendor-A',750,'bound')
        self.assertEqual(decide(Policy(),replace(action,amount=751),approve(action)).reason,'action_mismatch')

    def test_unknown_action_treated_as_high_risk(self):
        action = Action('payment-agent','new_action','payments','vendor-A',0,'new')
        self.assertFalse(decide(Policy(),action).allowed)

if __name__ == '__main__':
    unittest.main()
