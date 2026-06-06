"""OTP model."""
from app import db
from datetime import datetime, timedelta
import secrets
import string
from app.config import Config

class OTP(db.Model):
    """OTP model."""
    __tablename__ = 'otps'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    code = db.Column(db.String(10), nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    attempts = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    verified_at = db.Column(db.DateTime, nullable=True)
    
    @staticmethod
    def generate_code(length=None):
        """Generate random OTP code."""
        if length is None:
            length = Config.OTP_LENGTH
        return ''.join(secrets.choice(string.digits) for _ in range(length))
    
    @staticmethod
    def create_otp(user_id, expiration_minutes=None):
        """Create new OTP for user."""
        if expiration_minutes is None:
            expiration_minutes = Config.OTP_EXPIRATION_MINUTES
        
        otp = OTP(
            user_id=user_id,
            code=OTP.generate_code(),
            expires_at=datetime.utcnow() + timedelta(minutes=expiration_minutes)
        )
        return otp
    
    def is_expired(self):
        """Check if OTP is expired."""
        return datetime.utcnow() > self.expires_at
    
    def is_valid(self):
        """Check if OTP is valid."""
        return not self.is_used and not self.is_expired() and self.attempts < Config.OTP_MAX_ATTEMPTS
    
    def verify(self, code):
        """Verify OTP code."""
        self.attempts += 1
        
        if self.is_expired():
            return False, 'OTP has expired'
        
        if self.is_used:
            return False, 'OTP already used'
        
        if self.attempts > Config.OTP_MAX_ATTEMPTS:
            return False, 'Maximum attempts exceeded'
        
        if self.code != code:
            return False, 'Invalid OTP code'
        
        self.is_used = True
        self.verified_at = datetime.utcnow()
        return True, 'OTP verified successfully'
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'code': self.code,
            'is_used': self.is_used,
            'attempts': self.attempts,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat(),
            'verified_at': self.verified_at.isoformat() if self.verified_at else None
        }
    
    def __repr__(self):
        return f'<OTP {self.id} for User {self.user_id}>'
