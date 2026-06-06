"""Security utilities."""
import jwt
from datetime import datetime, timedelta
from flask import current_app
from app.config import Config

def generate_jwt_token(user_id, expires_in=None):
    """Generate JWT token."""
    if expires_in is None:
        expires_in = Config.JWT_ACCESS_TOKEN_EXPIRES
    
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + expires_in,
        'iat': datetime.utcnow()
    }
    
    return jwt.encode(
        payload,
        Config.JWT_SECRET_KEY,
        algorithm=Config.JWT_ALGORITHM
    )

def verify_jwt_token(token):
    """Verify JWT token and return user_id."""
    try:
        payload = jwt.decode(
            token,
            Config.JWT_SECRET_KEY,
            algorithms=[Config.JWT_ALGORITHM]
        )
        return payload.get('user_id')
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
