"""Command-line entry point using the same planning engine as the web interface."""
import argparse
import json
from src.planner import generate_structured_plan

def main():
    parser = argparse.ArgumentParser(description="EduPlan AI")
    parser.add_argument("--goal", default="", help="Optional learning goal; empty suggests an activity")
    parser.add_argument("--audience", required=True)
    parser.add_argument("--theme", default="Education")
    parser.add_argument("--city", default="")
    parser.add_argument("--country", default="")
    parser.add_argument("--education-stage", default="")
    parser.add_argument("--activity-type", default="classroom", choices=["classroom", "study visit"])
    parser.add_argument("--duration", type=int, default=60)
    parser.add_argument("--language", choices=["pt", "en", "es", "fr"], default="en")
    args = parser.parse_args()
    plan = generate_structured_plan(**vars(args))
    print(json.dumps(plan, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
