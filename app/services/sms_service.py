"""SMS service."""
import os
from app.config import Config

class SMSService:
    """SMS service for sending SMS messages."""
    
    @staticmethod
    def send_sms(phone_number, message):
        """Send SMS message."""
        # In development/testing, just print to console
        if os.environ.get('FLASK_ENV') == 'development':
            print(f"\n[SMS] To: {phone_number}\nMessage: {message}\n")
            return True
        
        # Try Twilio if enabled
        if Config.TWILIO_ENABLED:
            return SMSService._send_via_twilio(phone_number, message)
        
        # Try Firebase if enabled
        if Config.FIREBASE_ENABLED:
            return SMSService._send_via_firebase(phone_number, message)
        
        # Default: local testing
        print(f"\n[SMS] To: {phone_number}\nMessage: {message}\n")
        return True
    
    @staticmethod
    def _send_via_twilio(phone_number, message):
        """Send SMS via Twilio."""
        try:
            from twilio.rest import Client
            
            client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
            message_obj = client.messages.create(
                body=message,
                from_=Config.TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            
            return message_obj.sid is not None
        except Exception as e:
            print(f"Twilio error: {str(e)}")
            return False
    
    @staticmethod
    def _send_via_firebase(phone_number, message):
        """Send SMS via Firebase Cloud Messaging."""
        try:
            import firebase_admin
            from firebase_admin import messaging
            
            # Note: Firebase FCM requires device tokens, not phone numbers
            # This is a placeholder for actual implementation
            print(f"Firebase: {message}")
            return True
        except Exception as e:
            print(f"Firebase error: {str(e)}")
            return False
