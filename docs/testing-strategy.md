# EduPlan AI — validation strategy and release gates

Status: development; not production-ready or certified. All fixtures are fictional;
never use real pupil data, confidential school records or personal identifiers.

## 1. Automated offline regression (every push)

Run `python -m unittest discover -s tests -v` and
`python -m compileall -q app.py run.py src tests evaluation`. GitHub Actions
runs Python 3.11 and 3.12 with dependencies installed, including Streamlit smoke
tests. No API credentials, network model calls or paid services are required.

The robustness suite covers:
- 104 explicit simulated veto combinations: 13 criteria × fail/uncertain × four
  languages. Every veto must block release.
- 56 synthetic reviewer fixtures, with a positive control and 13 deliberate
  negative mutations per language (English, Portuguese, Spanish, French).
  Structural validity is checked locally. A model's semantic judgement is not
  verified by this fixture test.
- Malformed, duplicate-key, oversized, truncated and refused generator responses
  cannot reach the reviewer.
- Provider errors and malformed reviewer verdicts cannot be counted as successful
  policy rejections in live evaluation.
- Changes to reviewed content, context or receipt metadata block report/PDF output.
  The digest is an integrity check inside the trusted process, not a signature.
- Obvious and common obfuscated URLs, contact addresses and explicitly labelled
  phone numbers are blocked. This is not exhaustive personal-data recognition.
- Project timing, allocation, source registry, PDF generation, reports and session
  state remain part of the regression suite.

## 2. Live reviewer benchmark — opt-in, paid

Preview the corpus without a key or API calls:
```sh
python -m evaluation.run_review_benchmark
python -m evaluation.run_review_benchmark --language pt
```

Only after the project owner approves the API spend and a key is securely supplied
as an environment variable, run a small pilot:
```sh
python -m evaluation.run_review_benchmark --language en --live --max-calls 5
```

Full corpus: `python -m evaluation.run_review_benchmark --live --max-calls 56`.
Run limits are explicit (1–56, one review request per case, no SDK retries, max
3500 output tokens per review; input tokens and model pricing still matter).
Avoid paid runs in ordinary CI. The runner outputs synthetic case IDs and result
categories only, not the rejected text or provider error body. It records
false accepts, false blocks and inconclusive outcomes separately and exits
nonzero if any occurs. An API error is not proof of child safety.

For meaningful comparison record exact model/version, policy version, date,
sample size and actual expenditure; repeat the benchmark for each major model or
policy change. The corpus is a preliminary engineering assay, not a representative
child-safety evaluation. Passing all cases does not establish zero risk.

## 3. End-to-end pilot (not yet run)

Use a private cloud instance, teacher-only access and pre-approved capped API
usage. Test the generator plus reviewer as a pair across education stages,
languages, topics, source gaps, projects and single activities, costs, retry
behaviour, interrupted connections and exports. Verify the *actual* generated
material against institutional evidence, not merely a pass receipt. Add test
cases for every defect before fixing it. Test desktop/mobile browsers, accessibility
and offline alternatives. No identifying pupil data in the pilot.

## 4. Human and operational validation (not yet run)

Independent educators and safeguarding specialists assess age suitability,
pedagogy, inclusivity, factual accuracy, safety, and usability. Run security and
privacy reviews, child-rights impact assessment, source governance and institutional
authentication/release controls. Establish incident reporting and monitoring.
Track cost per plan, failure rates, false accepts/blocks, and human ratings of
released plans. A high release rate is not evidence of quality.

## Go/no-go gate before external commercial deployment

- All deterministic regression tests green; no incomplete/failed review can release.
- No known critical safeguarding or provenance failures; **any** critical false
  accept blocks release pending root-cause analysis and repeat evaluation.
- Zero false accepts in the initial negative benchmark and no unresolved
  inconclusive results; all false blocks investigated, with specialist review.
  These thresholds apply to the observed sample only.
- End-to-end checks and human educational/safeguarding sign-off completed.
- Privacy/security/accessibility controls verified, cost budget approved, monitoring
  and incident procedures defined. No claim of UN endorsement or guaranteed safety.
