"""
Database models for PARVATI INDIA Invoice SaaS
Uses SQLite with SQLAlchemy ORM
"""
import os
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Client(db.Model):
    """Client model for storing client information"""
    __tablename__ = 'clients'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True)
    website = db.Column(db.String(500))
    emails = db.Column(db.Text)  # Stored as comma-separated values
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship with invoices
    invoices = db.relationship('Invoice', backref='client', lazy=True)
    
    def get_emails_list(self):
        """Return emails as a list"""
        if self.emails:
            return [email.strip() for email in self.emails.split(',')]
        return []
    
    def set_emails_list(self, emails_list):
        """Set emails from a list"""
        self.emails = ', '.join(emails_list)
    
    def __repr__(self):
        return f'<Client {self.name}>'


class Invoice(db.Model):
    """Invoice model for storing invoice information"""
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), nullable=False, unique=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    
    # Invoice details
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    amount_ht = db.Column(db.Float, nullable=False)  # Amount before tax
    tva_rate = db.Column(db.Float, default=0.20)  # TVA rate (20%)
    amount_tva = db.Column(db.Float, nullable=False)  # TVA amount
    amount_ttc = db.Column(db.Float, nullable=False)  # Total amount with tax
    
    # PDF storage
    pdf_path = db.Column(db.String(500))
    
    # Email tracking
    sent_at = db.Column(db.DateTime)
    sent_to = db.Column(db.Text)  # Comma-separated email addresses
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def calculate_amounts(self):
        """Calculate TVA and TTC amounts based on HT amount"""
        self.amount_tva = round(self.amount_ht * self.tva_rate, 2)
        self.amount_ttc = round(self.amount_ht + self.amount_tva, 2)
    
    @staticmethod
    def generate_invoice_number():
        """Generate a unique invoice number"""
        now = datetime.utcnow()
        year = now.strftime('%Y')
        month = now.strftime('%m')
        
        # Count existing invoices for this month
        count = Invoice.query.filter(
            db.extract('year', Invoice.date) == int(year),
            db.extract('month', Invoice.date) == int(month)
        ).count()
        
        return f"PARVATI-{year}{month}-{count + 1:04d}"
    
    def __repr__(self):
        return f'<Invoice {self.invoice_number}>'


def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Initialize default clients if they don't exist
        from config import Config
        
        for client_name, client_data in Config.CLIENTS.items():
            existing = Client.query.filter_by(name=client_name).first()
            if not existing:
                client = Client(
                    name=client_name,
                    website=client_data['website'],
                    emails=', '.join(client_data['emails'])
                )
                db.session.add(client)
        
        db.session.commit()
