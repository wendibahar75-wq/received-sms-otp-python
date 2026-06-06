"""Application entry point."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app import create_app, db
from app.models import User, OTP, ActivityLog

app = create_app(os.environ.get('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    """Create shell context for Flask CLI."""
    return {
        'db': db,
        'User': User,
        'OTP': OTP,
        'ActivityLog': ActivityLog
    }

@app.before_request
def before_request():
    """Before request hook."""
    from flask import g
    g.start_time = __import__('time').time()

@app.after_request
def after_request(response):
    """After request hook."""
    from flask import g, request
    import time
    
    elapsed = time.time() - g.start_time
    app.logger.info(f'{request.method} {request.path} - {response.status_code} ({elapsed:.2f}s)')
    
    return response

@app.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    return {'error': 'Bad request', 'message': str(error)}, 400

@app.errorhandler(404)
def not_found(error):
    """Handle not found errors."""
    return {'error': 'Not found', 'message': 'Resource not found'}, 404

@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors."""
    db.session.rollback()
    return {'error': 'Internal server error', 'message': 'An error occurred'}, 500

if __name__ == '__main__':
    app.run(debug=True)
