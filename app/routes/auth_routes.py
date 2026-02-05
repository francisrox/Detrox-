"""
Authentication Routes - User registration and login endpoints
"""

from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user, login_required
from app.services.auth_service import AuthService
from app.models.user import User

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'GET':
        return render_template('auth/register.html', roles=User.ROLES)
    
    try:
        data = request.form
        user = AuthService.register_user(
            username=data.get('username'),
            email=data.get('email'),
            password=data.get('password'),
            role=data.get('role')
        )
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
        
    except ValueError as e:
        flash(str(e), 'error')
        return render_template('auth/register.html', roles=User.ROLES)
    except Exception as e:
        flash(f'Registration failed: {str(e)}', 'error')
        return render_template('auth/register.html', roles=User.ROLES)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard'))
    
    if request.method == 'GET':
        return render_template('auth/login.html')
    
    try:
        data = request.form
        user = AuthService.login(
            username=data.get('username'),
            password=data.get('password'),
            remember=data.get('remember', False)
        )
        
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(url_for('auth.dashboard'))
        
    except ValueError as e:
        flash(str(e), 'error')
        return render_template('auth/login.html')
    except Exception as e:
        flash(f'Login failed: {str(e)}', 'error')
        return render_template('auth/login.html')

@bp.route('/logout')
@login_required
def logout():
    """User logout"""
    AuthService.logout()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))

@bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - redirects based on role"""
    role_dashboards = {
        User.ROLE_VENDOR: 'vendor.dashboard',
        User.ROLE_EVALUATOR: 'evaluation.dashboard',
        User.ROLE_TECHNICAL_APPROVER: 'approval.dashboard',
        User.ROLE_FINANCIAL_APPROVER: 'approval.dashboard',
        User.ROLE_SECURITY_APPROVER: 'approval.dashboard',
        User.ROLE_AUDITOR: 'auditor.dashboard',
        User.ROLE_ADMIN: 'admin.dashboard'
    }
    
    dashboard_route = role_dashboards.get(current_user.role)
    if dashboard_route:
        return redirect(url_for(dashboard_route))
    
    return render_template('auth/dashboard.html', user=current_user)

@bp.route('/profile')
@login_required
def profile():
    """User profile"""
    return render_template('auth/profile.html', user=current_user)

# API endpoints for AJAX/JSON requests
@bp.route('/api/register', methods=['POST'])
def api_register():
    """API endpoint for user registration"""
    try:
        data = request.get_json()
        user = AuthService.register_user(
            username=data.get('username'),
            email=data.get('email'),
            password=data.get('password'),
            role=data.get('role')
        )
        
        return jsonify({
            'success': True,
            'message': 'Registration successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role
            }
        }), 201
        
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/login', methods=['POST'])
def api_login():
    """API endpoint for user login"""
    try:
        data = request.get_json()
        user = AuthService.login(
            username=data.get('username'),
            password=data.get('password'),
            remember=data.get('remember', False)
        )
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role
            }
        }), 200
        
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 401
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/logout', methods=['POST'])
@login_required
def api_logout():
    """API endpoint for user logout"""
    AuthService.logout()
    return jsonify({'success': True, 'message': 'Logout successful'}), 200
