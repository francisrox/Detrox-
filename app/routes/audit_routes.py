"""
Audit Routes - Blockchain verification and audit trail
"""

from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required
from app.services.blockchain_service import BlockchainService
from app.models.user import User
from app.utils.decorators import any_role

bp = Blueprint('auditor', __name__, url_prefix='/audit')

@bp.route('/dashboard')
@login_required
@any_role(User.ROLE_AUDITOR, User.ROLE_ADMIN)
def dashboard():
    """Audit dashboard"""
    return render_template('auditor/dashboard.html')

@bp.route('/api/verify-chain', methods=['GET'])
@login_required
@any_role(User.ROLE_AUDITOR, User.ROLE_ADMIN)
def verify_chain():
    """Verify blockchain integrity"""
    result = BlockchainService.verify_chain()
    return jsonify(result), 200

@bp.route('/api/timeline', methods=['GET'])
@login_required
@any_role(User.ROLE_AUDITOR, User.ROLE_ADMIN)
def timeline():
    """Get activity timeline"""
    limit = request.args.get('limit', 100, type=int)
    logs = BlockchainService.get_timeline(limit=limit)
    
    return jsonify({
        'success': True,
        'logs': [{
            'block_index': log.block_index,
            'timestamp': log.timestamp.isoformat(),
            'user_id': log.user_id,
            'action_type': log.action_type,
            'entity_type': log.entity_type,
            'entity_id': log.entity_id,
            'current_hash': log.current_hash
        } for log in logs]
    }), 200

@bp.route('/api/entity/<entity_type>/<int:entity_id>', methods=['GET'])
@login_required
@any_role(User.ROLE_AUDITOR, User.ROLE_ADMIN)
def entity_history(entity_type, entity_id):
    """Get history for a specific entity"""
    logs = BlockchainService.get_entity_history(entity_type, entity_id)
    
    return jsonify({
        'success': True,
        'entity_type': entity_type,
        'entity_id': entity_id,
        'history': [{
            'block_index': log.block_index,
            'timestamp': log.timestamp.isoformat(),
            'action_type': log.action_type,
            'data_snapshot': log.data_snapshot
        } for log in logs]
    }), 200
