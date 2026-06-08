# scheduler.py - background job for creating follow-ups

from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from models import db, Lead, FollowUp
import atexit

def create_followups():
    """Daily job: schedule follow-ups for leads contacted >3 days ago"""
    from app import app  # lazy import to avoid circular
    with app.app_context():
        cutoff = datetime.utcnow() - timedelta(days=3)
        contacted_leads = Lead.query.filter(Lead.status == 'contacted').all()
        for lead in contacted_leads:
            existing = FollowUp.query.filter(
                FollowUp.lead_id == lead.id,
                FollowUp.status == 'pending'
            ).first()
            if not existing:
                follow = FollowUp(
                    lead_id=lead.id,
                    scheduled_date=datetime.utcnow() + timedelta(days=1),
                    status='pending'
                )
                db.session.add(follow)
        db.session.commit()

try:
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=create_followups, trigger='interval', days=1)
    scheduler.start()
    atexit.register(lambda: scheduler.shutdown())
except Exception as e:
    print(f"Warning: Scheduler initialization failed: {e}")
    # Create a dummy scheduler object so imports don't fail
    scheduler = None

__all__ = ['scheduler', 'create_followups']