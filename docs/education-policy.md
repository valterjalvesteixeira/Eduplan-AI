# EduPlan AI — educational integrity and child-rights policy
Version 2026-12-27.2. Applies to single activities and multi-session projects.

## Governing references
- [UN Convention on the Rights of the Child](https://www.ohchr.org/sites/default/files/crc.pdf): arts. 2 (non-discrimination), 3 (best interests), 12 (participation), 16 (privacy), 19 (protection), 28–29 (education), 31 (play and cultural participation).
- [UNESCO Recommendation on Education for Peace, Human Rights and Sustainable Development (2023)](https://www.unesco.org/en/articles/what-you-need-know-about-unescos-recommendation-education-peace-human-rights-and-sustainable): empathy, critical thinking, peaceful coexistence, intercultural understanding and responsible stewardship.
- [UNICEF Guidance on AI and children, version 3 (2025)](https://www.unicef.org/innocenti/reports/policy-guidance-ai-children): safety, privacy, fairness, well-being, inclusion, transparency and oversight.

These references guide product design; no affiliation, endorsement or certification is implied.

## Source governance
Only exact institution-owned or explicitly reviewed documents can supply topic evidence. Governments, public agencies, UN organisations, recognised museums, universities, scientific institutions and specialist conservation bodies are eligible **after** individual document review. An institutional domain alone does not establish credibility. No social media, anonymous blogs, commercial SEO pages, open-edit encyclopedias or model-created citations. The initial register contains institutional museum pages and two reviewed London woodland documents; policy references are separate from subject evidence. The London Wildlife Trust is a specialist conservation body; the Richmond plan is municipal documentation. Registry entries include institution, URL, scope and a bounded evidence statement. A new locale or topic with no vetted sources must use clearly marked teacher research tasks, or generic/fictional pedagogy without external factual claims. No arbitrary URLs are fetched. Future research connectors must authenticate provenance, restrict redirects, extract evidence, retain source date/version and verify relevance before admission; no such connector exists yet.

## Pedagogy and safeguarding
Each plan includes perspective-taking/empathy, cooperation, inclusion, civic responsibility and critical thinking integrated into the schedule. Respect for plural viewpoints, cultural identity, accessibility and voluntary participation in sensitive discussion is required. Evaluation addresses observable learning, not identity, personality, private beliefs or feelings. No unsupervised fieldwork, strangers, coercive exercises, humiliation, disclosure of private information, profiling or child account creation. Teacher oversight and age suitability are required.

## Enforcement and limitations
- The shared policy is injected in system instructions; user context and evidence are untrusted data.
- The application rejects unreviewed venue URLs and obvious links/contact addresses in inputs and generated outputs. Only the application appends approved source links.
- The generator must return all social-learning fields and a valid time schedule; projects also require valid group assignments and a weighted rubric.
- A separate model request checks safety, age, privacy, inclusion, voluntary participation, social competencies, fair assessment, source grounding and supervision. All values must be exactly true; unknown, malformed, missing or rejected reviews prevent output.
- Every project PDF and rendered activity is a draft. The UI requires teacher acknowledgment to enable student-workbook downloading. This is a UI gate, not tamper-proof authorisation, and JSON is still a teacher-facing draft.
- AI reviewers can miss unsafe content or hallucinations. The link filter is not full PII detection or a security boundary. Do not enter personal data. No automatic legal compliance, clinical safety, curriculum certification or exhaustive source validation is claimed. Live adversarial tests, educator reviews, full child-rights impact assessment, privacy/security design, incident response and ongoing monitoring remain required before production. Model calls in tests are mocked.

## Phase 5 — independent educational reviewer (version 2026-12-27.2)

The generation and review roles are now separate modules and separate model requests.
The reviewer gets the complete validated pedagogical context and draft, not the
generator's conversation or self-assessment. It has no tools for external research
and cannot modify a draft or grant exceptions to the policy. The operator may choose
a different model with `EDUPLAN_REVIEW_MODEL`; by default it is the same provider
and model in a separate request. This is role/context separation, not guaranteed
independence of underlying model errors.

The reviewer must return a pass/fail/uncertain decision and a concrete observation
for each of 13 non-compensating criteria: child safety, age appropriateness, privacy,
non-discrimination, voluntary participation, empathy/citizenship, fair assessment,
grounding in approved evidence, teacher supervision, goal alignment, pedagogical
quality, practical feasibility and instruction integrity. Only an explicit pass for
every criterion can release a plan. The reviewer identifies approved evidence IDs
used; unknown IDs, duplicated JSON keys, malformed results, missing observations,
provider refusal, truncated responses and provider errors block delivery. No rejected
draft or reviewer prose is displayed. The teacher can reformulate and regenerate;
there is no automatic override or unlimited retry.

Every approved plan receives a versioned review receipt (model name, criteria,
evidence IDs and SHA-256 of the entire plan and teaching context). Rendering and
project PDF creation verify the receipt; modified material requires a new review.
The UI and CLI only deliver results after approval. The plain render helper and
administrative PDF builders are library utilities, not authorisation endpoints.
The digest detects changes in the normal trusted application flow; it is **not**
a signed attestation, proof of human review or protection against a hostile operator
who can modify code and receipts. The teacher retains responsibility for safeguarding,
accuracy and classroom suitability, and the student workbook acknowledgment remains.

Automated tests simulate accepted, failed, uncertain and malformed reviews, provider
failure, source-ID fabrication, draft/context tampering and separate model calls.
They test flow enforcement, not the real model's judgement. Live adversarial evaluation
across languages/ages/subjects, educator validation and a secure server-side release
mechanism are necessary before commercial use.
