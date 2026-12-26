# resume-matcher-ai

Resume-to-job matcher. Runs on a laptop CPU, needs no API keys.
Needs Python 3.10 to 3.13.

## Setup (3 steps)

1. Create and activate a virtual environment

       python -m venv .venv
       source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\Activate.ps1

2. Install pinned packages

       pip install -r requirements.txt

3. Generate data and run tests

       python -m matcher.data_gen --seed 42
       pytest

## Output (`data/synthetic/`)

| File | Rows | Fields |
|---|---|---|
| candidates.jsonl | 300 | candidate_id, city, years_exp, raw_skills, resume_text |
| jobs.jsonl | 60 | job_id, title, required_skills, preferred_skills, created_at |
| outcomes.jsonl | 1200 | candidate_id, job_id, applied_at, shortlisted |

Dates cover 1 January to 30 June 2026. Skills are deliberately messy
(casing, spaces, aliases) and some fresh graduates have no skills.
All data is synthetic. The same seed gives byte-identical files.
