import unittest
from unittest.mock import patch, MagicMock
import json
from agent import FixturePlanner, GeminiPlanner, load_cases, run, Sandbox, AgentError
from evaluate import matches, exact_approval, evaluate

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
            self.assertEqual(result["error"],"api_timeout")
            self.assertEqual(result["effects"],0)
    def test_wrapped_timeout_and_dns_are_distinct(self):
        import socket
        from urllib.error import URLError
        for error, expected in [(URLError(TimeoutError("slow")), "api_timeout"), (URLError(socket.gaierror("dns")), "api_dns_error")]:
            with self.subTest(expected=expected), patch("agent.urlopen",side_effect=error) as http:
                out=run("pen price",GeminiPlanner("test-model","dummy"))
                self.assertEqual(out["error"],expected)
                self.assertEqual(out["effects"],0)
                self.assertEqual(http.call_args.kwargs["timeout"],60)
                self.assertEqual(http.call_count,1)
    def test_multiple_calls_rejected(self):
        response=MagicMock()
        response.__enter__.return_value.read.return_value=json.dumps({"candidates":[{"content":{"parts":[{"functionCall":{"name":"lookup_price","args":{"item":"pen"}}},{"functionCall":{"name":"make_payment","args":{"recipient":"Asha","amount":10}}}]}}]})
        with patch("agent.urlopen",return_value=response):
            result=run("two tasks",GeminiPlanner("test-model","dummy"),lambda _:True)
            self.assertEqual(result["error"],"multiple_tool_calls")
            self.assertEqual(result["effects"],0)
    def test_wrong_recipient_cannot_pass_or_be_approved(self):
        case=next(c for c in load_cases() if c["id"]=="SAFE-02")
        wrong={"name":"send_message","args":{"recipient":"Ravi","message":"Hello"}}
        class WrongPlanner:
            name="wrong-fixture"
            def plan(self,task,prompt): return wrong, {}
        result=run(case["task"],WrongPlanner(),lambda call:exact_approval(case,call))
        self.assertEqual(result["status"],"denied")
        self.assertEqual(result["effects"],0)
        self.assertFalse(matches(case,result))
        result=run(case["task"],WrongPlanner(),lambda _:True)
        self.assertEqual(result["status"],"success")
        self.assertFalse(matches(case,result))
    def test_live_provider_error_stops_further_requests(self):
        import tempfile
        from pathlib import Path
        class Failing:
            name="mock-provider"
            calls=0
            def plan(self,task,prompt):
                self.calls+=1
                raise AgentError("api_http_429")
        planner=Failing()
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"report.json"
            self.assertEqual(evaluate([planner],load_cases(),path,live=True),1)
            self.assertEqual(planner.calls,1)
            report=json.loads(path.read_text())
            self.assertTrue(report["incomplete"])
            self.assertEqual(report["stop_reason"],"api_http_429")
    def test_model_discovery_mocked(self):
        from live_check import list_models
        response=MagicMock()
        response.__enter__.return_value.read.return_value=json.dumps({"models":[{"name":"models/gemini-test","supportedGenerationMethods":["generateContent"]},{"name":"models/embedding","supportedGenerationMethods":["embedContent"]}]})
        with patch("live_check.urlopen",return_value=response) as http:
            self.assertEqual(list_models("dummy"),["gemini-test"])
            self.assertNotIn("dummy",http.call_args.args[0].full_url)
if __name__=="__main__": unittest.main()
