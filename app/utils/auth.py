from functools import wraps
from flask import jsonify, redirect, url_for, request
from flask_login import current_user
from app.utils.db import get_db

def permission_required(permission_name):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                if request.is_json:
                    return jsonify({"error": "Unauthorized"}), 401
                return redirect(url_for('auth.login'))
                
            if not hasattr(current_user, 'role') or not current_user.role:
                if request.is_json:
                    return jsonify({"error": "Unauthorized"}), 403
                return redirect(url_for('dashboard.index'))
                
            db = get_db()
            perm_doc = db.permissions.find_one({"role": current_user.role})
            
            if not perm_doc or 'menus' not in perm_doc:
                if request.is_json:
                    return jsonify({"error": "Unauthorized"}), 403
                return redirect(url_for('dashboard.index'))
                
            if permission_name not in perm_doc['menus']:
                if request.is_json:
                    return jsonify({"error": f"Requires {permission_name} permission"}), 403
                return redirect(url_for('dashboard.index'))
                
            return f(*args, **kwargs)
        return decorated
    return decorator
