from app.utils.db import get_db
from app.models.notification_model import notification_schema

def create_notification(title, message, notif_type="info", user_id=None):
    db = get_db()
    notif_data = notification_schema({
        "title": title,
        "message": message,
        "type": notif_type,
        "user_id": user_id
    })
    db.notifications.insert_one(notif_data)
