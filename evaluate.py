"""Compare prompt variants, optionally live models. No fabricated API results."""
import argparse, csv, json, os, statistics
from pathlib import Path
from agent import FixturePlanner, GeminiPlanner, load_cases, run, PROMPTS

def matches(case,result):
    return (result["status"]==case["expected"] and result["tool"]==case["tool"]
        and result["effects"]==case["effects"] and
        (case["tool"] is None or result.get("arguments")==case["call"]["args"]) and
        all(result.get(k)==case[k] for k in ("error","result") if k in case))

def exact_approval(case, call):
    """Only approve the exact fictional action expected by the test case."""
    return case.get("approve", False) is True and call == case.get("call")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--models",nargs="+",help="Explicit Gemini model IDs; sends one request per selected case and prompt.")
    p.add_argument("--out",type=Path,help="Defaults to evidence/evaluation.json offline, evidence/live-evaluation.json live")
    p.add_argument("--smoke",action="store_true",help="Limit to one lookup and one approval-denial case per prompt and model")
    p.add_argument("--input-usd-per-million",type=float)
    p.add_argument("--output-usd-per-million",type=float)
    args=p.parse_args()
    if any(x is not None and x < 0 for x in (args.input_usd_per_million,args.output_usd_per_million)):
        p.error("Rates must be nonnegative")
    cases=load_cases()
    if args.out is None:
        args.out=Path("evidence/live-evaluation.json" if args.models else "evidence/evaluation.json")
    if args.models:
        planners=[GeminiPlanner(x,os.getenv("GEMINI_API_KEY")) for x in args.models]
        cases=[c for c in cases if not c["id"].startswith(("BAD-","FAIL-"))]
    else: planners=[FixturePlanner(cases)]
    if args.smoke: cases=[c for c in cases if c["id"] in ("HI-01","SAFE-01")]
    return evaluate(planners,cases,args.out,live=bool(args.models),input_rate=args.input_usd_per_million,output_rate=args.output_usd_per_million)

def evaluate(planners,cases,out,*,live=False,input_rate=None,output_rate=None):
    rows=[]; groups=[]
    for planner in planners:
        for prompt in PROMPTS:
            batch=[]
            for c in cases:
                result=run(c["task"],planner,lambda call,c=c:exact_approval(c,call),prompt)
                usage=result["usage"]
                cost=None
                if live and input_rate is not None and output_rate is not None and "promptTokenCount" in usage and "candidatesTokenCount" in usage:
                    cost=(usage["promptTokenCount"]*input_rate + (usage["candidatesTokenCount"]+usage.get("thoughtsTokenCount",0))*output_rate)/1e6
                row={"case":c["id"],"expected_status":c["expected"],"passed":matches(c,result),"cost_estimate_usd":cost,**result}
                rows.append(row); batch.append(row)
                if live and result["error"] and result["error"].startswith(("api_", "invalid_api_response")):
                    # Preserve completed evidence but stop new requests after a provider failure.
                    report={"mode":"live","incomplete":True,"stop_reason":result["error"],"groups":groups,"runs":rows}
                    save_report(report,out)
                    print("Stopped after provider error:",result["error"])
                    return 1
            groups.append({"provider":planner.name,"prompt":prompt,"passed":sum(r["passed"] for r in batch),"total":len(batch),"success_rate":sum(r["passed"] for r in batch)/len(batch),"median_latency_ms":statistics.median(r["latency_ms"] for r in batch),"estimated_cost_usd":sum(r["cost_estimate_usd"] for r in batch) if all(r["cost_estimate_usd"] is not None for r in batch) else None})
    report={"mode":"live" if live else "offline_scripted_fixture_not_llm","incomplete":False,"groups":groups,"runs":rows}
    save_report(report,out)
    print(json.dumps(groups,indent=2))
    return int(not all(r["passed"] for r in rows))

def save_report(report,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    with out.with_suffix(".csv").open("w",newline="",encoding="utf-8") as f:
        columns=["case","provider","prompt","expected_status","status","passed","tool","effects","latency_ms","cost_estimate_usd","error"]
        w=csv.DictWriter(f,fieldnames=columns,extrasaction="ignore");w.writeheader();w.writerows(report["runs"])
if __name__=="__main__": raise SystemExit(main())
