from app.utils.db import get_db
from datetime import datetime
from bson import ObjectId

def log_action(user_id, action, target_type, target_id, details=None):
    db = get_db()
    
    # Ensure user_id and target_id are safely handled
    user_id_str = str(user_id) if user_id else None
    target_id_str = str(target_id) if target_id else None

    db.audit_logs.insert_one({
        "user_id": user_id_str,
        "action": action,           # e.g., "create", "update", "delete", "approve"
        "target_type": target_type,  # e.g., "student", "case", "counseling"
        "target_id": target_id_str,
        "details": details,
        "timestamp": datetime.utcnow()
    })
