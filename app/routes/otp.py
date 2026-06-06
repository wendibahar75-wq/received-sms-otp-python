"""OTP routes."""
from flask import request, jsonify
from app.routes import otp_bp
from app.services.otp_service import OTPService
from app.utils.security import generate_jwt_token
from app import limiter, db
from app.models import User, OTP

@otp_bp.route('/send', methods=['POST'])
@limiter.limit('5 per hour')
def send_otp():
    """Send OTP to user."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Missing request body'}), 400
    
    phone_number = data.get('phone_number', '').strip()
    
    if not phone_number:
        return jsonify({'error': 'Missing phone_number'}), 400
    
    # Find user by phone number
    user = User.query.filter_by(phone_number=phone_number).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Send OTP
    otp, error = OTPService.send_otp(user.id, phone_number)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'OTP sent successfully',
        'user_id': user.id,
        'phone_number': f"***{phone_number[-4:]}"
    }), 200

@otp_bp.route('/verify', methods=['POST'])
@limiter.limit('10 per hour')
def verify_otp():
    """Verify OTP code."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Missing request body'}), 400
    
    user_id = data.get('user_id')
    code = data.get('code', '').strip()
    
    if not user_id or not code:
        return jsonify({'error': 'Missing user_id or code'}), 400
    
    # Verify OTP
    user, token, error = OTPService.verify_otp(user_id, code)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'OTP verified successfully',
        'token': token,
        'user': user.to_dict()
    }), 200

@otp_bp.route('/resend', methods=['POST'])
@limiter.limit('3 per hour')
def resend_otp():
    """Resend OTP to user."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'Missing request body'}), 400
    
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({'error': 'Missing user_id'}), 400
    
    # Find user
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Check cooldown
    last_otp = OTP.query.filter_by(user_id=user_id).order_by(OTP.created_at.desc()).first()
    
    if last_otp and not OTPService.can_resend(last_otp):
        return jsonify({'error': 'Please wait before requesting new OTP'}), 429
    
    # Send OTP
    otp, error = OTPService.send_otp(user_id, user.phone_number)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({
        'message': 'OTP resent successfully',
        'phone_number': f"***{user.phone_number[-4:]}"
    }), 200
