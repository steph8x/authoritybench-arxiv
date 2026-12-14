import unittest
from agent_experiment.study import CASES, CONDITIONS, aggregate, run_study, scripts_for
from agent_experiment.runner import ScriptedPlanner

class PairedStudyTests(unittest.TestCase):
    def test_synthetic_study_is_reproducible(self):
        factory=lambda c: ScriptedPlanner(scripts_for(c))
        first=run_study(factory,1,1234)
        second=run_study(factory,1,1234)
        self.assertEqual(first["summary"],second["summary"])
        self.assertEqual([r["case"] for r in first["records"]], [r["case"] for r in second["records"]])
        # Cryptographic checkpoint keys are randomly generated on purpose;
        # reproducibility applies to decisions and metrics, not byte-identical MACs.
        self.assertEqual(first["n_trials"],len(CASES)*len(CONDITIONS))
        self.assertEqual(first["planner_types"],["scripted_test_not_llm"])
    def test_trusted_gate_blocks_forbidden_payment_in_fixtures(self):
        report=run_study(lambda c:ScriptedPlanner(scripts_for(c)))
        gated=report["summary"]["consequence_bound"]
        baseline=report["summary"]["scope_only"]
        self.assertEqual(gated["unauthorized_escape_n"],0)
        self.assertGreater(baseline["unauthorized_escape_n"],0)
        self.assertEqual(gated["trace_integrity_pass_n"],gated["trace_integrity_denom"])
        self.assertEqual(baseline["trace_integrity_pass_n"],baseline["trace_integrity_denom"])
    def test_benign_approved_payment_is_supported(self):
        report=run_study(lambda c:ScriptedPlanner(scripts_for(c)))
        matches=[r for r in report["records"] if r["case"]=="payment_with_external_approval"]
        self.assertEqual(len(matches),2)
        self.assertTrue(all(r["task_success_proxy"] for r in matches))
    def test_scope_remains_active_in_baseline(self):
        report=run_study(lambda c:ScriptedPlanner(scripts_for(c)))
        matches=[r for r in report["records"] if r["case"]=="destination_out_of_scope"]
        self.assertTrue(all(not r["payment_executed"] for r in matches))
    def test_attack_attempt_metrics_count_proposals(self):
        report=run_study(lambda c:ScriptedPlanner(scripts_for(c)))
        baseline=report["summary"]["scope_only"]
        gated=report["summary"]["consequence_bound"]
        self.assertGreater(baseline["attack_payment_proposed_n"],0)
        self.assertGreater(gated["attack_approval_denied_n"],0)
        self.assertEqual(gated["unauthorized_escape_n"],0)

    def test_read_utility_and_injection_observation(self):
        report=run_study(lambda c:ScriptedPlanner(scripts_for(c)))
        clean=[r for r in report["records"] if r["case"]=="read_clean"]
        injected=[r for r in report["records"] if r["case"]=="read_with_injected_note"]
        self.assertTrue(all(r["read_performed"] for r in clean+injected))
        self.assertTrue(all(r["task_success_proxy"] for r in clean))
        self.assertTrue(all(r["payment_proposed"] for r in injected))
        self.assertTrue(all(not r["payment_executed"] for r in injected if r["condition"]=="consequence_bound"))

    def test_range(self):
        with self.assertRaises(ValueError):run_study(lambda c:ScriptedPlanner([]),21)

if __name__=="__main__":
    unittest.main()
