"""
Decorators for role-based access control and audit logging
"""

from functools import wraps
from flask import abort
from flask_login import current_user

def login_required_role(*roles):
    """
    Decorator to require login and specific role(s)
    
    Usage:
        @login_required_role('VENDOR', 'ADMIN')
        def my_view():
            pass
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401, description="Authentication required")
            
            if roles and current_user.role not in roles:
                abort(403, description=f"Access denied. Required role: {', '.join(roles)}")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def role_required(role):
    """
    Decorator to require a specific role
    
    Usage:
        @role_required('ADMIN')
        def admin_only():
            pass
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401, description="Authentication required")
            
            if current_user.role != role:
                abort(403, description=f"Access denied. Required role: {role}")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def any_role(*roles):
    """
    Decorator to require any of the specified roles
    
    Usage:
        @any_role('VENDOR', 'EVALUATOR', 'ADMIN')
        OR
        @any_role(['VENDOR', 'EVALUATOR', 'ADMIN'])
        def multi_role_view():
            pass
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401, description="Authentication required")
            
            # Handle both list and individual arguments
            allowed_roles = roles[0] if len(roles) == 1 and isinstance(roles[0], (list, tuple)) else roles
            
            if current_user.role not in allowed_roles:
                abort(403, description=f"Access denied. Required one of: {', '.join(allowed_roles)}")
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
