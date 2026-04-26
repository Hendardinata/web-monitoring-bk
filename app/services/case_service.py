from bson import ObjectId
from app.utils.db import get_db
from app.models.case_model import case_schema
from app.services.point_service import update_points
from bson import ObjectId

def create_case(data):
    db = get_db()

    category_name = data.get("category_name")

    category_id = None
    custom_category = None

    # cek kategori resmi
    category = db.case_categories.find_one({"name": category_name})

    if category:
        category_id = category["_id"]  # already ObjectId
    else:
        add_pending = db.pending_categories.find_one({"name": category_name})
        if not add_pending:
            db.pending_categories.insert_one({
                "name": category_name,
                "status": "pending"
            })

        custom_category = category_name

    # 🔥 FIX UTAMA DI SINI
    case = {
        "student_id": ObjectId(data["student_id"]),
        "category_id": category_id,
        "custom_category": custom_category,
        "description": data.get("description"),
        "points": int(data.get("points", 0)),
        "status": "open"
    }

    result = db.cases.insert_one(case)
    
    # 🔥 KIRIM OBJECTID KE SERVICE
    update_points(
        student_id=ObjectId(data["student_id"]),
        points=int(data["points"]),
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
        # 🔥 STATUS PER CASE (FIX)
        # =====================
        counseling = list(
            db.counselings.find({"case_id": case_id})
            .sort("date", -1)
            .limit(1)
        )

        if not counseling:
            c["status"] = "open"
        else:
            c["status"] = counseling[0]["status"].lower().strip()

        # =====================
        if c.get("category_id"):
            c["category_id"] = str(c["category_id"])

        result.append(c)

    return result