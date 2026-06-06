"""OTP service."""
from app.models import OTP, User
from app import db
from app.services.sms_service import SMSService
from app.services.user_service import LogService
from app.utils.security import generate_jwt_token
from datetime import datetime, timedelta
from app.config import Config

class OTPService:
    """OTP service for business logic."""
    
    @staticmethod
    def send_otp(user_id, phone_number):
        """Send OTP to user."""
        try:
            # Create OTP
            otp = OTP.create_otp(user_id)
            db.session.add(otp)
            db.session.commit()
            
            # Send via SMS
            sms_sent = SMSService.send_sms(
                phone_number,
                f'Your OTP code is: {otp.code}. Valid for {Config.OTP_EXPIRATION_MINUTES} minutes.'
            )
            
            # Log activity
            LogService.log_activity(
                user_id,
                'OTP_SENT',
                f'OTP sent to {phone_number}',
                'success' if sms_sent else 'failure'
            )
            
            return otp, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def verify_otp(user_id, code):
        """Verify OTP code."""
        try:
            # Get user
            user = User.query.get(user_id)
            if not user:
                return None, None, 'User not found'
            
            # Get latest OTP
            otp = OTP.query.filter_by(user_id=user_id).order_by(
                OTP.created_at.desc()
            ).first()
            
            if not otp:
                LogService.log_activity(user_id, 'OTP_VERIFY_FAILED', 'No OTP found', 'failure')
                return None, None, 'No OTP found'
            
            # Verify OTP
            is_valid, message = otp.verify(code)
            
            if not is_valid:
                db.session.commit()
                LogService.log_activity(user_id, 'OTP_VERIFY_FAILED', message, 'failure')
                return None, None, message
            
            # Mark user as verified
            user.is_verified = True
            db.session.commit()
            
            # Generate JWT token
            token = generate_jwt_token(user_id)
            
            # Log activity
            LogService.log_activity(user_id, 'OTP_VERIFIED', 'OTP verified successfully', 'success')
            
            return user, token, None
        except Exception as e:
            db.session.rollback()
            return None, None, str(e)
    
    @staticmethod
    def can_resend(last_otp):
        """Check if user can resend OTP."""
        if not last_otp:
            return True
        
        cooldown_seconds = Config.OTP_RESEND_COOLDOWN_SECONDS
        time_since_last = (datetime.utcnow() - last_otp.created_at).total_seconds()
        
        return time_since_last >= cooldown_seconds
