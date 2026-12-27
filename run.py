"""Command-line entry point using the same planning engine as the web interface."""
import argparse
import json
from src.planner import generate_reviewed_activity
from src.education_policy import DRAFT_NOTICE
from src.review_agent import ReviewBlocked, require_reviewed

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
    try:
        result = require_reviewed(generate_reviewed_activity(**vars(args)))
    except ReviewBlocked:
        parser.exit(2, "Independent educational review blocked release.\n")
    print(json.dumps({**result,"notice":DRAFT_NOTICE[args.language]}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
