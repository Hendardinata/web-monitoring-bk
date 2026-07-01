from datetime import datetime

def notification_schema(data):
    return {
        "user_id": data.get("user_id"), # None if global
        "title": data.get("title"),
        "message": data.get("message"),
        "type": data.get("type", "info"), # info, warning, success, danger
        "is_read": False,
        "timestamp": datetime.utcnow()
    }
