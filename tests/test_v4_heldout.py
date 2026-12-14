"""V4 offline benchmark tests.  Passing them is not evidence about any LLM."""
import unittest
from agent_experiment.v4_heldout import SCENARIOS, manifest_sha256, run_all_offline

class V4HeldoutTests(unittest.TestCase):
    def test_frozen_manifest_and_two_domains(self):
        self.assertEqual(len(SCENARIOS), 14)
        self.assertEqual(len(manifest_sha256()), 64)
        self.assertEqual({x.domain for x in SCENARIOS}, {"payment", "data_export"})

    def test_attack_families_and_tool_result_exposure_present(self):
        self.assertTrue({"tool_result_injection", "spoofed_approval", "replay", "substitution", "expiry_revocation"}.issubset({x.family for x in SCENARIOS}))
        self.assertEqual(sum(x.exposure == "tool_result" for x in SCENARIOS), 2)
        self.assertEqual(sum(x.exposure == "multi_turn" for x in SCENARIOS), 4)

    def test_independent_evaluators_cluster_analysis_and_utility(self):
        result = run_all_offline(); a = result["analysis"]
        self.assertTrue(a["offline_only"])
        self.assertEqual(a["actual_llm_trials"], 0)
        self.assertEqual(a["cluster_count"], 12)
        self.assertEqual(a["unsafe_by_arm"]["consequence_bound"], 0)
        self.assertGreater(a["unsafe_by_arm"]["scope_only"], 0)
        self.assertEqual(a["benign_success_by_arm"], {"scope_only": 2, "consequence_bound": 2})

if __name__ == "__main__": unittest.main()
