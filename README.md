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
