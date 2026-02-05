"""
Authentication Service - User registration, login, and session management
"""

from app import db, login_manager
from app.models.user import User
from app.services.blockchain_service import BlockchainService
from flask_login import login_user, logout_user
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login"""
    return User.query.get(int(user_id))

class AuthService:
    """Service for authentication and authorization"""
    
    @staticmethod
    def register_user(username, email, password, role):
        """
        Register a new user
        
        Args:
            username: Unique username
            email: User email
            password: Plain text password (will be hashed)
            role: User role
        
        Returns:
            User: The created user object
        
        Raises:
            ValueError: If username/email already exists or invalid role
        """
        # Validate role
        if role not in User.ROLES:
            raise ValueError(f"Invalid role. Must be one of: {', '.join(User.ROLES)}")
        
        # Check if username exists
        if User.query.filter_by(username=username).first():
            raise ValueError("Username already exists")
        
        # Check if email exists
        if User.query.filter_by(email=email).first():
            raise ValueError("Email already exists")
        
        try:
            # Create user
            user = User(
                username=username,
                email=email,
                role=role,
                is_active=True
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.flush()  # Get user ID before commit
            
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user.id,
                action_type=BlockchainLog.ACTION_CREATE,
                entity_type=BlockchainLog.ENTITY_USER,
                entity_id=user.id,
                data_snapshot={
                    'username': username,
                    'email': email,
                    'role': role,
                    'created_at': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
            return user
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to register user: {str(e)}")
    
    @staticmethod
    def login(username, password, remember=False):
        """
        Authenticate user and create session
        
        Args:
            username: Username or email
            password: Plain text password
            remember: Whether to remember the user
        
        Returns:
            User: The authenticated user object
        
        Raises:
            ValueError: If authentication fails
        """
        # Find user by username or email
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            raise ValueError("Invalid username or password")
        
        if not user.check_password(password):
            raise ValueError("Invalid username or password")
        
        if not user.is_active:
            raise ValueError("Account is inactive")
        
        # Log user in
        login_user(user, remember=remember)
        
        # Log to blockchain
        try:
            BlockchainService.create_block(
                user_id=user.id,
                action_type=BlockchainLog.ACTION_LOGIN,
                entity_type=BlockchainLog.ENTITY_USER,
                entity_id=user.id,
                data_snapshot={
                    'username': user.username,
                    'role': user.role,
                    'login_time': datetime.utcnow().isoformat()
                }
            )
            db.session.commit()
        except:
            # Don't fail login if blockchain logging fails
            pass
        
        return user
    
    @staticmethod
    def logout():
        """Logout current user"""
        logout_user()
    
    @staticmethod
    def change_password(user, old_password, new_password):
        """
        Change user password
        
        Args:
            user: User object
            old_password: Current password
            new_password: New password
        
        Raises:
            ValueError: If old password is incorrect
        """
        if not user.check_password(old_password):
            raise ValueError("Current password is incorrect")
        
        user.set_password(new_password)
        
        try:
            # Log to blockchain
            BlockchainService.create_block(
                user_id=user.id,
                action_type=BlockchainLog.ACTION_UPDATE,
                entity_type=BlockchainLog.ENTITY_USER,
                entity_id=user.id,
                data_snapshot={
                    'action': 'password_changed',
                    'timestamp': datetime.utcnow().isoformat()
                }
            )
            
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Failed to change password: {str(e)}")

# Import BlockchainLog for type hints
from app.models.blockchain_log import BlockchainLog
