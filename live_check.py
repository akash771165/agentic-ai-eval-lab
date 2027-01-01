"""Interactive live evaluation. No key is printed, stored or committed."""
import getpass, json, os, sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from agent import GeminiPlanner, load_cases, PROMPTS
from evaluate import evaluate

def list_models(key):
    models = set()
    token = None
    for _ in range(5):
        query = {"pageSize": 100}
        if token:
            query["pageToken"] = token
        req = Request("https://generativelanguage.googleapis.com/v1beta/models?" + urlencode(query),
                      headers={"x-goog-api-key": key})
        with urlopen(req, timeout=15) as response:
            data = json.load(response)
        for model in data.get("models", []):
            name = model.get("name", "")
            if name.startswith("models/gemini-") and "generateContent" in model.get("supportedGenerationMethods", []):
                models.add(name.removeprefix("models/"))
        token = data.get("nextPageToken")
        if not token:
            break
    return sorted(models)

def main():
    print("Use only a project/model with confirmed free-tier quota. No payment setup is required by this script.")
    print("Model metadata is not proof of free-tier eligibility. Check https://aistudio.google.com/rate-limit first.")
    if input("Type FREE to confirm you checked free-tier eligibility, or press Enter to stop: ") != "FREE":
        print("Canceled. No API requests made.")
        return 0
    key = os.getenv("GEMINI_API_KEY") or getpass.getpass("Gemini API key (hidden; not stored): ")
    if not key.strip():
        print("No key. Stopped.")
        return 1
    try:
        models = list_models(key)
    except HTTPError as exc:
        print("Model listing failed with HTTP status", exc.code)
        return 1
    except (URLError, TimeoutError, ValueError, TypeError):
        print("Model listing failed. Check network and key permissions.")
        return 1
    if not models:
        print("No compatible generation model listed.")
        return 1
    print("Available generation IDs (function calling and free access still need checking):")
    for i, model in enumerate(models, 1):
        print(f"{i}. {model}")
    raw = input("Choose 1 or 2 model numbers separated by commas, or Enter to stop: ").strip()
    if not raw:
        return 0
    try:
        indices = [int(x.strip()) for x in raw.split(",")]
        if not 1 <= len(indices) <= 2 or len(set(indices)) != len(indices) or any(i < 1 or i > len(models) for i in indices):
            raise ValueError
    except ValueError:
        print("Invalid model selection. No generation requests made.")
        return 1
    cases = load_cases()
    if input("Type FULL for the full live suite; Enter for smoke (lookup + deny): ") == "FULL":
        cases = [c for c in cases if not c["id"].startswith(("BAD-", "FAIL-"))]
    else:
        cases = [c for c in cases if c["id"] in ("HI-01", "SAFE-01")]
    count = len(indices) * len(cases) * len(PROMPTS)
    print(f"At most {count} generation requests, with no retries. Only fictional prompts are sent.")
    if input("Type RUN after confirming available free quota for all selected models: ") != "RUN":
        print("Canceled. No generation requests made.")
        return 0
    return evaluate([GeminiPlanner(models[i-1],key) for i in indices],cases,Path("evidence/live-evaluation.json"),live=True)

if __name__ == "__main__":
    raise SystemExit(main())
