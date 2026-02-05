"""
Approval Routes - Multi-level approval workflow endpoints
"""

from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from app.services.approval_service import ApprovalService
from app.models.bid import Bid
from app.models.approval import Approval
from app.models.user import User
from app.utils.decorators import any_role
from app import db

bp = Blueprint('approval', __name__, url_prefix='/approval')

@bp.route('/dashboard')
@login_required
@any_role([User.ROLE_TECHNICAL_APPROVER, User.ROLE_FINANCIAL_APPROVER, User.ROLE_SECURITY_APPROVER])
def dashboard():
    """Approver dashboard"""
    # Determine approval type based on role
    approval_type_map = {
        User.ROLE_TECHNICAL_APPROVER: Approval.TYPE_TECHNICAL,
        User.ROLE_FINANCIAL_APPROVER: Approval.TYPE_FINANCIAL,
        User.ROLE_SECURITY_APPROVER: Approval.TYPE_SECURITY
    }
    
    approval_type = approval_type_map.get(current_user.role)
    
    # Get bids pending this type of approval
    pending_bids = ApprovalService.get_pending_approvals(current_user.id)
    
    # Get approvals by current user
    my_approvals = Approval.query.filter_by(
        approver_id=current_user.id
    ).order_by(Approval.approved_at.desc()).all()
    
    return render_template('approval/dashboard.html',
                         approval_type=approval_type,
                         pending_bids=pending_bids,
                         my_approvals=my_approvals)

@bp.route('/review/<int:bid_id>', methods=['GET', 'POST'])
@login_required
@any_role([User.ROLE_TECHNICAL_APPROVER, User.ROLE_FINANCIAL_APPROVER, User.ROLE_SECURITY_APPROVER])
def review_bid(bid_id):
    """Review a bid for approval"""
    bid = Bid.query.get_or_404(bid_id)
    
    # Determine approval type
    approval_type_map = {
        User.ROLE_TECHNICAL_APPROVER: Approval.TYPE_TECHNICAL,
        User.ROLE_FINANCIAL_APPROVER: Approval.TYPE_FINANCIAL,
        User.ROLE_SECURITY_APPROVER: Approval.TYPE_SECURITY
    }
    
    approval_type = approval_type_map.get(current_user.role)
    
    # Check if already approved by this user
    existing_approval = Approval.query.filter_by(
        bid_id=bid_id,
        approver_id=current_user.id,
        approval_type=approval_type
    ).first()
    
    if request.method == 'GET':
        # Get evaluations for this bid
        from app.models.evaluation import Evaluation
        from app.services.evaluation_service import EvaluationService
        
        evaluations = Evaluation.query.filter_by(bid_id=bid_id).all()
        avg_score = EvaluationService.get_average_score(bid_id) if evaluations else 0
        
        # Get previous approvals
        previous_approvals = Approval.query.filter_by(bid_id=bid_id).order_by(Approval.approved_at).all()
        
        return render_template('approval/review.html',
                             bid=bid,
                             approval_type=approval_type,
                             existing_approval=existing_approval,
                             evaluations=evaluations,
                             avg_score=avg_score,
                             previous_approvals=previous_approvals)
    
    try:
        # Get form data
        decision = request.form.get('decision')  # 'approve' or 'reject'
        comments = request.form.get('comments', '')
        
        status = Approval.STATUS_APPROVED if decision == 'approve' else Approval.STATUS_REJECTED
        
        # Create or update approval
        approval = ApprovalService.create_approval(
            bid_id=bid_id,
            approver_id=current_user.id,
            approval_type=approval_type,
            status=status,
            comments=comments
        )
        
        action = 'approved' if status == Approval.STATUS_APPROVED else 'rejected'
        flash(f'Bid {action} successfully!', 'success')
        return redirect(url_for('approval.view_approval', approval_id=approval.id))
        
    except Exception as e:
        flash(f'Failed to process approval: {str(e)}', 'error')
        return redirect(url_for('approval.review_bid', bid_id=bid_id))

@bp.route('/view/<int:approval_id>')
@login_required
@any_role([User.ROLE_TECHNICAL_APPROVER, User.ROLE_FINANCIAL_APPROVER, 
           User.ROLE_SECURITY_APPROVER, User.ROLE_ADMIN, User.ROLE_AUDITOR])
def view_approval(approval_id):
    """View approval details"""
    approval = Approval.query.get_or_404(approval_id)
    
    # Check permissions
    if current_user.role in [User.ROLE_TECHNICAL_APPROVER, User.ROLE_FINANCIAL_APPROVER, User.ROLE_SECURITY_APPROVER]:
        if approval.approver_id != current_user.id:
            flash('Access denied', 'error')
            return redirect(url_for('approval.dashboard'))
    
    return render_template('approval/view.html', approval=approval)

@bp.route('/bid/<int:bid_id>/approvals')
@login_required
def bid_approvals(bid_id):
    """View all approvals for a bid"""
    bid = Bid.query.get_or_404(bid_id)
    approvals = Approval.query.filter_by(bid_id=bid_id).order_by(Approval.approved_at).all()
    
    return render_template('approval/bid_approvals.html',
                         bid=bid,
                         approvals=approvals)

# API Endpoints
@bp.route('/api/approve', methods=['POST'])
@login_required
@any_role([User.ROLE_TECHNICAL_APPROVER, User.ROLE_FINANCIAL_APPROVER, User.ROLE_SECURITY_APPROVER])
def api_approve():
    """API endpoint to approve/reject a bid"""
    data = request.get_json()
    
    try:
        bid_id = data.get('bid_id')
        decision = data.get('decision')  # 'approve' or 'reject'
        comments = data.get('comments', '')
        
        # Determine approval type
        approval_type_map = {
            User.ROLE_TECHNICAL_APPROVER: Approval.TYPE_TECHNICAL,
            User.ROLE_FINANCIAL_APPROVER: Approval.TYPE_FINANCIAL,
            User.ROLE_SECURITY_APPROVER: Approval.TYPE_SECURITY
        }
        
        approval_type = approval_type_map.get(current_user.role)
        status = Approval.STATUS_APPROVED if decision == 'approve' else Approval.STATUS_REJECTED
        
        approval = ApprovalService.create_approval(
            bid_id=bid_id,
            approver_id=current_user.id,
            approval_type=approval_type,
            status=status,
            comments=comments
        )
        
        return jsonify({
            'success': True,
            'approval_id': approval.id,
            'message': f'Bid {decision}d successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
