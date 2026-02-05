"""
Admin Routes - System administration and management
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models.user import User
from app.models.vendor import Vendor
from app.models.bid import Bid
from app.models.evaluation import Evaluation
from app.models.approval import Approval
from app.models.blockchain_log import BlockchainLog
from app.utils.decorators import role_required
from app import db
from sqlalchemy import func

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.route('/dashboard')
@login_required
@role_required(User.ROLE_ADMIN)
def dashboard():
    """Admin dashboard with system overview"""
    
    # Get statistics
    stats = {
        'total_users': User.query.count(),
        'total_vendors': Vendor.query.count(),
        'verified_vendors': Vendor.query.filter_by(verification_status=Vendor.STATUS_VERIFIED).count(),
        'total_bids': Bid.query.count(),
        'submitted_bids': Bid.query.filter(Bid.status != Bid.STATUS_DRAFT).count(),
        'total_evaluations': Evaluation.query.count(),
        'total_approvals': Approval.query.count(),
        'blockchain_logs': BlockchainLog.query.count()
    }
    
    # Get recent activity
    recent_bids = Bid.query.order_by(Bid.created_at.desc()).limit(5).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    pending_vendors = Vendor.query.filter_by(verification_status=Vendor.STATUS_PENDING).all()
    
    # Bid status breakdown
    bid_status_counts = db.session.query(
        Bid.status, func.count(Bid.id)
    ).group_by(Bid.status).all()
    
    return render_template('admin/dashboard.html',
                         stats=stats,
                         recent_bids=recent_bids,
                         recent_users=recent_users,
                         pending_vendors=pending_vendors,
                         bid_status_counts=bid_status_counts)

@bp.route('/users')
@login_required
@role_required(User.ROLE_ADMIN)
def users():
    """List all users"""
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)

@bp.route('/vendors')
@login_required
@role_required(User.ROLE_ADMIN)
def vendors():
    """List all vendors"""
    all_vendors = Vendor.query.order_by(Vendor.created_at.desc()).all()
    return render_template('admin/vendors.html', vendors=all_vendors)

@bp.route('/system-health')
@login_required
@role_required(User.ROLE_ADMIN)
def system_health():
    """System health and integrity check"""
    from app.services.blockchain_service import BlockchainService
    
    # Check blockchain integrity
    verification_result = BlockchainService.verify_chain()
    
    # Get database stats
    db_stats = {
        'users': User.query.count(),
        'vendors': Vendor.query.count(),
        'bids': Bid.query.count(),
        'evaluations': Evaluation.query.count(),
        'approvals': Approval.query.count(),
        'blockchain_logs': BlockchainLog.query.count()
    }
    
    return render_template('admin/system_health.html',
                         blockchain_valid=verification_result['valid'],
                         blockchain_message=verification_result['message'],
                         total_blocks=verification_result['total_blocks'],
                         db_stats=db_stats)

@bp.route('/vendor/<int:vendor_id>/verify', methods=['POST'])
@login_required
@role_required(User.ROLE_ADMIN)
def verify_vendor(vendor_id):
    """Verify a vendor"""
    vendor = Vendor.query.get_or_404(vendor_id)
    vendor.verification_status = Vendor.STATUS_VERIFIED
    db.session.commit()
    
    flash(f'Vendor "{vendor.company_name}" has been verified!', 'success')
    return redirect(url_for('admin.vendors'))

@bp.route('/vendor/<int:vendor_id>/reject', methods=['POST'])
@login_required
@role_required(User.ROLE_ADMIN)
def reject_vendor(vendor_id):
    """Reject a vendor"""
    vendor = Vendor.query.get_or_404(vendor_id)
    vendor.verification_status = Vendor.STATUS_REJECTED
    db.session.commit()
    
    flash(f'Vendor "{vendor.company_name}" has been rejected.', 'warning')
    return redirect(url_for('admin.vendors'))
