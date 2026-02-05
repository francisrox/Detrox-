"""
Quick script to update existing bid status for testing
Run this to move SUBMITTED bids to UNDER_EVALUATION status
"""

from app import create_app, db
from app.models.bid import Bid

app = create_app('development')

with app.app_context():
    # Find all SUBMITTED bids
    submitted_bids = Bid.query.filter_by(status=Bid.STATUS_SUBMITTED).all()
    
    if not submitted_bids:
        print("No SUBMITTED bids found")
    else:
        for bid in submitted_bids:
            print(f"Updating Bid #{bid.id}: {bid.title}")
            bid.status = Bid.STATUS_UNDER_EVALUATION
        
        db.session.commit()
        print(f"✓ Updated {len(submitted_bids)} bid(s) to UNDER_EVALUATION status")
        print("\nNow:")
        print("1. Login as evaluator1")
        print("2. Evaluate and lock the evaluation")
        print("3. Bid will move to PENDING_TECHNICAL")
        print("4. Technical approver will see it in their dashboard")
