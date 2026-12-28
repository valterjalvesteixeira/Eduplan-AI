# 🎓 EduPlan AI

![EduPlan AI Banner](assets/banner.png)

EduPlan AI is an AI-powered platform that helps teachers create structured, professional educational plans in minutes.

Designed for real-world school use, it supports study visits, classroom activities, and institutional documentation.

---

## Core Features

- 🤖 AI-generated educational plans
- 🖼️ Automatic activity banner generation
- 📄 PAA (Annual Activity Plan) document export
- 📝 Parent authorization document generation
- 💰 Automatic cost calculation per student and total
- 🌍 Multi-language support (PT, EN, ES, FR)
- 🧠 Suggested subjects and pedagogical structure

---

## Application Preview

###  Setup – Define the activity
![Setup](docs/screens/setup.png)

###  Generated Educational Plan
![Plan](docs/screens/plan.png)

###  Costs and Materials
![Costs](docs/screens/costs.png)

###  Final Output and Documents
![Output](docs/screens/output.png)

---

##  Installation
Clone the repository:

git clone https://github.com/valterjalvesteixeira/Eduplan-AI.git

cd Eduplan-AI

Create virtual environment:

python -m venv .venv

Activate environment (Windows):

.venv\Scripts\activate

Install dependencies:

python -m pip install -r requirements.txt

---
##  API Configuration

Create a .env file in the root folder:

OPENAI_API_KEY=your_api_key_here

---
##  Important:

Do NOT share your API key
Do NOT upload .env to GitHub
Ensure .env is in .gitignore

---
##  ▶️ Run the Application

streamlit run app.py

Open in your browser:

http://localhost:8501
 
---
##  How it Works
Select a theme (e.g., History, Science)
Define the activity details
Generate a structured plan using AI
Automatically generate:
Educational plan
Activity banner
PAA document
Parent authorization
Export documents as PDF

---
##  Use Cases

School study visits

Classroom activities

Educational program planning

Institutional reporting (PAA)

Teacher workflow optimization

---

##  ️Tech Stack
Python

Streamlit

OpenAI API

ReportLab (PDF generation)

Pillow (image processing)

---
##  Project Status
Core functionality implemented; technical validation in progress

Continuous improvements in UI/UX and automation

Requires validation before real-world school use

---
##  👤 Author

Valter Teixeira

##  📄 License

MIT stated in original README; separate license file pending owner confirmation.

## Development branch — technical foundation (2.0)

This is a work in progress, not a marketplace release. The original interface and
illustration assets are retained. The AI planning engine now requests a structured
JSON object and validates its fields, nonempty lists and step durations locally.
Plans cover objectives, assessment, accessibility, risk prevention and follow-up.
The interface and plan language are selected independently of the model defaults
(Portuguese European, English, Spanish or French).

### Development setup (Python 3.11 or 3.12)

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

Copy `.env.example` to `.env` and configure your own key locally for real
generation. The CLI uses the same validated engine:

```bash
python run.py --goal "Explore local history" --audience "12 years" --theme History --language en --duration 60
```

Tests use simulated API responses and do not require a key or incur API charges.
Dependency ranges in this branch need verification in CI; live model calls and
the browser workflow must still be tested before release.

### Privacy and cost controls

- School name, teacher name, emergency contact, exact times and prices are not
  forwarded by the application to the AI. These remain in session-generated PDFs.
- Do not enter personal or sensitive data in free-text planning fields. They are
  sent to the configured AI provider. This is data minimization, not a guarantee
  of regulatory compliance.
- Illustration generation is opt-in and uses only the theme. Images are held in
  session memory instead of a shared output file.
- Prices are calculated locally with decimal arithmetic; PDF and JSON downloads
  are stored together with the generated result rather than rebuilt from edited inputs.
- Educators must review pedagogical and safety recommendations and school
  authorization templates; no regulatory or curriculum-code compliance is guaranteed.

### Release roadmap

- Verify dependency installation, end-to-end UI, live provider compatibility and
  output quality in all four languages.
- Evaluate plans with educators and institution-specific curriculum requirements.
- Add a marketplace-ready skill package and verify its tool/runtime requirements.
- Resolve repository licensing explicitly (README states MIT but a separate
  license file was absent), privacy notices, deployment and operational limits
  before any commercial listing.

## Location-first planning (phase 2)

The interface now starts with the intended city/country, education stage, age or
grade and classroom/study-visit choice. English is the initial language; all
four existing UI languages remain supported. An explicit learning goal is
optional: the planner can suggest a suitable activity for the chosen theme.
The school's administrative details remain outside the AI prompt.

- Without a selected venue the engine produces generic local-cultural ideas
  (no claimed specific establishment). Named places should come from selected
  map results, not model memory. The prompt enforces this instruction, but
  generated prose still needs educator review.
- The starter catalog includes six venue-owned sources across London, New York, Sydney and Singapore, checked 2026-12-27. Only matching cities/countries/themes are shown; it is not a comprehensive or live catalog. No network request is made when selecting a catalog venue.
- Local discovery is optional: configure approved HTTPS Nominatim-compatible
  search and Overpass-compatible interpreter endpoints and an identifying
  User-Agent in the environment. No endpoints are enabled by default; prefer
  a dedicated, hosted or authorized service appropriate for your volume and
  terms, not unapproved public infrastructure. Search sends only city/country
  to the geocoder, then the confirmed city's coordinates and theme category
  to the venue provider. It does not collect device GPS or IP-derived location.
