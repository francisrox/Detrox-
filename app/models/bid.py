from datetime import datetime
from app import db

class Bid(db.Model):
    """Bid model for procurement submissions"""
    __tablename__ = 'bids'
    
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendors.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    document_path = db.Column(db.String(500))
    document_hash = db.Column(db.String(64))  # SHA-256 hash
    version = db.Column(db.Integer, default=1, nullable=False)
    parent_bid_id = db.Column(db.Integer, db.ForeignKey('bids.id'), nullable=True)
    status = db.Column(db.String(50), default='DRAFT', nullable=False, index=True)
    deadline = db.Column(db.DateTime, nullable=True)
    submitted_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    evaluations = db.relationship('Evaluation', backref='bid', lazy='dynamic', cascade='all, delete-orphan')
    approvals = db.relationship('Approval', backref='bid', lazy='dynamic', cascade='all, delete-orphan')
    versions = db.relationship('Bid', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    lifecycle = db.relationship('ProductLifecycle', backref='bid', uselist=False, cascade='all, delete-orphan')
    
    # Status constants
    STATUS_DRAFT = 'DRAFT'
    STATUS_SUBMITTED = 'SUBMITTED'
    STATUS_UNDER_EVALUATION = 'UNDER_EVALUATION'
    STATUS_PENDING_TECHNICAL = 'PENDING_TECHNICAL'
    STATUS_PENDING_FINANCIAL = 'PENDING_FINANCIAL'
    STATUS_PENDING_SECURITY = 'PENDING_SECURITY'
    STATUS_APPROVED = 'APPROVED'
    STATUS_REJECTED = 'REJECTED'
    STATUS_LOCKED = 'LOCKED'
    
    def __repr__(self):
        return f'<Bid {self.title} v{self.version} ({self.status})>'
