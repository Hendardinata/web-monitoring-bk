from bson import ObjectId
from app.utils.db import get_db
from app.models.case_model import case_schema
from app.services.point_service import update_points
from datetime import datetime

def create_case(data):
    db = get_db()

    category_name = data.get("category_name")

    category_id = None
    custom_category = None

    # ======================
    # 🔥 CEK KATEGORI RESMI
    # ======================
    category = db.case_categories.find_one({"name": category_name})

    if category:
        category_id = category["_id"]
    else:
        add_pending = db.pending_categories.find_one({"name": category_name})
        if not add_pending:
            db.pending_categories.insert_one({
                "name": category_name,
                "points": int(data.get("points", 0)),
                "status": "pending"
            })

        custom_category = category_name

    student_id = ObjectId(data["student_id"])

    # ======================
    # 🔥 AUTO POINT (JIKA DARI KATEGORI)
    # ======================
    if category:
        points = category.get("points", 0)  # 🔥 ambil dari kategori
    else:
        points = int(data.get("points", 0))  # manual

    case = {
        "student_id": student_id,
        "category_id": category_id,
        "custom_category": custom_category,
        "description": data.get("description"),
        "points": points,
        "status": "open",
        "date": datetime.utcnow()
    }

    result = db.cases.insert_one(case)

    # ======================
    # 🔥 TOTAL CASES
    # ======================
    db.students.update_one(
        {"_id": student_id},
        {"$inc": {"total_cases": 1}}
    )

    # ======================
    # 🔥 POINT MASUK
    # ======================
    update_points(
        student_id=student_id,
        points=points,
        type="penalty",
        reason=category_name,
        case_id=result.inserted_id
    )

    return {"message": "Case created"}


def get_cases():
    db = get_db()

    cases = list(db.cases.find())
    result = []

    for c in cases:
        case_id = c["_id"]
        student_id = c["student_id"]

        c["_id"] = str(case_id)
        c["student_id"] = str(student_id)

        # =====================
        # 🔥 STUDENT
        # =====================
        student = db.students.find_one({"_id": student_id})
        c["student_name"] = student["name"] if student else "Unknown"

        # =====================
        # 🔥 STATUS PER CASE
        # =====================
        counseling = list(
            db.counselings.find({"case_id": case_id})
            .sort("date", -1)
            .limit(1)
        )

        if not counseling:
            c["status"] = "open"
        else:
            last_status = counseling[0]["status"].lower().strip()

            if last_status == "completed":
                c["status"] = "completed"
            elif last_status == "ongoing":
                c["status"] = "ongoing"
            elif last_status == "canceled":
                c["status"] = "open"  # 🔥 BALIK KE OPEN
            else:
                c["status"] = "open"

        # =====================
        # 🔥 CATEGORY NAME (FIX UTAMA)
        # =====================
        category_name = None

        if c.get("category_id"):
            category = db.case_categories.find_one({"_id": c["category_id"]})
            if category:
                category_name = category["name"]

        if not category_name:
            category_name = c.get("custom_category", "Tidak diketahui")

        c["category_name"] = category_name

        # =====================
        # 🔥 CONVERT ID
        # =====================
        if c.get("category_id"):
            c["category_id"] = str(c["category_id"])

        result.append(c)

    return result