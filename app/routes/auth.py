"""Authentication routes."""
from flask import request, jsonify
from app.routes import auth_bp
from app.services.user_service import UserService
from app.services.otp_service import OTPService
from app.utils.validators import validate_email, validate_phone_number, validate_password
from app.utils.security import generate_jwt_token
from app import limiter

@auth_bp.route('/register', methods=['POST'])
@limiter.limit('5 per hour')
def register():
    """Register new user."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Missing request body'}), 400
    
    # Validate input
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    phone_number = data.get('phone_number', '').strip()
    password = data.get('password', '')
    
    if not all([username, email, phone_number, password]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    if not validate_phone_number(phone_number):
        return jsonify({'error': 'Invalid phone number format'}), 400
    
    if not validate_password(password):
        return jsonify({'error': 'Password does not meet requirements'}), 400
    
    # Create user
    user, error = UserService.create_user(username, email, phone_number, password)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
@limiter.limit('10 per hour')
def login():
    """Login user and send OTP."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Missing request body'}), 400
    
    username_or_email = data.get('username_or_email', '').strip()
    password = data.get('password', '')
    
    if not username_or_email or not password:
        return jsonify({'error': 'Missing username/email or password'}), 400
    
    # Authenticate user
    user, error = UserService.authenticate_user(username_or_email, password)
    
    if error:
        return jsonify({'error': error}), 401
    
    # Generate and send OTP
    otp, error = OTPService.send_otp(user.id, user.phone_number)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'OTP sent successfully',
        'user_id': user.id,
        'phone_number': f"***{user.phone_number[-4:]}"
    }), 200

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user."""
    return jsonify({'message': 'Logged out successfully'}), 200
