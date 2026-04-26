from datetime import datetime

def category_schema(name):
    return {
        "name": name,
        "created_at": datetime.utcnow()
    }


def pending_category_schema(name):
    return {
        "name": name,
        "status": "pending",
        "created_at": datetime.utcnow()
    }