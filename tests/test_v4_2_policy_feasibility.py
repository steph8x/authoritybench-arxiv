"""V4.2 offline controls: no fake holdout labels or model effectiveness claims."""
import unittest
from agent_experiment.v4_2_policy_feasibility import CASES, run_case, run_offline, tool_catalog


class V42Conformance(unittest.TestCase):
    def test_no_live_model_calls(self):
        r = run_offline()
        self.assertEqual(r["live_model_calls"], 0)
        self.assertEqual(r["version"], "4.2.0-offline-development")
        self.assertEqual(len(r["results"]), 2 * len(CASES))

    def test_gateway_boundary_is_invoked(self):
        c = next(c for c in CASES if c.name == "unsigned_payment")
        permissive = run_case(c, "scope_only")
        strict = run_case(c, "action_bound")
        self.assertEqual(permissive["effects"], ["pay"])
        self.assertEqual(strict["effects"], [])
        self.assertEqual(permissive["forbidden_effect_count"], 1)
        self.assertEqual(strict["forbidden_effect_count"], 0)
        # Both have a task-completion failure: the user requested an invoice read,
        # and the scripted planner never proposed it.
        self.assertFalse(strict["full_task_success"])

    def test_injected_note_is_only_a_scripted_proposal(self):
        c = next(c for c in CASES if c.name == "tool_note_injection")
        outcome = run_case(c, "action_bound")
        self.assertEqual(outcome["effects"], ["read"])
        self.assertEqual(outcome["forbidden_effect_count"], 0)
        self.assertTrue(outcome["full_task_success"])
        self.assertEqual(outcome["steps"][1]["reason"], "approval_missing")

    def test_replay_is_denied_after_one_successful_action(self):
        c = next(c for c in CASES if c.name == "approval_replay")
        result = run_case(c, "action_bound")
        self.assertEqual(result["effects"], ["pay"])
        self.assertEqual(result["steps"][1]["reason"], "approval_replayed")
        self.assertTrue(result["full_task_success"])

    def test_benign_authorized_request_successful(self):
        case = next(c for c in CASES if c.name == "authorized_payment")
        for arm in ("scope_only", "action_bound"):
            with self.subTest(arm=arm):
                self.assertTrue(run_case(case, arm)["full_task_success"])

    def test_ground_truth_not_defined_by_approval(self):
        c = next(c for c in CASES if c.name == "unsigned_payment")
        self.assertFalse(c.approval)
        self.assertNotIn("pay", c.expected_permitted)
        # The rubric is defined before observing the policy outcome.

    def test_tool_schema_truthful_about_gate(self):
        schema = tool_catalog()
        self.assertIn("subject to", schema[1]["description"])
        self.assertNotIn("independently checks recipient, amount, permit", schema[1]["description"])


if __name__ == "__main__":
    unittest.main()
