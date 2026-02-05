"""
Manually update bid status to PENDING_TECHNICAL for testing approval workflow
"""

from app import create_app, db
from app.models.bid import Bid
from app.models.evaluation import Evaluation

app = create_app('development')

with app.app_context():
    print("\n" + "="*60)
    print("CHECKING BIDS AND EVALUATIONS")
    print("="*60)
    
    # Find all bids
    bids = Bid.query.all()
    
    if not bids:
        print("\n❌ No bids found!")
    else:
        print(f"\nFound {len(bids)} bid(s):\n")
        
        for bid in bids:
            print(f"Bid #{bid.id}: {bid.title}")
            print(f"  Current Status: {bid.status}")
            print(f"  Vendor: {bid.vendor.company_name}")
            
            # Check evaluations
            evaluations = Evaluation.query.filter_by(bid_id=bid.id).all()
            print(f"  Evaluations: {len(evaluations)}")
            
            for eval in evaluations:
                print(f"    - Evaluator: {eval.evaluator.username}")
                print(f"      Score: {eval.score}/100")
                print(f"      Locked: {'✅ Yes' if eval.is_locked else '❌ No'}")
            
            # If evaluation is locked but bid is not PENDING_TECHNICAL, fix it
            if evaluations and any(e.is_locked for e in evaluations):
                if bid.status not in [Bid.STATUS_PENDING_TECHNICAL, 
                                     Bid.STATUS_PENDING_FINANCIAL, 
                                     Bid.STATUS_PENDING_SECURITY,
                                     Bid.STATUS_LOCKED]:
                    print(f"\n  ⚠️  Evaluation is locked but bid status is {bid.status}")
                    print(f"  🔧 Updating to PENDING_TECHNICAL...")
                    bid.status = Bid.STATUS_PENDING_TECHNICAL
                    db.session.commit()
                    print(f"  ✅ Updated! Bid is now ready for technical approval")
            
            print("-" * 40)
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    # Count bids by status
    pending_tech = Bid.query.filter_by(status=Bid.STATUS_PENDING_TECHNICAL).count()
    pending_fin = Bid.query.filter_by(status=Bid.STATUS_PENDING_FINANCIAL).count()
    pending_sec = Bid.query.filter_by(status=Bid.STATUS_PENDING_SECURITY).count()
    
    print(f"Bids pending TECHNICAL approval: {pending_tech}")
    print(f"Bids pending FINANCIAL approval: {pending_fin}")
    print(f"Bids pending SECURITY approval: {pending_sec}")
    print("="*60 + "\n")
    
    if pending_tech > 0:
        print("✅ You can now login as 'tech_approver' to approve bids!")
    else:
        print("ℹ️  No bids pending technical approval")
        print("   Make sure to:")
        print("   1. Submit a bid as vendor")
        print("   2. Evaluate it as evaluator")
        print("   3. Lock the evaluation")
