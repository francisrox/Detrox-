from datetime import datetime
from app import db

class Vendor(db.Model):
    """Vendor model for company information"""
    __tablename__ = 'vendors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    company_name = db.Column(db.String(200), nullable=False)
    registration_number = db.Column(db.String(100), unique=True, nullable=False)
    address = db.Column(db.Text, nullable=False)
    contact_person = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    documents_hash = db.Column(db.String(64))  # SHA-256 hash of uploaded documents
    verification_status = db.Column(db.String(20), default='PENDING', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    bids = db.relationship('Bid', backref='vendor', lazy='dynamic', cascade='all, delete-orphan')
    
    # Status constants
    STATUS_PENDING = 'PENDING'
    STATUS_VERIFIED = 'VERIFIED'
    STATUS_REJECTED = 'REJECTED'
    
    def __repr__(self):
        return f'<Vendor {self.company_name}>'
