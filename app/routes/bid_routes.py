"""
Bid Routes - Bid submission and management endpoints
"""

from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
from app.services.bid_service import BidService
from app.models.bid import Bid
from app.models.vendor import Vendor
from app.models.user import User
from app.utils.decorators import role_required, any_role
from app.utils.security import allowed_file, validate_file_size
import os

bp = Blueprint('bid', __name__, url_prefix='/bid')

@bp.route('/list')
@login_required
def list_bids():
    """List all bids (filtered by role)"""
    if current_user.role == User.ROLE_VENDOR:
        # Vendors see only their bids
        vendor = Vendor.query.filter_by(user_id=current_user.id).first()
        if vendor:
            bids = Bid.query.filter_by(vendor_id=vendor.id).order_by(Bid.created_at.desc()).all()
        else:
            bids = []
    else:
        # Others see all bids
        bids = Bid.query.order_by(Bid.created_at.desc()).all()
    
    return render_template('bid/list.html', bids=bids)

@bp.route('/create', methods=['GET', 'POST'])
@login_required
@role_required(User.ROLE_VENDOR)
def create_bid():
    """Create a new bid"""
    vendor = Vendor.query.filter_by(user_id=current_user.id).first()
    
    if not vendor:
        flash('Please register as a vendor first', 'error')
        return redirect(url_for('vendor.register_vendor'))
    
    if vendor.verification_status != Vendor.STATUS_VERIFIED:
        flash('Your vendor account must be verified before submitting bids', 'warning')
        return redirect(url_for('vendor.dashboard'))
    
    if request.method == 'GET':
        return render_template('bid/create.html')
    
    try:
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        
        # Handle file upload
        document_file = request.files.get('document')
        
        if document_file and document_file.filename:
            if not allowed_file(document_file.filename):
                flash('Invalid file type. Allowed: PDF, DOCX, DOC, TXT, PNG, JPG, JPEG', 'error')
                return render_template('bid/create.html')
            
            if not validate_file_size(document_file):
                flash('File size exceeds 10MB limit', 'error')
                return render_template('bid/create.html')
        
        # Create bid
        bid = BidService.create_bid(
            vendor_id=vendor.id,
            title=title,
            description=description,
            price=price,
            document_file=document_file if document_file and document_file.filename else None,
            upload_folder='uploads'
        )
        
        flash(f'Bid "{title}" created successfully!', 'success')
        return redirect(url_for('bid.view_bid', bid_id=bid.id))
        
    except Exception as e:
        flash(f'Failed to create bid: {str(e)}', 'error')
        return render_template('bid/create.html')

@bp.route('/view/<int:bid_id>')
@login_required
def view_bid(bid_id):
    """View bid details"""
    bid = Bid.query.get_or_404(bid_id)
    
    # Check permissions - vendors can only see their own bids
    if current_user.role == User.ROLE_VENDOR:
        vendor = Vendor.query.filter_by(user_id=current_user.id).first()
        if not vendor or bid.vendor_id != vendor.id:
            flash('Access denied', 'error')
            return redirect(url_for('bid.list_bids'))
    # Auditors, evaluators, approvers, and admins can see all bids
    
    # Get bid versions
    versions = BidService.get_bid_versions(bid_id)
    
    # Get evaluations if any
    from app.models.evaluation import Evaluation
    evaluations = Evaluation.query.filter_by(bid_id=bid_id).all()
    
    # Get approvals if any
    from app.models.approval import Approval
    approvals = Approval.query.filter_by(bid_id=bid_id).order_by(Approval.approved_at).all()
    
    return render_template('bid/view.html', 
                         bid=bid, 
                         versions=versions,
                         evaluations=evaluations,
                         approvals=approvals)

@bp.route('/submit/<int:bid_id>', methods=['POST'])
@login_required
@role_required(User.ROLE_VENDOR)
def submit_bid(bid_id):
    """Submit a draft bid"""
    try:
        vendor = Vendor.query.filter_by(user_id=current_user.id).first()
        bid = Bid.query.get_or_404(bid_id)
        
        # Verify ownership
        if bid.vendor_id != vendor.id:
            flash('Access denied', 'error')
            return redirect(url_for('bid.list_bids'))
        
        # Submit bid
        BidService.submit_bid(bid_id, current_user.id)
        
        flash(f'Bid "{bid.title}" submitted successfully!', 'success')
        return redirect(url_for('bid.view_bid', bid_id=bid_id))
        
    except Exception as e:
        flash(f'Failed to submit bid: {str(e)}', 'error')
        return redirect(url_for('bid.view_bid', bid_id=bid_id))

@bp.route('/update/<int:bid_id>', methods=['GET', 'POST'])
@login_required
@role_required(User.ROLE_VENDOR)
def update_bid(bid_id):
    """Update a bid (creates new version)"""
    vendor = Vendor.query.filter_by(user_id=current_user.id).first()
    bid = Bid.query.get_or_404(bid_id)
    
    # Verify ownership
    if bid.vendor_id != vendor.id:
        flash('Access denied', 'error')
        return redirect(url_for('bid.list_bids'))
    
    if request.method == 'GET':
        return render_template('bid/update.html', bid=bid)
    
    try:
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        price = float(request.form.get('price')) if request.form.get('price') else None
        
        # Handle file upload
        document_file = request.files.get('document')
        
        if document_file and document_file.filename:
            if not allowed_file(document_file.filename):
                flash('Invalid file type', 'error')
                return render_template('bid/update.html', bid=bid)
            
            if not validate_file_size(document_file):
                flash('File size exceeds 10MB limit', 'error')
                return render_template('bid/update.html', bid=bid)
        
        # Update bid (creates new version)
        new_bid = BidService.update_bid(
            bid_id=bid_id,
            user_id=current_user.id,
            title=title,
            description=description,
            price=price,
            document_file=document_file if document_file and document_file.filename else None,
            upload_folder='uploads'
        )
        
        flash(f'Bid updated! New version {new_bid.version} created.', 'success')
        return redirect(url_for('bid.view_bid', bid_id=new_bid.id))
        
    except Exception as e:
        flash(f'Failed to update bid: {str(e)}', 'error')
        return render_template('bid/update.html', bid=bid)

# API Endpoints
@bp.route('/api/list', methods=['GET'])
@login_required
def api_list_bids():
    """API endpoint to list bids"""
    if current_user.role == User.ROLE_VENDOR:
        vendor = Vendor.query.filter_by(user_id=current_user.id).first()
        if vendor:
            bids = Bid.query.filter_by(vendor_id=vendor.id).all()
        else:
            bids = []
    else:
        bids = Bid.query.all()
    
    return jsonify({
        'success': True,
        'bids': [{
            'id': bid.id,
            'title': bid.title,
            'price': bid.price,
            'status': bid.status,
            'version': bid.version,
            'created_at': bid.created_at.isoformat()
        } for bid in bids]
    }), 200
