"""User service."""
from app.models import User, ActivityLog
from app import db
from app.utils.validators import validate_email, validate_phone_number, validate_password
from flask import request

class UserService:
    """User service for business logic."""
    
    @staticmethod
    def create_user(username, email, phone_number, password):
        """Create new user."""
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            return None, 'Username already exists'
        
        if User.query.filter_by(email=email).first():
            return None, 'Email already exists'
        
        if User.query.filter_by(phone_number=phone_number).first():
            return None, 'Phone number already exists'
        
        try:
            user = User(
                username=username,
                email=email,
                phone_number=phone_number
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            # Log activity
            LogService.log_activity(user.id, 'REGISTRATION', 'User registered', 'success')
            
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def authenticate_user(username_or_email, password):
        """Authenticate user with username/email and password."""
        user = User.query.filter(
            (User.username == username_or_email) | (User.email == username_or_email)
        ).first()
        
        if not user or not user.check_password(password):
            return None, 'Invalid credentials'
        
        if not user.is_active:
            return None, 'User account is inactive'
        
        # Log activity
        LogService.log_activity(user.id, 'LOGIN_ATTEMPT', 'Login attempted', 'success')
        
        return user, None
    
    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID."""
        return User.query.get(user_id)
    
    @staticmethod
    def update_user(user_id, **kwargs):
        """Update user information."""
        user = User.query.get(user_id)
        
        if not user:
            return None, 'User not found'
        
        try:
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            db.session.commit()
            LogService.log_activity(user_id, 'PROFILE_UPDATE', 'Profile updated', 'success')
            
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def verify_user(user_id):
        """Mark user as verified."""
        user = User.query.get(user_id)
        
        if not user:
            return None, 'User not found'
        
        user.is_verified = True
        
        try:
            db.session.commit()
            LogService.log_activity(user_id, 'EMAIL_VERIFIED', 'Email verified', 'success')
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

class LogService:
    """Log service for activity logging."""
    
    @staticmethod
    def log_activity(user_id, action, description=None, status='success'):
        """Log user activity."""
        try:
            log = ActivityLog.create_log(
                user_id=user_id,
                action=action,
                description=description,
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent'),
                status=status
            )
            db.session.add(log)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
