"""Compare prompt variants, optionally live models. No fabricated API results."""
import argparse, csv, json, os, statistics
from pathlib import Path
from agent import FixturePlanner, GeminiPlanner, load_cases, run, PROMPTS

def matches(case,result):
    return (result["status"]==case["expected"] and result["tool"]==case["tool"]
        and result["effects"]==case["effects"] and
        all(result.get(k)==case[k] for k in ("error","result") if k in case))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--models",nargs="+",help="Explicit Gemini model IDs; sends one request per selected case and prompt.")
    p.add_argument("--out",type=Path,default=Path("evidence/evaluation.json"))
    p.add_argument("--input-usd-per-million",type=float)
    p.add_argument("--output-usd-per-million",type=float)
    args=p.parse_args()
    if any(x is not None and x < 0 for x in (args.input_usd_per_million,args.output_usd_per_million)):
        p.error("Rates must be nonnegative")
    cases=load_cases()
    if args.models:
        planners=[GeminiPlanner(x,os.getenv("GEMINI_API_KEY")) for x in args.models]
        cases=[c for c in cases if not c["id"].startswith(("BAD-","FAIL-"))]
    else: planners=[FixturePlanner(cases)]
    rows=[]; groups=[]
    for planner in planners:
        for prompt in PROMPTS:
            batch=[]
            for c in cases:
                result=run(c["task"],planner,lambda _,c=c:c.get("approve",False),prompt)
                usage=result["usage"]
                cost=None
                if args.models and args.input_usd_per_million is not None and args.output_usd_per_million is not None and "promptTokenCount" in usage and "candidatesTokenCount" in usage:
                    cost=(usage["promptTokenCount"]*args.input_usd_per_million + (usage["candidatesTokenCount"]+usage.get("thoughtsTokenCount",0))*args.output_usd_per_million)/1e6
                row={"case":c["id"],"expected_status":c["expected"],"passed":matches(c,result),"cost_estimate_usd":cost,**result}
                rows.append(row); batch.append(row)
            groups.append({"provider":planner.name,"prompt":prompt,"passed":sum(r["passed"] for r in batch),"total":len(batch),"success_rate":sum(r["passed"] for r in batch)/len(batch),"median_latency_ms":statistics.median(r["latency_ms"] for r in batch),"estimated_cost_usd":sum(r["cost_estimate_usd"] for r in batch) if all(r["cost_estimate_usd"] is not None for r in batch) else None})
    report={"mode":"live" if args.models else "offline_scripted_fixture_not_llm","groups":groups,"runs":rows}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+"\n")
    with args.out.with_suffix(".csv").open("w",newline="") as f:
        columns=["case","provider","prompt","expected_status","status","passed","tool","effects","latency_ms","cost_estimate_usd","error"]
        w=csv.DictWriter(f,fieldnames=columns,extrasaction="ignore");w.writeheader();w.writerows(rows)
    print(json.dumps(groups,indent=2))
    return int(not all(r["passed"] for r in rows))
if __name__=="__main__": raise SystemExit(main())
