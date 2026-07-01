from app.utils.db import get_db
from datetime import datetime
from bson import ObjectId
from flask_login import current_user

def log_action(user_id, action, target_type, target_id, details=None):
    db = get_db()
    
    # Ensure user_id and target_id are safely handled
    user_id_str = str(user_id) if user_id else None
    target_id_str = str(target_id) if target_id else None

    # Get username and role from current_user if available
    username = getattr(current_user, 'username', 'System') if current_user else 'System'
    role = getattr(current_user, 'role', 'system') if current_user else 'system'

    db.audit_logs.insert_one({
        "user_id": user_id_str,
        "username": username,
        "role": role,
        "action": action,           # e.g., "create", "update", "delete", "approve"
        "target_type": target_type,  # e.g., "student", "case", "counseling"
        "target_id": target_id_str,
        "details": details,
        "timestamp": datetime.utcnow()
    })
