"""Activity log routes."""
from flask import request, jsonify
from functools import wraps
from app.routes import log_bp
from app.utils.security import verify_jwt_token
from app.models import User, ActivityLog
from app import db

def token_required(f):
    """Decorator to require JWT token."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'error': 'Missing authentication token'}), 401
        
        user_id = verify_jwt_token(token)
        if not user_id:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return f(user, *args, **kwargs)
    
    return decorated_function

@log_bp.route('', methods=['GET'])
@token_required
def get_logs(user):
    """Get user activity logs."""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    logs = ActivityLog.query.filter_by(user_id=user.id).order_by(
        ActivityLog.created_at.desc()
    ).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'total': logs.total,
        'pages': logs.pages,
        'current_page': page,
        'logs': [log.to_dict() for log in logs.items]
    }), 200

@log_bp.route('/my-activity', methods=['GET'])
@token_required
def get_my_activity(user):
    """Get current user activity logs."""
    action = request.args.get('action')
    status = request.args.get('status')
    
    query = ActivityLog.query.filter_by(user_id=user.id)
    
    if action:
        query = query.filter_by(action=action)
    if status:
        query = query.filter_by(status=status)
    
    logs = query.order_by(ActivityLog.created_at.desc()).limit(50).all()
    
    return jsonify({
        'count': len(logs),
        'logs': [log.to_dict() for log in logs]
    }), 200
