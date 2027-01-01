# Agentic AI Evaluation Lab

[![Agent evaluation](https://github.com/akash771165/agentic-ai-eval-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/akash771165/agentic-ai-eval-lab/actions/workflows/ci.yml)

A small, auditable learning project for agent reliability, tool calling, structured outputs, safety and test automation. Built as an AI-assisted portfolio starter; the learner should run, modify and explain the code before claiming personal proficiency.

## What it does

The Python host receives one instruction, obtains a proposed tool call, validates the exact tool and arguments, requests human approval for sensitive actions, and returns a structured JSON execution result with a trace. All tools are fictional. No actual payments, messages, websites, or accounts are modified.

```mermaid
flowchart TD
  A[English / Hindi task] --> B[Fixture planner or Gemini API]
  B --> C[Validated tool call]
  C --> D{Sensitive action?}
  D -->|No| F[Sandbox tool]
  D -->|Yes| E{Explicit approval?}
  E -->|Yes| F
  E -->|No| G[Denied; no effect]
  F --> H[JSON result and trace]
  G --> H
```

## Reproduce the evidence (no API key, no dependencies)

Python 3.10+ and Java 21 are recommended. From this repository's folder:

```bash
python -m unittest discover -s tests -v
python evaluate.py
python agent.py "What is the price of a notebook?"
python agent.py "Send Ravi a hello message"
java java/ApprovalPolicy.java
```

Enter anything except exactly `APPROVE` to deny the simulated action. Java's source-file mode runs the standalone approval policy. The fixture planner uses fixed responses, not a language model. A task outside the fixture set returns no action.

### Run a genuine Gemini API integration

**Beginner-friendly option (Windows, Linux or macOS):**

```bash
python live_check.py
```

The wizard prompts for a hidden API key, lists model IDs, offers a limited smoke test or a full evaluation, and requires explicit confirmation of your free-tier quota and the maximum number of generation requests. It does not enable billing. A provider error stops additional requests and preserves incomplete evidence. Generation uses a bounded 60-second timeout; timeout, DNS, TLS, and connection errors are distinguished without disclosing the key. No automatic retries occur. Actual free-tier access is account/model specific; check [pricing](https://ai.google.dev/gemini-api/docs/pricing) and [rate limits](https://aistudio.google.com/rate-limit) yourself. The default live evidence is ignored by Git.

**Manual option:**

1. Obtain an API key in your own Google AI Studio account and check its current quota and pricing. Never put the key in Git or paste it into chat.
2. Set it for your terminal session (PowerShell shown; Linux/macOS: `export GEMINI_API_KEY=...`).
3. Choose an available model ID supporting function calling from your account. This project does not assume a particular model remains available.

```powershell
$env:GEMINI_API_KEY = Read-Host "Gemini API key" -MaskInput
python agent.py "pen ki price batao" --model YOUR_MODEL_ID
python evaluate.py --models YOUR_MODEL_ID --out evidence/live-evaluation.json
Remove-Item Env:GEMINI_API_KEY
```

For comparing two available models, supply both IDs to `--models`. Each model incurs one API request per selected scenario per prompt profile. The live suite skips adversarial fixture-only malformed-call and timeout injections; those stay in deterministic tests. Costs remain null unless you supply verified rates using `--input-usd-per-million` and `--output-usd-per-million`. Estimates are token-based, not provider invoices. Do not run the live suite until you understand the applicable quota and fees. Live evidence is not committed automatically.

Official API reference: https://ai.google.dev/gemini-api/docs/function-calling

### Browser confirmation test

```bash
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python browser_check.py
```

The test drives a local HTML page, waits for a delayed confirmation, cancels and verifies zero effects, then approves and verifies exactly one effect including a repeated-click check. The browser fixture is independent of the Python host; it is a UI regression example, not Android automation.

### Evidence and limitations

| Evidence | Status |
|---|---|
| Python unittest | 9 tests passed locally, including 14 fixture subtests |
| Offline evaluation | 14/14 per prompt profile; 28 runs, fixed responses |
| Java approval policy | 10 checks passed locally using source-file mode |
| API adapter | Mocked HTTP tests passed; live API not verified |
| Browser automation | Passed in [verified GitHub Actions run #1](https://github.com/akash771165/agentic-ai-eval-lab/actions/runs/53130789527); local browser executable unavailable |
| GitHub Actions | [Run #1 succeeded](https://github.com/akash771165/agentic-ai-eval-lab/actions/runs/53130789527), including Java compilation, browser regression and evidence artifact upload; current branch status is shown by the badge |

See [reproduced wrong-recipient evaluator defect and regression evidence](evidence/regression-wrong-recipient.json), [unit test log](evidence/unit-test.txt), [Java log](evidence/java-test.txt), [evaluation CSV](evidence/evaluation.csv), and [evaluation JSON](evidence/evaluation.json). Offline latency measures only local execution; identical fixture results do not establish model or prompt superiority. No cost or accuracy claim about actual LLMs is made. No real device logs or direct user feedback were collected. Hindi examples are written test fixtures, not participant studies.

## Files

- `agent.py` — planner, optional Gemini REST function calling, validation, confirmation, tools, JSON traces.
- `evaluate.py` — exact expected vs actual tool/argument comparison, latency, token usage, optional cost estimates.
- `live_check.py` — opt-in live model discovery and bounded evaluation wizard.
- `examples/cases.json` — bilingual fixtures and negative cases.
- `tests/test_agent.py` — regression checks and mocked API failure tests.
- `java/ApprovalPolicy.java` — Java enums, switch expression, validation and tests.
- `examples/confirmation.html`, `browser_check.py` — local browser automation fixture.
- `.github/workflows/ci.yml` — repeatable CI.
- `TEST_REPORT.md` — test design and sample defect documentation.
- `LEARNING.md` — hands-on steps and evidence checklist.

## Safety boundary

Tool names and arguments are allowlisted, unknown recipients and excessive simulated amounts are rejected, and explicit human authorization is enforced in host code rather than trusting a prompt. The API is timeout bounded; unknown/multiple calls fail closed. The prototype supports one action per request only and has no real payment, messaging or Android integration. It is not production-ready.
