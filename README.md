# Lead Gen

A Flask-based lead generation dashboard that imports leads, stores them in SQLite, qualifies them with AI, generates outreach messages, and tracks meetings/follow-ups.

## What It Does

- Import leads from a REST API or CSV file
- Store raw lead data and normalized lead records
- Skip duplicate leads by email
- Score leads with Groq/Llama based on B2B fit
- Generate personalized outreach emails
- Track contacted leads, booked meetings, and follow-up tasks
- Run a background scheduler for pending follow-ups

## Architecture

```text
Lead_GEN/
├── app.py              # Flask app, routes, UI flow, database setup
├── ai_engine.py        # Groq AI lead scoring and outreach generation
├── scraper.py          # API/CSV lead import and deduplication
├── models.py           # SQLAlchemy models
├── scheduler.py        # APScheduler follow-up job
├── config.py           # Environment and app configuration
├── templates/          # Jinja HTML pages
├── static/             # CSS assets
├── instance/           # Local SQLite database location
└── requirements.txt    # Python dependencies
```

## Main Flow

1. Leads are imported from an API or CSV through `scraper.py`.
2. Raw source data is saved in `RawLead`.
3. Clean lead records are saved in `Lead`.
4. `ai_engine.py` sends lead context to Groq and returns a score plus reason.
5. Qualified leads can receive AI-generated outreach.
6. Meetings and follow-ups are tracked in the dashboard.

## Tech Stack

- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- Groq API
- APScheduler
- Pandas
- Requests

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama3-70b-8192
```

Run the app:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## CSV Import Format

CSV files should include:

```csv
name,email,company
Jane Doe,jane@example.com,Example Inc
```

## Notes

- The SQLite database is created locally in `instance/leadgen.db`.
- Outreach sending is currently simulated and marked as sent in the app.
- `.env`, virtual environments, caches, and local databases are ignored from Git.
