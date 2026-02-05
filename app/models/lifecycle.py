from datetime import datetime
from app import db

class ProductLifecycle(db.Model):
    """Product lifecycle tracking after contract award"""
    __tablename__ = 'product_lifecycles'
    
    id = db.Column(db.Integer, primary_key=True)
    bid_id = db.Column(db.Integer, db.ForeignKey('bids.id'), nullable=False, unique=True)
    delivery_date = db.Column(db.DateTime)
    installation_date = db.Column(db.DateTime)
    maintenance_records = db.Column(db.JSON)  # Array of maintenance records
    warranty_end_date = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='AWARDED', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status constants
    STATUS_AWARDED = 'AWARDED'
    STATUS_IN_PRODUCTION = 'IN_PRODUCTION'
    STATUS_DELIVERED = 'DELIVERED'
    STATUS_INSTALLED = 'INSTALLED'
    STATUS_OPERATIONAL = 'OPERATIONAL'
    STATUS_MAINTENANCE = 'MAINTENANCE'
    STATUS_WARRANTY_EXPIRED = 'WARRANTY_EXPIRED'
    
    def __repr__(self):
        return f'<Lifecycle Bid#{self.bid_id} - {self.status}>'
