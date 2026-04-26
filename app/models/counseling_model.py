from datetime import datetime
from bson import ObjectId

def counseling_schema(data):
    return {
        "student_id": ObjectId(data["student_id"]),
        "case_id": ObjectId(data["case_id"]) if data.get("case_id") else None,
        "type": data.get("type", "general"),
        "points": int(data.get("points", 0)),
        "date": datetime.utcnow(),
        "deadline": datetime.fromisoformat(data["deadline"]) if data.get("deadline") else None,
        "notes": data.get("notes"),
        "follow_up": data.get("follow_up"),
        "status": "ongoing"
    }