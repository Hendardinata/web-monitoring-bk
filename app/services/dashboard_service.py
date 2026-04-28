from app.utils.db import get_db
from collections import defaultdict
from datetime import datetime


# ======================
# SUMMARY (tetap)
# ======================
def get_summary():
    db = get_db()

    total_students = db.students.count_documents({})
    total_cases = db.cases.count_documents({})

    risk_pipeline = [
        {"$group": {"_id": "$risk_level", "count": {"$sum": 1}}}
    ]

    risk_data = list(db.students.aggregate(risk_pipeline))

    risk_map = {r["_id"]: r["count"] for r in risk_data}

    return {
        "total_students": total_students,
        "total_cases": total_cases,
        "risk_distribution": risk_map
    }


# ======================
# 1. CHART RISK DISTRIBUTION (PIE)
# ======================
def get_risk_distribution():
    db = get_db()

    pipeline = [
        {
            "$group": {
                "_id": "$risk_level",
                "count": {"$sum": 1}
            }
        }
    ]

    data = list(db.students.aggregate(pipeline))

    return {
        "labels": [d["_id"] or "Aman" for d in data],
        "values": [d["count"] for d in data]
    }


# ======================
# 2. CHART TREND CASES (LINE)
# ======================
def get_case_trend():
    db = get_db()

    pipeline = [
        {
            "$project": {
                "month": {"$dateToString": {"format": "%Y-%m", "date": "$created_at"}}
            }
        },
        {
            "$group": {
                "_id": "$month",
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]

    data = list(db.cases.aggregate(pipeline))

    return {
        "labels": [d["_id"] for d in data],
        "values": [d["count"] for d in data]
    }


# ======================
# 3. CHART CATEGORY DISTRIBUTION (BAR)
# ======================
def get_category_distribution():
    db = get_db()

    pipeline = [
        {
            "$group": {
                "_id": "$custom_category",
                "count": {"$sum": 1}
            }
        }
    ]

    data = list(db.cases.aggregate(pipeline))

    return {
        "labels": [d["_id"] or "Lainnya" for d in data],
        "values": [d["count"] for d in data]
    }


# ======================
# TOP STUDENTS
# ======================
def get_top_students():
    db = get_db()

    students = list(
        db.students.find().sort("priority_score", -1).limit(10)
    )

    for s in students:
        s["_id"] = str(s["_id"])

    return students

def get_ml_distribution():
    db = get_db()

    pipeline = [
        {
            "$group": {
                "_id": "$risk_level_ml",
                "count": {"$sum": 1}
            }
        }
    ]

    data = list(db.students.aggregate(pipeline))

    return {
        "labels": [d["_id"] or "Aman" for d in data],
        "values": [d["count"] for d in data]
    }
    
def get_anomaly_count():
    db = get_db()

    count = db.students.count_documents({
        "is_anomaly": True
    })

    return count