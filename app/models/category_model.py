from datetime import datetime

def category_schema(name, points):
    return {
        "name": name,
        "points": int(points),
        "created_at": datetime.utcnow()
    }


def pending_category_schema(name, points):
    return {
        "name": name,
        "points": int(points),
        "status": "pending",
        "created_at": datetime.utcnow()
    }