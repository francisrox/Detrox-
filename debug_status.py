"""
Debug script to check bid and approval status
"""

from app import create_app, db
from app.models.bid import Bid
from app.models.evaluation import Evaluation
from app.models.approval import Approval

app = create_app('development')

with app.app_context():
    print("=" * 60)
    print("BID STATUS CHECK")
    print("=" * 60)
    
    bids = Bid.query.all()
    for bid in bids:
        print(f"\nBid #{bid.id}: {bid.title}")
        print(f"  Status: {bid.status}")
        print(f"  Vendor ID: {bid.vendor_id}")
        
        # Check evaluations
        evals = Evaluation.query.filter_by(bid_id=bid.id).all()
        print(f"  Evaluations: {len(evals)}")
        for ev in evals:
            print(f"    - Score: {ev.score}, Locked: {ev.is_locked}")
        
        # Check approvals
        approvals = Approval.query.filter_by(bid_id=bid.id).all()
        print(f"  Approvals: {len(approvals)}")
        for ap in approvals:
            print(f"    - Type: {ap.approval_type}, Status: {ap.status}")
    
    print("\n" + "=" * 60)
    print("EXPECTED STATUS FOR APPROVALS")
    print("=" * 60)
    print(f"Technical Approver needs: {Bid.STATUS_PENDING_TECHNICAL}")
    print(f"Financial Approver needs: {Bid.STATUS_PENDING_FINANCIAL}")
    print(f"Security Approver needs: {Bid.STATUS_PENDING_SECURITY}")
    
    print("\n" + "=" * 60)
    print("AVAILABLE BID STATUSES")
    print("=" * 60)
    print(f"DRAFT: {Bid.STATUS_DRAFT}")
    print(f"SUBMITTED: {Bid.STATUS_SUBMITTED}")
    print(f"UNDER_EVALUATION: {Bid.STATUS_UNDER_EVALUATION}")
    print(f"PENDING_TECHNICAL: {Bid.STATUS_PENDING_TECHNICAL}")
    print(f"PENDING_FINANCIAL: {Bid.STATUS_PENDING_FINANCIAL}")
    print(f"PENDING_SECURITY: {Bid.STATUS_PENDING_SECURITY}")
    print(f"APPROVED: {Bid.STATUS_APPROVED}")
    print(f"REJECTED: {Bid.STATUS_REJECTED}")
    print(f"LOCKED: {Bid.STATUS_LOCKED}")
