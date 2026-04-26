from bson import ObjectId
from app.utils.db import get_db
from app.services.point_service import update_points
from datetime import datetime

# ======================
# CREATE
# ======================
def create_counseling(data):
    db = get_db()

    if not data.get("student_id"):
        return {"error": "student_id wajib"}, 400

    try:
        student_id = ObjectId(data["student_id"])
    except:
        return {"error": "student_id tidak valid"}, 400

    student = db.students.find_one({"_id": student_id})
    if not student:
        return {"error": "Siswa tidak ditemukan"}, 404

    ctype = data.get("type", "case")
    input_points = int(data.get("points", 0))

    if input_points < 0:
        return {"error": "Poin tidak boleh negatif"}, 400

    case_id = None
    case = None

    # ======================
    # CASE
    # ======================
    if ctype == "case":
        if not data.get("case_id"):
            return {"error": "Case wajib dipilih"}, 400

        case_id = ObjectId(data["case_id"])
        case = db.cases.find_one({"_id": case_id})

        if not case:
            return {"error": "Kasus tidak ditemukan"}, 404

        if case.get("status") == "completed":
            return {"error": "Kasus sudah selesai"}, 400

        max_reduction = case["points"] // 2

    # ======================
    # GENERAL
    # ======================
    else:
        max_reduction = student.get("total_points", 0) // 4

    if input_points > max_reduction:
        return {"error": f"Maksimal hanya {max_reduction} poin"}, 400

    # ======================
    # DEADLINE
    # ======================
    deadline = None
    if data.get("deadline"):
        try:
            deadline = datetime.fromisoformat(data["deadline"])
        except:
            return {"error": "Format deadline tidak valid"}, 400

    # ======================
    # INSERT (NO POINT REDUCTION)
    # ======================
    counseling = {
        "student_id": student_id,
        "case_id": case_id,
        "type": ctype,
        "points": input_points,
        "date": datetime.utcnow(),
        "deadline": deadline,
        "notes": data.get("notes"),
        "follow_up": data.get("follow_up"),
        "status": "ongoing"
    }

    result = db.counselings.insert_one(counseling)

    return {
        "message": "Counseling created",
        "id": str(result.inserted_id)
    }


# ======================
# COMPLETE
# ======================
def complete_counseling(counseling_id):
    db = get_db()

    counseling = db.counselings.find_one({
        "_id": ObjectId(counseling_id)
    })

    if not counseling:
        return {"error": "Data tidak ditemukan"}, 404

    if counseling["status"] != "ongoing":
        return {"error": "Hanya bisa menyelesaikan yang ongoing"}, 400

    student = db.students.find_one({
        "_id": counseling["student_id"]
    })

    # VALIDASI ULANG
    if counseling["type"] == "case":
        case = db.cases.find_one({"_id": counseling["case_id"]})
        max_reduction = case["points"] // 2
    else:
        max_reduction = student.get("total_points", 0) // 4

    if counseling["points"] > max_reduction:
        return {"error": "Poin melebihi batas"}, 400

    # UPDATE STATUS
    db.counselings.update_one(
        {"_id": ObjectId(counseling_id)},
        {"$set": {"status": "completed"}}
    )

    # UPDATE CASE
    if counseling.get("case_id"):
        db.cases.update_one(
            {"_id": counseling["case_id"]},
            {"$set": {"status": "completed"}}
        )

    # 🔥 POINT REDUCTION (ONLY HERE)
    update_points(
        student_id=str(counseling["student_id"]),
        points=-abs(counseling["points"]),
        type="reward",
        reason="Selesai Konseling",
        case_id=str(counseling["case_id"]) if counseling.get("case_id") else None
    )

    return {
        "message": f"Selesai, pengurangan {counseling['points']} poin"
    }


# ======================
# CANCEL
# ======================
def cancel_counseling(counseling_id):
    db = get_db()

    counseling = db.counselings.find_one({
        "_id": ObjectId(counseling_id)
    })

    if not counseling:
        return {"error": "Data tidak ditemukan"}, 404

    if counseling["status"] != "ongoing":
        return {"error": "Hanya bisa cancel yang ongoing"}, 400

    db.counselings.update_one(
        {"_id": ObjectId(counseling_id)},
        {"$set": {"status": "canceled"}}
    )

    return {"message": "Counseling dibatalkan"}


# ======================
# AUTO CANCEL DEADLINE
# ======================
def auto_cancel_expired():
    db = get_db()
    now = datetime.utcnow()

    db.counselings.update_many(
        {
            "status": "ongoing",
            "deadline": {"$lte": now}
        },
        {
            "$set": {"status": "canceled"}
        }
    )


# ======================
# GET
# ======================
def get_counseling():
    db = get_db()

    # 🔥 AUTO CHECK
    auto_cancel_expired()

    data = list(db.counselings.find())

    for d in data:
        d["_id"] = str(d["_id"])
        d["student_id"] = str(d["student_id"])

        if d.get("case_id"):
            d["case_id"] = str(d["case_id"])

        if d.get("date"):
            d["date"] = d["date"].isoformat()

        if d.get("deadline"):
            d["deadline"] = d["deadline"].isoformat()

        student = db.students.find_one({"_id": ObjectId(d["student_id"])})
        d["student_name"] = student["name"] if student else "Unknown"

    return data