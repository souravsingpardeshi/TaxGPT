from app import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # real app would need password hash, email etc.

class TaxRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(120), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Financial Data
    gross_income = db.Column(db.Float)
    regime = db.Column(db.String(10))
    total_tax = db.Column(db.Float)
    
    # Storing full breakdown as JSON (sqlite doesn't support JSON type natively in older versions, using Text)
    raw_data = db.Column(db.Text) 
