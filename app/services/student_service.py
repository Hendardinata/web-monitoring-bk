from bson import ObjectId
from app.utils.db import get_db
from app.models.student_model import student_schema


def create_student(data):
    db = get_db()

    # validasi sederhana
    if not data.get("nis") or not data.get("name"):
        return {"error": "NIS dan Nama wajib"}, 400

    student = student_schema(data)

    result = db.students.insert_one(student)

    return {"message": "Student created", "id": str(result.inserted_id)}


def get_all_students():
    db = get_db()

    students = list(db.students.find())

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

    db.students.delete_one({"_id": ObjectId(student_id)})

    return {"message": "Student deleted"}


def get_student_detail(student_id):
    db = get_db()

    try:
        obj_id = ObjectId(student_id)
    except:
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

        if c.get("category_id"):
            c["category_id"] = str(c["category_id"])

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

    return {
        "student": student,
        "cases": cases,
        "counseling": counseling
    }