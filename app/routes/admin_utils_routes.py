"""
Admin utility routes for debugging and management
"""

from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from app.models.user import User
from app.models.bid import Bid
from app.models.evaluation import Evaluation
from app.models.approval import Approval
from app.utils.decorators import role_required
from app import db

bp = Blueprint('admin_utils', __name__, url_prefix='/admin/utils')

@bp.route('/debug/bids')
@login_required
@role_required(User.ROLE_ADMIN)
def debug_bids():
    """Debug endpoint to check bid statuses"""
    bids_data = []
    
    for bid in Bid.query.all():
        evals = Evaluation.query.filter_by(bid_id=bid.id).all()
        approvals = Approval.query.filter_by(bid_id=bid.id).all()
        
        bids_data.append({
            'id': bid.id,
            'title': bid.title,
            'status': bid.status,
            'vendor_id': bid.vendor_id,
            'evaluations': [{
                'id': e.id,
                'score': e.score,
                'locked': e.is_locked,
                'evaluator_id': e.evaluator_id
            } for e in evals],
            'approvals': [{
                'id': a.id,
                'type': a.approval_type,
                'status': a.status,
                'approver_id': a.approver_id
            } for a in approvals]
        })
    
    return jsonify({
        'bids': bids_data,
        'expected_statuses': {
            'technical': Bid.STATUS_PENDING_TECHNICAL,
            'financial': Bid.STATUS_PENDING_FINANCIAL,
            'security': Bid.STATUS_PENDING_SECURITY
        }
    })

@bp.route('/fix/bid/<int:bid_id>/to-pending-technical')
@login_required
@role_required(User.ROLE_ADMIN)
def fix_bid_to_pending_technical(bid_id):
    """Manually set bid to PENDING_TECHNICAL status"""
    bid = Bid.query.get_or_404(bid_id)
    old_status = bid.status
    bid.status = Bid.STATUS_PENDING_TECHNICAL
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Bid #{bid_id} status changed from {old_status} to PENDING_TECHNICAL',
        'old_status': old_status,
        'new_status': bid.status
    })
