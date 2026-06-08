# app.py - Flask server with routes and UI

from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Lead, RawLead, Outreach, FollowUp, Meeting
from scraper import scrape_from_api, scrape_from_csv, save_raw_leads
from ai_engine import qualify_lead, generate_outreach
import config
from datetime import datetime
import os
 
app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = config.SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# Import scheduler (starts background thread)
from scheduler import scheduler  # noqa

# ---------- Helper ----------
def get_stats():
    total = Lead.query.count()
    qualified = Lead.query.filter(Lead.score >= 70).count()
    meetings = Meeting.query.count()
    return total, qualified, meetings

# ---------- Routes ----------
@app.route('/')
def index():
    total, qualified, meetings = get_stats()
    now = datetime.utcnow()
    upcoming = FollowUp.query.filter(FollowUp.scheduled_date > now, FollowUp.status == 'pending').all()
    return render_template('index.html', total=total, qualified=qualified, meetings=meetings, followups=upcoming)

@app.route('/leads')
def leads():
    qualified_only = request.args.get('qualified', 'false').lower() == 'true'
    query = Lead.query
    if qualified_only:
        query = query.filter(Lead.score >= 70)
    leads_list = query.all()
    return render_template('leads.html', leads=leads_list, qualified_only=qualified_only)

@app.route('/scrape', methods=['POST'])
def scrape():
    source = request.form.get('source')
    if source == 'api':
        url = request.form.get('api_url', config.DEFAULT_API_SOURCE)
        leads = scrape_from_api(url)
        count = save_raw_leads(leads, 'api')
        flash(f'Scraped {count} leads from API', 'success')
    elif source == 'csv':
        file = request.files.get('csv_file')
        if file:
            filepath = os.path.join('/tmp', file.filename)
            file.save(filepath)
            leads = scrape_from_csv(filepath)
            count = save_raw_leads(leads, 'csv')
            flash(f'Imported {count} leads from CSV', 'success')
        else:
            flash('No CSV file uploaded', 'danger')
    return redirect(url_for('leads'))

@app.route('/qualify/<int:lead_id>')
def qualify(lead_id):
    lead = Lead.query.get_or_404(lead_id)
    lead_dict = {
        'name': lead.name,
        'company': lead.company,
        'email': lead.email,
        'raw_data': lead.raw.raw_data if lead.raw else ''
    }
    score, reason = qualify_lead(lead_dict)
    lead.score = score
    lead.qualification_reason = reason
    if score >= 70:
        lead.status = 'qualified'
    db.session.commit()
    flash(f'Lead {lead.name} scored {score}: {reason}', 'info')
    return redirect(url_for('leads'))

@app.route('/qualify_all')
def qualify_all():
    unqualified = Lead.query.filter(Lead.score == 0).all()
    for lead in unqualified:
        lead_dict = {
            'name': lead.name,
            'company': lead.company,
            'email': lead.email,
            'raw_data': lead.raw.raw_data if lead.raw else ''
        }
        score, reason = qualify_lead(lead_dict)
        lead.score = score
        lead.qualification_reason = reason
        if score >= 70:
            lead.status = 'qualified'
    db.session.commit()
    flash(f'Qualified {len(unqualified)} leads', 'success')
    return redirect(url_for('leads'))

@app.route('/outreach/<int:lead_id>', methods=['GET', 'POST'])
def outreach(lead_id):
    lead = Lead.query.get_or_404(lead_id)
    if request.method == 'POST':
        lead_dict = {'name': lead.name, 'company': lead.company, 'email': lead.email}
        email_content = generate_outreach(lead_dict)
        outreach_record = Outreach(lead_id=lead.id, content=email_content)
        db.session.add(outreach_record)
        db.session.commit()
        # Mark as sent (simulated)
        outreach_record.sent_at = datetime.utcnow()
        lead.status = 'contacted'
        db.session.commit()
        flash('Email generated and marked as sent (simulated).', 'success')
        return redirect(url_for('leads'))
    return render_template('outreach.html', lead=lead)

@app.route('/booking/<int:lead_id>', methods=['GET', 'POST'])
def booking(lead_id):
    lead = Lead.query.get_or_404(lead_id)
    if request.method == 'POST':
        date_str = request.form.get('date')
        time_str = request.form.get('time')
        if date_str and time_str:
            dt_str = f"{date_str} {time_str}"
            booked_time = datetime.strptime(dt_str, '%Y-%m-%d %H:%M')
            meeting = Meeting(
                lead_id=lead.id,
                booked_time=booked_time,
                calendar_link="https://calendar.google.com/event?demo"
            )
            db.session.add(meeting)
            lead.status = 'meeting'
            db.session.commit()
            flash(f'Meeting booked for {booked_time}', 'success')
        else:
            flash('Please select date and time', 'danger')
        return redirect(url_for('leads'))
    return render_template('booking.html', lead=lead)

if __name__ == '__main__':
    app.run(debug=True, port=5000)