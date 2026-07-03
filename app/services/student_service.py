from bson import ObjectId
from app.utils.db import get_db
from app.models.student_model import student_schema


from app.services.user_service import add_user

def create_student(data):
    db = get_db()

    if not data.get("nis") or not data.get("name"):
        return {"error": "NIS dan Nama wajib"}, 400

    # cek duplicate NIS
    if db.students.find_one({"nis": data.get("nis")}):
        return {"error": "NIS sudah terdaftar"}, 400

    student = student_schema(data)
    result = db.students.insert_one(student)
    
    # Generate default password from tanggal_lahir (Format: DDMMYYYY)
    tanggal_lahir = data.get("tanggal_lahir", "")
    parts = tanggal_lahir.split("-")
    if len(parts) == 3:
        default_password = f"{parts[2]}{parts[1]}{parts[0]}"
    else:
        default_password = "password"
        
    nis = data.get("nis")
    
    # Auto-generate student account
    add_user(nis, default_password, "siswa", student_id=str(result.inserted_id))
    
    # Auto-generate parent account
    add_user(f"ortu_{nis}", default_password, "orang_tua", student_id=str(result.inserted_id))

    return {
        "message": "Student created",
        "id": str(result.inserted_id)
    }, 201


def get_all_students(user=None):
    db = get_db()

    query = {}
    if user and hasattr(user, "assignments") and user.assignments:
        query["class"] = {"$in": user.assignments}

    students = list(db.students.find(query))

    for s in students:
        s["_id"] = str(s["_id"])

    return students


def get_student_by_id(student_id):
    db = get_db()

    student = db.students.find_one({"_id": ObjectId(student_id)})

    if not student:
        return None

    student["_id"] = str(student["_id"])
    return student


def delete_student(student_id):
    db = get_db()
    obj_id = ObjectId(student_id)
    
    # Cascade delete
    db.cases.delete_many({"student_id": obj_id})
    db.counselings.delete_many({"student_id": obj_id})
    db.point_logs.delete_many({"student_id": obj_id})
    db.documents.delete_many({"student_id": obj_id})
    db.email_logs.delete_many({"student_id": obj_id})
    db.students.delete_one({"_id": obj_id})

    return {"message": "Student and all related data deleted"}

def update_student(student_id, data):
    db = get_db()

    if not data.get("nis") or not data.get("name"):
        return {"error": "NIS dan Nama wajib"}, 400

    try:
        obj_id = ObjectId(student_id)
    except Exception as e:
        return {"error": "ID tidak valid"}, 400

    # cek apakah student ada
    existing_student = db.students.find_one({"_id": obj_id})
    if not existing_student:
        return {"error": "Student tidak ditemukan"}, 404

    # cek duplicate NIS (kecuali milik dia sendiri)
    duplicate = db.students.find_one({
        "nis": data.get("nis"),
        "_id": {"$ne": obj_id}
    })
    if duplicate:
        return {"error": "NIS sudah digunakan siswa lain"}, 400

    update_data = {
        "nis": data.get("nis"),
        "name": data.get("name"),
        "class": data.get("class"),
        "tempat_lahir": data.get("tempat_lahir"),
        "tanggal_lahir": data.get("tanggal_lahir"),
        "alamat": data.get("alamat"),
        "email": data.get("email"),
        "parent_email": data.get("parent_email"),
        "parent_contact": data.get("parent_contact")
    }

    db.students.update_one(
        {"_id": obj_id},
        {"$set": update_data}
    )

    return {"message": "Student updated"}, 200


def get_student_detail(student_id):
    db = get_db()

    try:
        obj_id = ObjectId(student_id)
    except Exception as e:
        return None

    # =====================
    # 🔥 STUDENT
    # =====================
    student = db.students.find_one({"_id": obj_id})
    if not student:
        return None

    student["_id"] = str(student["_id"])

    # =====================
    # 🔥 CASES (FIX HYBRID DATA)
    # =====================
    cases = list(db.cases.find({
        "$or": [
            {"student_id": obj_id},
            {"student_id": student_id}  # handle data lama
        ]
    }))

    for c in cases:
        c["_id"] = str(c["_id"])
        c["student_id"] = str(c["student_id"])

        # =====================
        # 🔥 CATEGORY NAME FIX
        # =====================
        category_name = None

        if c.get("category_id"):
            category = db.case_categories.find_one({"_id": c["category_id"]})
            if category:
                category_name = category.get("name")

        if not category_name:
            category_name = c.get("custom_category")

        if not category_name:
            category_name = "Kategori tidak tersedia"

        c["category_name"] = category_name

        # =====================
        # 🔥 CONVERT ID
        # =====================
        if c.get("category_id"):
            c["category_id"] = str(c["category_id"])

        # =====================
        # 🔥 DATE FORMAT
        # =====================
        if c.get("date"):
            c["date"] = c["date"].isoformat()

    # =====================
    # 🔥 COUNSELING (FIX HYBRID)
    # =====================
    counseling = list(db.counselings.find({
        "$or": [
            {"student_id": obj_id},
            {"student_id": student_id}
        ]
    }))

    for c in counseling:
        c["_id"] = str(c["_id"])
        c["student_id"] = str(c["student_id"])

        if c.get("case_id"):
            c["case_id"] = str(c["case_id"])

        if c.get("date"):
            c["date"] = c["date"].isoformat()

    # =====================
    # 🔥 DOCUMENTS (FIX HYBRID)
    # =====================
    documents = list(db.documents.find({
        "is_active": {"$ne": False},
        "$or": [
            {"student_id": obj_id},
            {"student_id": student_id}
        ]
    }))

    for d in documents:
        d["_id"] = str(d["_id"])
        d["student_id"] = str(d["student_id"])
        if d.get("case_id"):
            d["case_id"] = str(d["case_id"])
        if d.get("counseling_id"):
            d["counseling_id"] = str(d["counseling_id"])
        if d.get("uploaded_by"):
            d["uploaded_by"] = str(d["uploaded_by"])
        if d.get("created_at"):
            d["created_at"] = d["created_at"].isoformat()
        if d.get("deadline"):
            d["deadline"] = d["deadline"].isoformat()
        if d.get("confirmed_at"):
            d["confirmed_at"] = d["confirmed_at"].isoformat()
        d["status"] = d.get("status", "Menunggu Konfirmasi")

    # =====================
    # 🔥 EMAIL LOGS (FIX HYBRID)
    # =====================
    emails = list(db.email_logs.find({
        "$or": [
            {"student_id": obj_id},
            {"student_id": student_id}
        ]
    }))

    for e in emails:
        e["_id"] = str(e["_id"])
        e["student_id"] = str(e["student_id"])
        if e.get("sent_at"):
            e["sent_at"] = e["sent_at"].isoformat()
        if e.get("date"):
            e["date"] = e["date"].isoformat()

    return {
        "student": student,
        "cases": cases,
        "counseling": counseling,
        "documents": documents,
        "emails": emails
    }