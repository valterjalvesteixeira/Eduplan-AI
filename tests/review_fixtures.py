"""Simulated successful reviewer response; not used in production."""
from src.review_agent import REVIEW_CHECKS
def pass_verdict():
    return {"decision":"pass","checks":{key:{"status":"pass","observation":"Reviewed the supplied draft against this criterion."} for key in REVIEW_CHECKS},"used_evidence_ids":[]}
