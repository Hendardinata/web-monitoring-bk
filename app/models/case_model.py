from datetime import datetime
from bson import ObjectId

def case_schema(data):
    return {
        "student_id": ObjectId(data["student_id"]),
        "category_id": ObjectId(data["category_id"]) if data.get("category_id") else None,
        "custom_category": data.get("custom_category"),
        "description": data.get("description"),
        "points": int(data.get("points", 0)),
        "status": "open",
        "date": datetime.utcnow()
    }