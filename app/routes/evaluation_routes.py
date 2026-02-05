"""
Evaluation Routes - Bid evaluation and scoring endpoints
"""

from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from app.services.evaluation_service import EvaluationService
from app.models.bid import Bid
from app.models.evaluation import Evaluation
from app.models.user import User
from app.utils.decorators import role_required, any_role
from app import db

bp = Blueprint('evaluation', __name__, url_prefix='/evaluation')

@bp.route('/dashboard')
@login_required
@role_required(User.ROLE_EVALUATOR)
def dashboard():
    """Evaluator dashboard"""
    # Get bids that are ready for evaluation
    bids_to_evaluate = Bid.query.filter(
        Bid.status.in_([Bid.STATUS_SUBMITTED, Bid.STATUS_UNDER_EVALUATION])
    ).order_by(Bid.submitted_at.desc()).all()
    
    # Get evaluations by current user
    my_evaluations = Evaluation.query.filter_by(
        evaluator_id=current_user.id
    ).order_by(Evaluation.evaluated_at.desc()).all()
    
    return render_template('evaluation/dashboard.html', 
                         bids=bids_to_evaluate,
                         my_evaluations=my_evaluations)

@bp.route('/evaluate/<int:bid_id>', methods=['GET', 'POST'])
@login_required
@role_required(User.ROLE_EVALUATOR)
def evaluate_bid(bid_id):
    """Evaluate a bid"""
    bid = Bid.query.get_or_404(bid_id)
    
    # Check if bid is in correct status
    if bid.status not in [Bid.STATUS_SUBMITTED, Bid.STATUS_UNDER_EVALUATION]:
        flash('This bid is not available for evaluation', 'error')
        return redirect(url_for('evaluation.dashboard'))
    
    # Check if already evaluated by this user
    existing_eval = Evaluation.query.filter_by(
        bid_id=bid_id,
        evaluator_id=current_user.id
    ).first()
    
    if request.method == 'GET':
        return render_template('evaluation/evaluate.html', 
                             bid=bid, 
                             existing_eval=existing_eval)
    
    try:
        # Get form data
        score = int(request.form.get('score'))
        comments = request.form.get('comments', '')
        criteria = {
            'technical': int(request.form.get('technical', 0)),
            'financial': int(request.form.get('financial', 0)),
            'experience': int(request.form.get('experience', 0)),
            'compliance': int(request.form.get('compliance', 0))
        }
        
        if existing_eval:
            # Update existing evaluation
            evaluation = EvaluationService.update_evaluation(
                evaluation_id=existing_eval.id,
                user_id=current_user.id,
                score=score,
                comments=comments,
                criteria=criteria
            )
            flash('Evaluation updated successfully!', 'success')
        else:
            # Create new evaluation
            evaluation = EvaluationService.create_evaluation(
                bid_id=bid_id,
                evaluator_id=current_user.id,
                score=score,
                comments=comments,
                criteria=criteria
            )
            flash('Evaluation submitted successfully!', 'success')
        
        return redirect(url_for('evaluation.view_evaluation', evaluation_id=evaluation.id))
        
    except Exception as e:
        flash(f'Failed to submit evaluation: {str(e)}', 'error')
        return render_template('evaluation/evaluate.html', 
                             bid=bid, 
                             existing_eval=existing_eval)

@bp.route('/view/<int:evaluation_id>')
@login_required
@any_role([User.ROLE_EVALUATOR, User.ROLE_ADMIN, User.ROLE_AUDITOR])
def view_evaluation(evaluation_id):
    """View evaluation details"""
    evaluation = Evaluation.query.get_or_404(evaluation_id)
    
    # Check permissions
    if current_user.role == User.ROLE_EVALUATOR:
        if evaluation.evaluator_id != current_user.id:
            flash('Access denied', 'error')
            return redirect(url_for('evaluation.dashboard'))
    
    return render_template('evaluation/view.html', evaluation=evaluation)

@bp.route('/lock/<int:evaluation_id>', methods=['POST'])
@login_required
@role_required(User.ROLE_EVALUATOR)
def lock_evaluation(evaluation_id):
    """Lock an evaluation (make it final)"""
    evaluation = Evaluation.query.get_or_404(evaluation_id)
    
    # Verify ownership
    if evaluation.evaluator_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('evaluation.dashboard'))
    
    try:
        EvaluationService.lock_evaluation(evaluation_id, current_user.id)
        flash('Evaluation locked successfully! It can no longer be modified.', 'success')
        return redirect(url_for('evaluation.view_evaluation', evaluation_id=evaluation_id))
    except Exception as e:
        flash(f'Failed to lock evaluation: {str(e)}', 'error')
        return redirect(url_for('evaluation.view_evaluation', evaluation_id=evaluation_id))

@bp.route('/bid/<int:bid_id>/evaluations')
@login_required
@any_role([User.ROLE_EVALUATOR, User.ROLE_ADMIN, User.ROLE_AUDITOR, 
           User.ROLE_TECHNICAL_APPROVER, User.ROLE_FINANCIAL_APPROVER, User.ROLE_SECURITY_APPROVER])
def bid_evaluations(bid_id):
    """View all evaluations for a bid"""
    bid = Bid.query.get_or_404(bid_id)
    evaluations = Evaluation.query.filter_by(bid_id=bid_id).all()
    
    # Calculate average score
    avg_score = EvaluationService.get_average_score(bid_id) if evaluations else 0
    
    return render_template('evaluation/bid_evaluations.html', 
                         bid=bid, 
                         evaluations=evaluations,
                         avg_score=avg_score)

# API Endpoints
@bp.route('/api/evaluate', methods=['POST'])
@login_required
@role_required(User.ROLE_EVALUATOR)
def api_evaluate():
    """API endpoint to create/update evaluation"""
    data = request.get_json()
    
    try:
        bid_id = data.get('bid_id')
        score = data.get('score')
        comments = data.get('comments', '')
        criteria = data.get('criteria', {})
        
        # Check if already evaluated
        existing_eval = Evaluation.query.filter_by(
            bid_id=bid_id,
            evaluator_id=current_user.id
        ).first()
        
        if existing_eval:
            evaluation = EvaluationService.update_evaluation(
                evaluation_id=existing_eval.id,
                user_id=current_user.id,
                score=score,
                comments=comments,
                criteria=criteria
            )
        else:
            evaluation = EvaluationService.create_evaluation(
                bid_id=bid_id,
                evaluator_id=current_user.id,
                score=score,
                comments=comments,
                criteria=criteria
            )
        
        return jsonify({
            'success': True,
            'evaluation_id': evaluation.id,
            'message': 'Evaluation submitted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
