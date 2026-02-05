from datetime import datetime
from app import db

class BlockchainLog(db.Model):
    """Blockchain-style immutable audit log"""
    __tablename__ = 'blockchain_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    block_index = db.Column(db.Integer, unique=True, nullable=False, index=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action_type = db.Column(db.String(50), nullable=False, index=True)
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.Integer, nullable=False)
    data_snapshot = db.Column(db.JSON, nullable=False)  # Snapshot of data at time of action
    previous_hash = db.Column(db.String(64))  # SHA-256 hash of previous block
    current_hash = db.Column(db.String(64), nullable=False, unique=True)  # SHA-256 hash of this block
    
    # Action type constants
    ACTION_CREATE = 'CREATE'
    ACTION_UPDATE = 'UPDATE'
    ACTION_DELETE = 'DELETE'
    ACTION_APPROVE = 'APPROVE'
    ACTION_REJECT = 'REJECT'
    ACTION_EVALUATE = 'EVALUATE'
    ACTION_SUBMIT = 'SUBMIT'
    ACTION_LOGIN = 'LOGIN'
    
    # Entity type constants
    ENTITY_USER = 'USER'
    ENTITY_VENDOR = 'VENDOR'
    ENTITY_BID = 'BID'
    ENTITY_EVALUATION = 'EVALUATION'
    ENTITY_APPROVAL = 'APPROVAL'
    
    def __repr__(self):
        return f'<Block #{self.block_index} {self.action_type} {self.entity_type}#{self.entity_id}>'
