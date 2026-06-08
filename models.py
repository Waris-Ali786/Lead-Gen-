# models.py - SQLAlchemy ORM models

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class RawLead(db.Model):
    __tablename__ = 'raw_leads'
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(50))
    raw_data = db.Column(db.Text)          # JSON string
    scraped_at = db.Column(db.DateTime, default=datetime.utcnow)

class Lead(db.Model):
    __tablename__ = 'leads'
    id = db.Column(db.Integer, primary_key=True)
    raw_id = db.Column(db.Integer, db.ForeignKey('raw_leads.id'))
    name = db.Column(db.String(100))
    company = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    score = db.Column(db.Float, default=0.0)
    qualification_reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='new')  # new, contacted, meeting, lost
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    raw = db.relationship('RawLead', backref='leads')

class Outreach(db.Model):
    __tablename__ = 'outreach'
    id = db.Column(db.Integer, primary_key=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    content = db.Column(db.Text)
    sent_at = db.Column(db.DateTime, nullable=True)

class FollowUp(db.Model):
    __tablename__ = 'followups'
    id = db.Column(db.Integer, primary_key=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    scheduled_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')

class Meeting(db.Model):
    __tablename__ = 'meetings'
    id = db.Column(db.Integer, primary_key=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'))
    booked_time = db.Column(db.DateTime)
    calendar_link = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)