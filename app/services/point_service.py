from datetime import datetime
from bson import ObjectId
from app.utils.db import get_db


def to_object_id(val):
    if isinstance(val, ObjectId):
        return val
    return ObjectId(val)


def calculate_risk(points):
    if points <= 20:
        return "Aman"
    elif points <= 50:
        return "Perhatian"
    elif points <= 100:
        return "Risiko Tinggi"
    else:
        return "Kasus Khusus"


def update_points(student_id, points, type, reason, case_id=None):
    db = get_db()

    # ======================
    # 🔥 NORMALISASI
    # ======================
    student_id = to_object_id(student_id)
    case_id = to_object_id(case_id) if case_id else None

    student = db.students.find_one({"_id": student_id})

    if not student:
        print("❌ Student tidak ditemukan:", student_id)
        return {"error": "Student not found"}

    # ======================
    # 🔥 HITUNG POINT & RISK
    # ======================
    old_risk = student.get("risk_level", "Aman")

    new_points = student.get("total_points", 0) + points

    if new_points < 0:
        new_points = 0

    new_risk = calculate_risk(new_points)

    # ======================
    # 🔥 DETEKSI NAIK LEVEL
    # ======================
    levels = ["Aman", "Perhatian", "Risiko Tinggi", "Kasus Khusus"]

    trigger_email = False
    if levels.index(new_risk) > levels.index(old_risk):
        trigger_email = True

    # ======================
    # 🔥 UPDATE DATA STUDENT
    # ======================
    update_data = {
        "total_points": new_points,
        "risk_level": new_risk
    }

    # 🔥 AKTIFKAN NOTIF EMAIL
    if trigger_email:
        update_data["email_notification_ready"] = True

    db.students.update_one(
        {"_id": student_id},
        {"$set": update_data}
    )

    # ======================
    # 🔥 LOG POINT
    # ======================
    db.point_logs.insert_one({
        "student_id": student_id,
        "type": type,
        "points": points,
        "reason": reason,
        "case_id": case_id,
        "date": datetime.utcnow()
    })

    print("✅ POINT UPDATED:", student_id, points)

    return {
        "message": "Points updated",
        "new_points": new_points,
        "risk_level": new_risk,
        "email_triggered": trigger_email
    }


def get_point_trend(student_id):
    db = get_db()

    student_id = to_object_id(student_id)

    logs = list(db.point_logs.find({
        "student_id": student_id
    }).sort("date", 1))

    total = 0
    trend = []

    for log in logs:
        total += log["points"]

        trend.append({
            "date": log["date"].strftime("%Y-%m-%d"),
            "total": total,
            "type": log["type"],
            "points": log["points"]
        })

    return trend