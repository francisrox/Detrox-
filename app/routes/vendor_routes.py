"""
Vendor Routes - Vendor management endpoints
"""

from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from app.services.vendor_service import VendorService
from app.models.vendor import Vendor
from app.models.user import User
from app.utils.decorators import role_required

bp = Blueprint('vendor', __name__, url_prefix='/vendor')

@bp.route('/dashboard')
@login_required
@role_required(User.ROLE_VENDOR)
def dashboard():
    """Vendor dashboard"""
    vendor = Vendor.query.filter_by(user_id=current_user.id).first()
    return render_template('vendor/dashboard.html', vendor=vendor)

@bp.route('/register', methods=['GET', 'POST'])
@login_required
@role_required(User.ROLE_VENDOR)
def register_vendor():
    """Register vendor company"""
    if request.method == 'GET':
        return render_template('vendor/register.html')
    
    try:
        data = request.form
        vendor = VendorService.register_vendor(
            user_id=current_user.id,
            company_name=data.get('company_name'),
            registration_number=data.get('registration_number'),
            address=data.get('address'),
            contact_person=data.get('contact_person'),
            phone=data.get('phone'),
            email=data.get('email')
        )
        
        flash('Vendor registration successful!', 'success')
        return redirect(url_for('vendor.dashboard'))
        
    except Exception as e:
        flash(f'Registration failed: {str(e)}', 'error')
        return render_template('vendor/register.html')

@bp.route('/api/register', methods=['POST'])
@login_required
@role_required(User.ROLE_VENDOR)
def api_register_vendor():
    """API endpoint for vendor registration"""
    try:
        data = request.get_json()
        vendor = VendorService.register_vendor(
            user_id=current_user.id,
            company_name=data.get('company_name'),
            registration_number=data.get('registration_number'),
            address=data.get('address'),
            contact_person=data.get('contact_person'),
            phone=data.get('phone'),
            email=data.get('email')
        )
        
        return jsonify({
            'success': True,
            'vendor': {
                'id': vendor.id,
                'company_name': vendor.company_name,
                'verification_status': vendor.verification_status
            }
        }), 201
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400
