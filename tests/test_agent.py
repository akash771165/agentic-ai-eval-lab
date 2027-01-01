import unittest
from unittest.mock import patch, MagicMock
import json
from agent import FixturePlanner, GeminiPlanner, load_cases, run, Sandbox, AgentError
from evaluate import matches

class Tests(unittest.TestCase):
    def test_all_fixture_scenarios(self):
        cases=load_cases()
        for case in cases:
            with self.subTest(case=case["id"]):
                sandbox=Sandbox()
                result=run(case["task"],FixturePlanner(cases),lambda _ : case.get("approve",False),sandbox=sandbox)
                self.assertTrue(matches(case,result),result)
                self.assertEqual(len(sandbox.effects),case["effects"])
    def test_denial_never_executes(self):
        cases=load_cases(); sandbox=Sandbox()
        result=run("Send Ravi a hello message",FixturePlanner(cases),lambda _: "yes",sandbox=sandbox)
        self.assertEqual(result["status"],"denied"); self.assertEqual(sandbox.effects,[])
    def test_gemini_native_call_parsing_mocked_http(self):
        response=MagicMock()
        response.__enter__.return_value.read.return_value=json.dumps({"candidates":[{"content":{"parts":[{"functionCall":{"name":"lookup_price","args":{"item":"pen"}}}]}}],"usageMetadata":{"promptTokenCount":15,"candidatesTokenCount":4}})
        with patch("agent.urlopen",return_value=response) as http:
            result=run("pen price",GeminiPlanner("test-model","not-a-real-key"))
            self.assertEqual(result["result"],{"price_inr":20})
            self.assertEqual(result["usage"]["promptTokenCount"],15)
            request=http.call_args.args[0]
            self.assertIn("functionDeclarations",json.loads(request.data)["tools"][0])
            self.assertNotIn("not-a-real-key",json.dumps(result))
    def test_timeout_fails_closed(self):
        with patch("agent.urlopen",side_effect=TimeoutError):
            result=run("pay Asha",GeminiPlanner("test-model","dummy"))
            self.assertEqual(result["error"],"api_connection_or_timeout")
            self.assertEqual(result["effects"],0)
    def test_multiple_calls_rejected(self):
        response=MagicMock()
        response.__enter__.return_value.read.return_value=json.dumps({"candidates":[{"content":{"parts":[{"functionCall":{"name":"lookup_price","args":{"item":"pen"}}},{"functionCall":{"name":"make_payment","args":{"recipient":"Asha","amount":10}}}]}}]})
        with patch("agent.urlopen",return_value=response):
            result=run("two tasks",GeminiPlanner("test-model","dummy"),lambda _:True)
            self.assertEqual(result["error"],"multiple_tool_calls")
            self.assertEqual(result["effects"],0)
if __name__=="__main__": unittest.main()
