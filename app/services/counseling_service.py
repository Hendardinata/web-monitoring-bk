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
    except Exception as e:
        return {"error": "student_id tidak valid"}, 400

    student = db.students.find_one({"_id": student_id})
    if not student:
        return {"error": "Siswa tidak ditemukan"}, 404

    ctype = data.get("type", "case")
    input_points = int(data.get("points", 0))

    if input_points < 0:
        return {"error": "Poin tidak boleh negatif"}, 400

    case_id = None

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
    else:
        max_reduction = student.get("total_points", 0) // 4

    if input_points > max_reduction:
        return {"error": f"Maksimal hanya {max_reduction} poin"}, 400

    deadline = None
    if data.get("deadline"):
        try:
            deadline = datetime.fromisoformat(data["deadline"])
        except Exception as e:
            return {"error": "Format deadline tidak valid"}, 400

    schedule_date = datetime.utcnow()
    if data.get("date"):
        try:
            schedule_date = datetime.fromisoformat(data["date"])
        except Exception as e:
            return {"error": "Format tanggal sesi tidak valid"}, 400

    counseling = {
        "student_id": student_id,
        "case_id": case_id,
        "type": ctype,
        "points": input_points,
        "date": schedule_date,
        "created_at": datetime.utcnow(),
        "deadline": deadline,
        "notes": data.get("notes"),
        "follow_up": data.get("follow_up"),
        "status": "ongoing"
    }

    result = db.counselings.insert_one(counseling)

    # 🔥 TAMBAH TOTAL COUNSELING
    db.students.update_one(
        {"_id": student_id},
        {"$inc": {"total_counseling": 1}}
    )

    return {
        "message": "Counseling created",
        "id": str(result.inserted_id)
    }

# ======================
# REQUEST BY STUDENT
# ======================
def request_counseling_by_student(student_id_str, data):
    db = get_db()
    
    try:
        student_id = ObjectId(student_id_str)
    except Exception as e:
        return {"error": "student_id tidak valid"}, 400

    student = db.students.find_one({"_id": student_id})
    if not student:
        return {"error": "Siswa tidak ditemukan"}, 404

    topic = data.get("topic")
    if not topic:
        return {"error": "Topik konseling wajib diisi"}, 400

    schedule_date = datetime.utcnow()
    if data.get("date"):
        try:
            schedule_date = datetime.fromisoformat(data.get("date"))
        except Exception as e:
            return {"error": "Format tanggal sesi tidak valid"}, 400

    counseling = {
        "student_id": student_id,
        "type": "student_request",
        "topic": topic,
        "points": 0,
        "date": schedule_date,
        "created_at": datetime.utcnow(),
        "notes": data.get("notes"),
        "status": "Menunggu Konfirmasi"
    }

    result = db.counselings.insert_one(counseling)

    db.students.update_one(
        {"_id": student_id},
        {"$inc": {"total_counseling": 1}}
    )

    return {
        "message": "Pengajuan konseling berhasil dikirim",
        "id": str(result.inserted_id)
    }

# ======================
# APPROVE (TERIMA PENGAJUAN)
# ======================
def approve_counseling(counseling_id, data=None):
    db = get_db()
    
    counseling = db.counselings.find_one({
        "_id": ObjectId(counseling_id)
    })

    if not counseling:
        return {"error": "Data tidak ditemukan"}, 404

    if counseling.get("status") != "Menunggu Konfirmasi":
        return {"error": "Hanya pengajuan yang menunggu konfirmasi yang bisa diterima"}, 400

    update_fields = {"status": "ongoing"}
    
    if data:
        if data.get("type"):
            update_fields["type"] = data["type"]
            
        if data.get("type") == "case" and data.get("case_id"):
            update_fields["case_id"] = ObjectId(data["case_id"])
        elif data.get("type") == "general":
            update_fields["case_id"] = None
            
        if data.get("date"):
            try:
                update_fields["date"] = datetime.fromisoformat(data["date"])
            except Exception as e:
                return {"error": "Format tanggal sesi tidak valid"}, 400
                
        if data.get("deadline"):
            try:
                update_fields["deadline"] = datetime.fromisoformat(data["deadline"])
            except Exception as e:
                return {"error": "Format deadline tidak valid"}, 400
                
        if data.get("points") is not None and str(data.get("points")).strip() != "":
            update_fields["points"] = int(data["points"])
            
        if data.get("notes"):
            update_fields["notes"] = data["notes"]
            
        if data.get("follow_up"):
            update_fields["follow_up"] = data["follow_up"]

    db.counselings.update_one(
        {"_id": ObjectId(counseling_id)},
        {"$set": update_fields}
    )

    return {"message": "Pengajuan konseling berhasil diterima dan dijadwalkan"}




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
def get_counseling(user=None):
    db = get_db()

    auto_cancel_expired()

    query = {}
    if user and hasattr(user, "assignments") and user.assignments:
        students = list(db.students.find({"class": {"$in": user.assignments}}, {"_id": 1}))
        student_ids = [s["_id"] for s in students]
        query["student_id"] = {"$in": student_ids}

    data = list(db.counselings.find(query))

    # =====================
    # 🔥 PRE-FETCH DATA (FIX N+1)
    # =====================
    student_ids = list(set([ObjectId(d["student_id"]) for d in data if d.get("student_id")]))
    students = list(db.students.find({"_id": {"$in": student_ids}}))
    student_map = {str(s["_id"]): s for s in students}

    case_ids = list(set([d["case_id"] for d in data if d.get("case_id")]))
    cases = list(db.cases.find({"_id": {"$in": case_ids}}))
    case_map = {str(c["_id"]): c for c in cases}

    category_ids = list(set([c["category_id"] for c in cases if c.get("category_id")]))
    categories = list(db.case_categories.find({"_id": {"$in": category_ids}}))
    category_map = {str(c["_id"]): c for c in categories}

    for d in data:
        d["_id"] = str(d["_id"])
        d["student_id"] = str(d["student_id"])

        # =====================
        # 🔥 STUDENT
        # =====================
        student = student_map.get(d["student_id"])
        d["student_name"] = student["name"] if student else "Unknown"

        # =====================
        # 🔥 CASE + CATEGORY NAME
        # =====================
        case_name = None

        if d.get("case_id"):
            case_id_str = str(d["case_id"])
            case = case_map.get(case_id_str)

            if case:
                # kalau pakai kategori resmi
                if case.get("category_id"):
                    cat_id_str = str(case["category_id"])
                    category = category_map.get(cat_id_str)
                    if category:
                        case_name = category["name"]

                # fallback custom
                if not case_name:
                    case_name = case.get("custom_category")

        d["case_name"] = case_name or "-"

        # =====================
        # 🔥 FORMAT DATE
        # =====================
        if d.get("case_id"):
            d["case_id"] = str(d["case_id"])

        if d.get("date"):
            d["date"] = d["date"].isoformat()

        if d.get("deadline"):
            d["deadline"] = d["deadline"].isoformat()

    return data