from app.utils.db import get_db
from app.models.audit_model import audit_schema

def log_action(user_id, username, role, action, details=""):
    db = get_db()
    log_data = audit_schema({
        "user_id": user_id,
        "username": username,
        "role": role,
        "action": action,
        "details": details
    })
    db.audit_logs.insert_one(log_data)
