"""Validation utilities."""
import re
from app.config import Config

def validate_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone_number(phone_number):
    """Validate phone number format."""
    # Accept phone numbers with + prefix and digits
    pattern = r'^\+?[1-9]\d{1,14}$'
    return re.match(pattern, phone_number) is not None

def validate_password(password):
    """Validate password strength."""
    if len(password) < Config.PASSWORD_MIN_LENGTH:
        return False
    
    if Config.PASSWORD_REQUIRE_UPPERCASE and not re.search(r'[A-Z]', password):
        return False
    
    if Config.PASSWORD_REQUIRE_NUMBERS and not re.search(r'\d', password):
        return False
    
    if Config.PASSWORD_REQUIRE_SPECIAL_CHARS and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    
    return True
