"""
Simple script to manually fix bid status
Run this with: python fix_bid_for_approval.py
"""

from app import create_app, db
from app.models.bid import Bid
from app.models.evaluation import Evaluation

app = create_app('development')

with app.app_context():
    print("\n" + "="*60)
    print("CHECKING BID STATUS")
    print("="*60)
    
    bids = Bid.query.all()
    
    if not bids:
        print("❌ No bids found in database!")
        print("\nCreate a bid first:")
        print("1. Login as vendor1 / demo123")
        print("2. Go to Bids → Create New Bid")
        print("3. Fill in details and submit")
    else:
        for bid in bids:
            print(f"\nBid #{bid.id}: {bid.title}")
            print(f"  Current Status: {bid.status}")
            print(f"  Vendor ID: {bid.vendor_id}")
            
            # Check evaluations
            evals = Evaluation.query.filter_by(bid_id=bid.id).all()
            print(f"  Evaluations: {len(evals)}")
            for ev in evals:
                print(f"    - Score: {ev.score}, Locked: {ev.is_locked}")
            
            # Fix the status
            if bid.status != Bid.STATUS_PENDING_TECHNICAL:
                print(f"\n  🔧 FIXING: Changing status to PENDING_TECHNICAL")
                bid.status = Bid.STATUS_PENDING_TECHNICAL
                db.session.commit()
                print(f"  ✅ FIXED: Bid #{bid.id} is now {bid.status}")
            else:
                print(f"  ✅ Already correct: {bid.status}")
    
    print("\n" + "="*60)
    print("DONE!")
    print("="*60)
    print("\nNow login as tech_approver / demo123")
    print("The bid should appear in the Approvals dashboard!")
    print()
