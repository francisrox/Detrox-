from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    """User model for authentication and authorization"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    vendor = db.relationship('Vendor', backref='user', uselist=False, cascade='all, delete-orphan')
    evaluations = db.relationship('Evaluation', backref='evaluator', lazy='dynamic')
    approvals = db.relationship('Approval', backref='approver', lazy='dynamic')
    blockchain_logs = db.relationship('BlockchainLog', backref='user', lazy='dynamic')
    
    # Role constants
    ROLE_VENDOR = 'VENDOR'
    ROLE_EVALUATOR = 'EVALUATOR'
    ROLE_TECHNICAL_APPROVER = 'TECHNICAL_APPROVER'
    ROLE_FINANCIAL_APPROVER = 'FINANCIAL_APPROVER'
    ROLE_SECURITY_APPROVER = 'SECURITY_APPROVER'
    ROLE_AUDITOR = 'AUDITOR'
    ROLE_ADMIN = 'ADMIN'
    
    ROLES = [
        ROLE_VENDOR,
        ROLE_EVALUATOR,
        ROLE_TECHNICAL_APPROVER,
        ROLE_FINANCIAL_APPROVER,
        ROLE_SECURITY_APPROVER,
        ROLE_AUDITOR,
        ROLE_ADMIN
    ]
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role):
        """Check if user has specific role"""
        return self.role == role
    
    def __repr__(self):
        return f'<User {self.username} ({self.role})>'
