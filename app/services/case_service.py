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


def get_cases(user=None):
    db = get_db()

    query = {}
    if user and user.role == "guru_bk" and hasattr(user, "assignments") and user.assignments:
        students = list(db.students.find({"class": {"$in": user.assignments}}, {"_id": 1}))
        student_ids = [s["_id"] for s in students]
        query["student_id"] = {"$in": student_ids}

    cases = list(db.cases.find(query))
    result = []

    # =====================
    # 🔥 PRE-FETCH DATA (FIX N+1)
    # =====================
    student_ids = list(set([c["student_id"] for c in cases if "student_id" in c]))
    students = list(db.students.find({"_id": {"$in": student_ids}}))
    student_map = {str(s["_id"]): s for s in students}

    case_ids = [c["_id"] for c in cases]
    counselings = list(db.counselings.find({"case_id": {"$in": case_ids}}).sort("date", -1))
    latest_counseling_map = {}
    for c in counselings:
        cid = str(c["case_id"])
        if cid not in latest_counseling_map:
            latest_counseling_map[cid] = c

    category_ids = list(set([c["category_id"] for c in cases if c.get("category_id")]))
    categories = list(db.case_categories.find({"_id": {"$in": category_ids}}))
    category_map = {str(c["_id"]): c for c in categories}

    for c in cases:
        case_id_str = str(c["_id"])
        student_id_str = str(c["student_id"])

        c["_id"] = case_id_str
        c["student_id"] = student_id_str

        # =====================
        # 🔥 STUDENT
        # =====================
        student = student_map.get(student_id_str)
        c["student_name"] = student["name"] if student else "Unknown"

        # =====================
        # 🔥 STATUS PER CASE
        # =====================
        last_counseling = latest_counseling_map.get(case_id_str)

        if not last_counseling:
            c["status"] = "open"
        else:
            last_status = last_counseling["status"].lower().strip()

            if last_status == "completed":
                c["status"] = "completed"
            elif last_status == "ongoing":
                c["status"] = "ongoing"
            elif last_status == "canceled":
                c["status"] = "open"  # 🔥 BALIK KE OPEN
            else:
                c["status"] = "open"

        # =====================
        # 🔥 CATEGORY NAME
        # =====================
        category_name = None

        if c.get("category_id"):
            cat_id_str = str(c["category_id"])
            category = category_map.get(cat_id_str)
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