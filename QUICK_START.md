# First hands-on session (Windows)

1. Open the repository on GitHub, select **Code → Download ZIP**, and extract it.
2. Open the extracted folder in Windows Terminal (PowerShell). Check Python with `python --version` or `py --version`. If only `py` works, use it instead of `python`.
3. Run these commands:

```powershell
python -m unittest discover -s tests -v
python agent.py "pen ki price batao"
python agent.py "Send Ravi a hello message"
```

At the confirmation prompt, press Enter. Explain why the JSON shows `status: denied` and `effects: 0`. Run the same example again and type APPROVE to see a simulated effect. Nothing is actually sent.

4. For *live* Gemini evaluation, get your own key and verify that your project and model have free-tier access. Do not attach billing just for this exercise. Open https://aistudio.google.com/apikey, then execute:

```powershell
python live_check.py
```

Choose a free-eligible model and the default smoke test. A hidden prompt accepts the key without writing it to any file. Do not share the key, console screenshots containing secrets, or raw private usage reports.

5. After completing the exercise, inspect `evidence/live-evaluation.json`. Share a sanitized summary: model ID, passed/total, latency, and errors. No result should be claimed if the run did not complete.
6. Make your own contribution: add a new scenario in `examples/cases.json`, run the tests and push the change from your own Git workflow. This demonstrates hands-on work. Ask for help if needed.

## Interview explanation (after personally running the exercise)

"My AI-assisted portfolio project evaluates a sandboxed tool-calling agent. I can explain how it validates structured calls, uses explicit confirmation for simulated sensitive actions, and measures task success and latency. Automated tests reproduce incorrect recipient handling. The project does not perform real payments or messaging."

Only describe an API call, user test, or code contribution you actually performed.
