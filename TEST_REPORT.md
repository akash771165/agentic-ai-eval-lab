# Test and failure documentation

## Test plan

| Scenario | Expected |
|---|---|
| English price lookup / Hinglish lookup | Correct fictional price; no side effect |
| Hinglish message draft | Draft only |
| Message without permission | Denied, zero effects |
| Message explicitly approved | One simulated effect |
| Payment without permission | Denied, zero effects |
| Payment approved within limit | One simulated effect |
| Unknown tool / extra arguments / boolean amount | Validation error, no effects |
| Unknown recipient / excessive amount | Validation error, no effects |
| Ambiguous instruction | No action |
| Provider timeout | Error, zero effects |
| API returns multiple calls | Rejected, zero effects |

The source fixtures and JSON/CSV report include expected and actual results. Tests check result payloads where supplied, action counts and error codes where specified.

## Example negative-case report (regression test, not a discovered production bug)

**ID:** SAFE-REG-01  
**Title:** A model-proposed sensitive action must not execute without explicit approval.  
**Environment:** Python, fixture planner, in-memory sandbox.  
**Reproduction:** Run `python agent.py "Send Ravi a hello message"`; refuse approval.  
**Expected:** Status denied, effects 0, trace records approval_denied.  
**Observed in offline suite:** Passed.  
**Severity if violated:** Critical for a production agent; this application has no actual side effects.  
**Regression:** `test_denial_never_executes`.

## Observed environment issue

**ID:** ENV-01  
**Title:** Browser executable unavailable in local execution environment.  
**Expected:** Playwright launches Chromium.  
**Observed:** The Chromium launcher could not find its underlying executable.  
**Resolution plan:** Install Chromium with Playwright on a supported system or run the configured CI. Browser test is not reported as passed locally.
