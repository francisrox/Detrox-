from datetime import datetime
from app import db

class Approval(db.Model):
    """Approval model for multi-level workflow"""
    __tablename__ = 'approvals'
    
    id = db.Column(db.Integer, primary_key=True)
    bid_id = db.Column(db.Integer, db.ForeignKey('bids.id'), nullable=False, index=True)
    approver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    approval_type = db.Column(db.String(50), nullable=False, index=True)
    status = db.Column(db.String(20), nullable=False)
    comments = db.Column(db.Text)
    signature_hash = db.Column(db.String(64))  # Simulated digital signature
    approved_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Approval type constants
    TYPE_TECHNICAL = 'TECHNICAL'
    TYPE_FINANCIAL = 'FINANCIAL'
    TYPE_SECURITY = 'SECURITY'
    
    # Status constants
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_PENDING = 'PENDING'
    
    def __repr__(self):
        return f'<Approval {self.approval_type} for Bid#{self.bid_id} - {self.status}>'
