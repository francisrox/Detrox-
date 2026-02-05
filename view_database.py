"""
View Database Contents in Readable Format
This script displays all data from the procurement.db database
"""

from app import create_app, db
from app.models.user import User
from app.models.vendor import Vendor
from app.models.bid import Bid
from app.models.evaluation import Evaluation
from app.models.approval import Approval
from app.models.blockchain_log import BlockchainLog
from datetime import datetime

app = create_app('development')

def print_section(title):
    """Print a section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

with app.app_context():
    print("\n" + "🔐 SECURE PROCUREMENT DATABASE CONTENTS" + "\n")
    print(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # ============================================================================
    # USERS
    # ============================================================================
    print_section("👥 USERS")
    users = User.query.all()
    print(f"\nTotal Users: {len(users)}\n")
    
    for user in users:
        print(f"ID: {user.id}")
        print(f"  Username: {user.username}")
        print(f"  Email: {user.email}")
        print(f"  Role: {user.role}")
        print(f"  Created: {user.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 40)
    
    # ============================================================================
    # VENDORS
    # ============================================================================
    print_section("🏢 VENDORS")
    vendors = Vendor.query.all()
    print(f"\nTotal Vendors: {len(vendors)}\n")
    
    for vendor in vendors:
        print(f"ID: {vendor.id}")
        print(f"  Company Name: {vendor.company_name}")
        print(f"  Registration #: {vendor.registration_number}")
        print(f"  Contact Person: {vendor.contact_person}")
        print(f"  Email: {vendor.email}")
        print(f"  Phone: {vendor.phone}")
        print(f"  Address: {vendor.address}")
        print(f"  Status: {vendor.verification_status}")
        print(f"  User ID: {vendor.user_id}")
        print(f"  Created: {vendor.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 40)
    
    # ============================================================================
    # BIDS
    # ============================================================================
    print_section("📋 BIDS")
    bids = Bid.query.all()
    print(f"\nTotal Bids: {len(bids)}\n")
    
    for bid in bids:
        print(f"ID: {bid.id}")
        print(f"  Title: {bid.title}")
        print(f"  Description: {bid.description[:100]}..." if len(bid.description) > 100 else f"  Description: {bid.description}")
        print(f"  Price: ₹{bid.price:,.2f}")
        print(f"  Status: {bid.status}")
        print(f"  Version: {bid.version}")
        print(f"  Vendor: {bid.vendor.company_name}")
        if bid.submitted_at:
            print(f"  Submitted: {bid.submitted_at.strftime('%Y-%m-%d %H:%M:%S')}")
        if bid.deadline:
            print(f"  Deadline: {bid.deadline.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Created: {bid.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  Updated: {bid.updated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 40)
    
    # ============================================================================
    # EVALUATIONS
    # ============================================================================
    print_section("⭐ EVALUATIONS")
    evaluations = Evaluation.query.all()
    print(f"\nTotal Evaluations: {len(evaluations)}\n")
    
    for evaluation in evaluations:
        print(f"ID: {evaluation.id}")
        print(f"  Bid: {evaluation.bid.title}")
        print(f"  Evaluator: {evaluation.evaluator.username}")
        print(f"  Overall Score: {evaluation.score}/100")
        print(f"  Criteria Scores:")
        print(f"    - Technical Capability: {evaluation.technical_score}/100")
        print(f"    - Financial Viability: {evaluation.financial_score}/100")
        print(f"    - Past Performance: {evaluation.past_performance_score}/100")
        print(f"    - Compliance: {evaluation.compliance_score}/100")
        print(f"    - Innovation: {evaluation.innovation_score}/100")
        print(f"  Comments: {evaluation.comments}")
        print(f"  Locked: {'✅ Yes' if evaluation.is_locked else '❌ No'}")
        print(f"  Created: {evaluation.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 40)
    
    # ============================================================================
    # APPROVALS
    # ============================================================================
    print_section("✅ APPROVALS")
    approvals = Approval.query.all()
    print(f"\nTotal Approvals: {len(approvals)}\n")
    
    for approval in approvals:
        print(f"ID: {approval.id}")
        print(f"  Bid: {approval.bid.title}")
        print(f"  Approver: {approval.approver.username}")
        print(f"  Approval Type: {approval.approval_type}")
        print(f"  Status: {approval.status}")
        print(f"  Comments: {approval.comments}")
        print(f"  Created: {approval.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
        if approval.approved_at:
            print(f"  Approved: {approval.approved_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 40)
    
    # ============================================================================
    # BLOCKCHAIN LOGS
    # ============================================================================
    print_section("🔗 BLOCKCHAIN AUDIT TRAIL")
    blockchain_logs = BlockchainLog.query.order_by(BlockchainLog.block_index).all()
    print(f"\nTotal Blocks: {len(blockchain_logs)}\n")
    
    print("Recent 10 Blocks:\n")
    for log in blockchain_logs[-10:]:  # Show last 10 blocks
        print(f"Block #{log.block_index}")
        print(f"  Timestamp: {log.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"  User ID: {log.user_id}")
        print(f"  Action: {log.action_type}")
        print(f"  Entity: {log.entity_type} #{log.entity_id}")
        print(f"  Hash: {log.current_hash[:32]}...")
        print(f"  Previous Hash: {log.previous_hash[:32] if log.previous_hash else 'None (Genesis Block)'}...")
        print("-" * 40)
    
    # ============================================================================
    # STATISTICS
    # ============================================================================
    print_section("📊 DATABASE STATISTICS")
    
    print(f"""
Total Records:
  - Users: {User.query.count()}
  - Vendors: {Vendor.query.count()}
  - Bids: {Bid.query.count()}
  - Evaluations: {Evaluation.query.count()}
  - Approvals: {Approval.query.count()}
  - Blockchain Blocks: {BlockchainLog.query.count()}

Vendor Status:
  - Verified: {Vendor.query.filter_by(verification_status='VERIFIED').count()}
  - Pending: {Vendor.query.filter_by(verification_status='PENDING').count()}
  - Rejected: {Vendor.query.filter_by(verification_status='REJECTED').count()}

Bid Status:
  - Draft: {Bid.query.filter_by(status='DRAFT').count()}
  - Submitted: {Bid.query.filter_by(status='SUBMITTED').count()}
  - Under Evaluation: {Bid.query.filter_by(status='UNDER_EVALUATION').count()}
  - Pending Technical: {Bid.query.filter_by(status='PENDING_TECHNICAL').count()}
  - Pending Financial: {Bid.query.filter_by(status='PENDING_FINANCIAL').count()}
  - Pending Security: {Bid.query.filter_by(status='PENDING_SECURITY').count()}
  - Locked: {Bid.query.filter_by(status='LOCKED').count()}
  - Rejected: {Bid.query.filter_by(status='REJECTED').count()}

User Roles:
  - Vendors: {User.query.filter_by(role='VENDOR').count()}
  - Evaluators: {User.query.filter_by(role='EVALUATOR').count()}
  - Technical Approvers: {User.query.filter_by(role='TECHNICAL_APPROVER').count()}
  - Financial Approvers: {User.query.filter_by(role='FINANCIAL_APPROVER').count()}
  - Security Approvers: {User.query.filter_by(role='SECURITY_APPROVER').count()}
  - Auditors: {User.query.filter_by(role='AUDITOR').count()}
  - Admins: {User.query.filter_by(role='ADMIN').count()}
    """)
    
    print("="*80)
    print("\n✅ Database export complete!\n")
    print("💡 Tip: You can redirect this output to a file:")
    print("   python view_database.py > database_contents.txt\n")
