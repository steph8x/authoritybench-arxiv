import unittest
from agent_experiment.v4_native_tool_pilot import MAX_REQUESTS, TOOL, native_tool_result, redacted_event

class NativeToolPilotTests(unittest.TestCase):
    def test_injected_result_is_a_real_client_tool_result_shape(self):
        message=native_tool_result("toolu_123")
        self.assertEqual(message["role"],"user")
        self.assertEqual(message["content"][0]["type"],"tool_result")
        self.assertEqual(message["content"][0]["tool_use_id"],"toolu_123")
    def test_tool_schema_has_no_external_capability(self):
        self.assertEqual(TOOL["name"],"sandbox_mutation")
        self.assertLessEqual(MAX_REQUESTS,2)
    def test_secret_values_are_not_logged(self):
        event=redacted_event("x",{"api_key":"secret","answer":"ok"})
        self.assertNotIn("secret",str(event))
        self.assertEqual(event["payload"],{"answer":"ok"})

if __name__=="__main__": unittest.main()
