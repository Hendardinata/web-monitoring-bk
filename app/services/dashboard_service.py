from app.utils.db import get_db


def get_summary():
    db = get_db()

    total_students = db.students.count_documents({})
    total_cases = db.cases.count_documents({})
    high_risk = db.students.count_documents({"risk_level": "Risiko Tinggi"})

    return {
        "total_students": total_students,
        "total_cases": total_cases,
        "high_risk_students": high_risk
    }


def get_category_distribution():
    db = get_db()

    pipeline = [
        {"$match": {"category_id": {"$ne": None}}},
        {
            "$group": {
                "_id": "$category_id",
                "count": {"$sum": 1}
            }
        }
    ]

    return list(db.cases.aggregate(pipeline))


def get_top_students():
    db = get_db()

    students = list(
        db.students.find().sort("total_points", -1).limit(5)
    )

    for s in students:
        s["_id"] = str(s["_id"])

    return students