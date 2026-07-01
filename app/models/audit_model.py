from datetime import datetime

def audit_schema(data):
    return {
        "user_id": data.get("user_id"),
        "username": data.get("username"),
        "role": data.get("role"),
        "action": data.get("action"),
        "details": data.get("details", ""),
        "timestamp": datetime.utcnow()
    }
