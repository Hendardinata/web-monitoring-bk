from functools import wraps
from flask import jsonify
from flask_login import current_user

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(current_user, 'role') or current_user.role != 'admin':
            return jsonify({"error": "Unauthorized"}), 403
        return f(*args, **kwargs)
    return decorated

def role_required(roles):
    """
    roles: list of allowed roles. e.g. ['admin', 'kepala_sekolah']
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(current_user, 'role') or current_user.role not in roles:
                return jsonify({"error": "Unauthorized"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator

def guru_bk_or_admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(current_user, 'role') or current_user.role not in ['admin', 'guru_bk']:
            return jsonify({"error": "Unauthorized"}), 403
        return f(*args, **kwargs)
    return decorated
