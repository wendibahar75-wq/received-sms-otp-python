"""Routes blueprint."""
from flask import Blueprint

# Create blueprints
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
otp_bp = Blueprint('otp', __name__, url_prefix='/api/otp')
user_bp = Blueprint('user', __name__, url_prefix='/api/user')
log_bp = Blueprint('log', __name__, url_prefix='/api/logs')

# Import route modules
from app.routes import auth, otp, user, log as log_routes
