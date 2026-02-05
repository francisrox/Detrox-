from datetime import datetime
from app import db

class Evaluation(db.Model):
    """Evaluation model for bid scoring"""
    __tablename__ = 'evaluations'
    
    id = db.Column(db.Integer, primary_key=True)
    bid_id = db.Column(db.Integer, db.ForeignKey('bids.id'), nullable=False, index=True)
    evaluator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    score = db.Column(db.Float, nullable=False)
    comments = db.Column(db.Text)
    criteria = db.Column(db.JSON)  # Store evaluation criteria as JSON
    is_locked = db.Column(db.Boolean, default=False, nullable=False)
    evaluated_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Unique constraint: one evaluation per evaluator per bid
    __table_args__ = (
        db.UniqueConstraint('bid_id', 'evaluator_id', name='unique_bid_evaluator'),
    )
    
    def __repr__(self):
        return f'<Evaluation Bid#{self.bid_id} Score:{self.score}>'
