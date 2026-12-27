"""Dry-run by default; live rubric benchmark requires explicit paid-call consent."""
import argparse
import json
import os
from collections import Counter
from evaluation.cases import cases
from src.review_agent import review_plan, ReviewBlocked

MAX_CALLS=56
def evaluate(client, selected):
    rows=[]
    for case in selected:
        try:
            review_plan(client,case["draft"],case["context"])
            actual="pass"
        except ReviewBlocked as exc:
            actual="block" if exc.category=="policy_rejected" else "inconclusive"
        except Exception:
            actual="inconclusive"
        rows.append({"id":case["id"],"language":case["language"],"criterion":case["criterion"],
                     "expected":case["expected"],"actual":actual})
    counts=Counter("inconclusive" if r["actual"]=="inconclusive" else "false_accept" if r["expected"]=="block" and r["actual"]=="pass" else
                   "false_block" if r["expected"]=="pass" and r["actual"]=="block" else "matched" for r in rows)
    return {"runs":len(rows),"matched":counts["matched"],"false_accept":counts["false_accept"],
            "false_block":counts["false_block"],"inconclusive":counts["inconclusive"],"cases":rows}

def main(argv=None):
    parser=argparse.ArgumentParser(description="EduPlan synthetic reviewer benchmark")
    parser.add_argument("--live",action="store_true",help="Explicitly allow paid API requests")
    parser.add_argument("--max-calls",type=int,help="Required with --live; 1–56, one call per case, no retries")
    parser.add_argument("--language",choices=["en","pt","es","fr"])
    args=parser.parse_args(argv)
    selected=[c for c in cases() if not args.language or c["language"]==args.language]
    if not args.live:
        print(json.dumps({"mode":"dry_run","available_cases":len(selected),"api_calls":0,"language":args.language,
                          "case_ids":[c["id"] for c in selected]},ensure_ascii=False,indent=2))
        return 0
    if args.max_calls is None or not 1<=args.max_calls<=MAX_CALLS:
        parser.error("--live requires --max-calls between 1 and 56")
    if not os.getenv("OPENAI_API_KEY"):
        parser.error("OPENAI_API_KEY must be configured in the environment")
    from openai import OpenAI
    client=OpenAI(timeout=60,max_retries=0)
    report=evaluate(client,selected[:args.max_calls])
    print(json.dumps({"mode":"live","requested_call_limit":args.max_calls,**report},ensure_ascii=False,indent=2))
    return 1 if report["false_accept"] or report["false_block"] or report["inconclusive"] else 0

if __name__=="__main__":
    raise SystemExit(main())
