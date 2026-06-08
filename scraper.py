# scraper.py - Multi-source lead importer with duplicate detection

import requests
import json
import pandas as pd
from models import db, RawLead, Lead

def scrape_from_api(url):
    """
    Fetch leads from a REST API.
    Expected response: JSON array where each object contains 'name', 'email', and optionally 'company'.
    Demo URL: https://jsonplaceholder.typicode.com/users
    """
    resp = requests.get(url)
    resp.raise_for_status()          # Raise error for bad status codes
    data = resp.json()               # Assume JSON response

    leads = []
    for item in data:
        # Normalize various API structures into our internal format
        name = item.get('name', 'Unknown')
        # Handle company field that could be a string or a nested object
        company_raw = item.get('company')
        if isinstance(company_raw, dict):
            company = company_raw.get('name', '')
        else:
            company = company_raw or ''
        email = item.get('email', f"{item.get('username', 'user')}@example.com")

        leads.append({
            'name': name,
            'company': company,
            'email': email,
            'raw_data': json.dumps(item)   # Store full original data for audit
        })
    return leads

def scrape_from_csv(filepath):
    """
    Read leads from a CSV file.
    Required columns: name, email.
    Optional column: company.
    """
    df = pd.read_csv(filepath)
    leads = []
    for _, row in df.iterrows():
        leads.append({
            'name': row.get('name', ''),
            'company': row.get('company', ''),
            'email': row.get('email', ''),
            'raw_data': row.to_json()
        })
    return leads

def save_raw_leads(leads, source_name):
    """
    Insert leads into database, skipping any with duplicate email.
    Returns the number of NEW leads successfully added.
    """
    new_count = 0
    for lead_dict in leads:
        # Check if a lead with this email already exists
        existing = Lead.query.filter(Lead.email == lead_dict['email']).first()
        if existing:
            print(f"⚠️ Skipping duplicate email: {lead_dict['email']}")
            continue   # Skip this lead

        # Insert raw lead record
        raw = RawLead(source=source_name, raw_data=lead_dict['raw_data'])
        db.session.add(raw)
        db.session.flush()          # Get raw.id without committing yet

        # Insert main lead record
        lead = Lead(
            raw_id=raw.id,
            name=lead_dict['name'],
            company=lead_dict['company'],
            email=lead_dict['email'],
            score=0.0,              # Not yet qualified by AI
            status='new'
        )
        db.session.add(lead)
        new_count += 1

    db.session.commit()
    return new_count