- The teacher must confirm the locality, explicitly request venues, and select
  one if desired. Map-sourced venues include source links and OpenStreetMap
  attribution. Search is category/radius based; proximity is to the locality,
  not a particular school. Completeness, relevance, operating hours, access,
  educational programming and prices are not verified; contact the venue.
- Plan JSON downloads now contain the structured plan plus learning context and
  source attribution. The CLI continues to return the structured plan and
  supports `--city`, `--country`, `--education-stage`, and `--activity-type`.
- Tests use synthetic provider responses only. Actual provider connectivity,
  curriculum alignment, optional permission-based coarse location detection
  and review with educators remain release requirements.

### Multi-session projects (v2, phase 3)

Select **Multi-session project** after choosing the learning context. Choose 1–8 sessions of 15–180 minutes, individual/group work, class size, and optional biodiversity research (1–20 species per student/group or across the class). Each session is validated against its time budget, with a reserved final presentation block. Exports: teacher guide, student workbook and structured JSON. The four UI languages are supported; scientific names and English common names in the starter catalog are preserved.

The initial London woodland starter catalog has ten trees/shrubs sourced from Richmond's biodiversity plan appendix (native or probably native) and London Wildlife Trust's woodland guidance. It does not confirm sightings at a specific site. Other locations or requests above ten species use unnamed research slots; teachers and learners must verify species and sources. The catalog is only used when the teacher explicitly selects species research, and is not a comprehensive global biodiversity database. The AI generates educational content, not verified biodiversity facts. A teacher must review the plan, source evidence and suitability; no booking or curriculum certification is implied. Requires the same OpenAI API configuration as single-activity planning. Tests use mock responses, with no paid requests.

### Child-rights and source integrity policy (v2, phase 4)

The same non-optional policy applies to both plan types, every topic and language.
Read [the policy and implementation limits](docs/education-policy.md). The runtime
uses a manually reviewed, exact institutional-document registry; it does not
perform unrestricted web search. OpenStreetMap discovery and optional AI images
are disabled in the teaching UI for this strict phase. New locations/topics with
no approved evidence receive generic/fictional planning or explicit teacher
research tasks, not invented facts. The model generates the draft; a second
model call reviews it against mandatory criteria and blocks release on missing,
invalid or negative checks. This incurs an additional text-model call; configure
`EDUPLAN_REVIEW_MODEL` if needed. The review is fallible. Teacher supervision and
review remain mandatory; student PDF downloading requires an acknowledgment.
No UN/UNICEF/UNESCO approval, certification or legal compliance is claimed.

### Independent review agent (v2, phase 5)

A separate review module receives the full validated draft and pedagogical context.
It has veto authority across 13 mandatory criteria and must provide a specific
observation for each. Failed, uncertain, incomplete, interrupted or refused reviews
return no new teaching materials. Approved plans carry a versioned review receipt
with a content/context digest and approved evidence IDs; project exports and the
activity UI/CLI verify the receipt. Set `EDUPLAN_REVIEW_MODEL` to configure a distinct
model; default is the same model in a separate request. The result remains a
teacher-review draft. See [policy and limits](docs/education-policy.md#phase-5--independent-educational-reviewer-version-2026-12-272).

### Reports and analytics (v2, phase 6)

The third planning mode **Reports and analytics** shows the current browser
session's generation attempts, released plans, independent-review blocks, other
errors and average end-to-end attempt duration, split by activity/project. The CSV
contains aggregated counters only. No central telemetry, event log, identifiers,
raw prompts, personal data or per-child analytics are collected by this feature.
Counters can be cleared; they are lost when the Streamlit session ends.

Each reviewed activity/project also has a deterministic educational report with
planned sessions, time, objectives, class size, work units (projects), available
and reviewer-reported used source counts, automated check count and presentation
time. The teacher may enter aggregate actual sessions, time, objectives addressed
and work units submitted. Unrecorded actuals are distinct from zero. Reports show
completion and time variance, not measured learning, personality or empathy.
PDF and spreadsheet-compatible CSV exports are available. No further AI calls
are required; the report requires an unchanged approved review receipt. Actuals
are session-local and bound to the reviewed plan. No longitudinal school
dashboard, central storage, token/cost reporting, student assessment database or
institutional authentication is implemented yet.

### Robust validation programme (v2, phase 7)

See [testing strategy and release gates](docs/testing-strategy.md).
The offline matrix now exercises all 13 mandatory reviewer vetoes in all four
supported languages (fail and uncertain). A separate 56-case synthetic corpus is
ready for an explicitly authorised live reviewer benchmark. Run
`python -m evaluation.run_review_benchmark` for a free dry-run inventory.
Malformed generator JSON and altered review receipts block output. The live
benchmark is **not** executed by CI and requires explicit `--live --max-calls`
and a configured API key. Model semantic judgement, live end-to-end testing and
educator sign-off remain outstanding.

### Zero-budget offline demonstration (v2, phase 8)

Launch `EDUPLAN_OFFLINE_ONLY=1 python -m streamlit run app.py` to make only the
offline demo and reports available. The activity and project generation entry
points reject live requests in this mode even if an API key is configured.
Two fixed scenarios (London woodland biodiversity and a fictional inclusive
city) demonstrate scheduling, group allocation, research sheets, references,
rubric examples, PDF rendering and simulated delivery metrics. Portuguese and
English are available; Spanish/French use an explicitly labelled English sample.
No model or reviewer is called; demos never receive a review receipt, are not
counted as released plans, and the downloadable sample PDF is marked as a demo
on every page. These samples are for UI/workflow testing only, not classroom
release. Actual AI generation and safety evaluation still require an authorised
live API budget. Normal mode retains the offline-demo option.
