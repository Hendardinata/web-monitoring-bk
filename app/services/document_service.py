import os
from datetime import datetime
from bson import ObjectId
from werkzeug.utils import secure_filename
from app.models.document_model import document_schema
from app.utils.db import get_db
from app.utils.helpers import to_object_id


# ======================
# 🔥 CONFIG
# ======================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "documents")

ALLOWED_EXTENSIONS = ["pdf", "docx"]

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ======================
# 🔥 HELPER
# ======================
def is_allowed(filename):
    if "." not in filename:
        return False
    ext = filename.split(".")[-1].lower()
    return ext in ALLOWED_EXTENSIONS





# ======================
# 🔥 SAVE DOCUMENT
# ======================
def save_document(file, title, user_id=None, case_id=None, counseling_id=None):
    db = get_db()

    if not file:
        return {"error": "File tidak ada"}, 400

    if not is_allowed(file.filename):
        return {"error": "Format file harus PDF/DOCX"}, 400

    filename = secure_filename(file.filename)
    timestamp = int(datetime.utcnow().timestamp())
    unique_name = f"{timestamp}_{filename}"

    file_path = os.path.join(UPLOAD_FOLDER, unique_name)

    try:
        file.save(file_path)
    except Exception as e:
        return {"error": f"Gagal menyimpan file: {str(e)}"}, 500

    doc = document_schema({
        "title": title or "-",
        "file_name": unique_name,
        "file_path": file_path,
        "file_type": filename.split(".")[-1],
        "uploaded_by": to_object_id(user_id),

        # 🔥 RELASI
        "case_id": to_object_id(case_id),
        "counseling_id": to_object_id(counseling_id),

        "created_at": datetime.utcnow()
    })

    db.documents.insert_one(doc)

    return {"message": "Document uploaded"}


# ======================
# 🔥 DEADLINE & STATUS CHECKER
# ======================
def check_deadlines():
    db = get_db()
    now = datetime.utcnow()
    
    # Update dokumen yang melewati deadline
    db.documents.update_many(
        {
            "status": "Menunggu Konfirmasi",
            "deadline": {"$lt": now}
        },
        {
            "$set": {"status": "Melewati Deadline"}
        }
    )

# ======================
# 🔥 CONFIRM DOCUMENT
# ======================
def confirm_document(doc_id):
    db = get_db()
    
    try:
        doc = db.documents.find_one({"_id": ObjectId(doc_id)})
    except Exception:
        return {"error": "ID tidak valid"}, 400
        
    if not doc:
        return {"error": "Dokumen tidak ditemukan"}, 404
        
    if doc.get("status") in ["Terkonfirmasi", "Selesai"]:
        return {"error": "Dokumen sudah terkonfirmasi"}, 400
        
    db.documents.update_one(
        {"_id": ObjectId(doc_id)},
        {"$set": {
            "status": "Terkonfirmasi",
            "confirmed_at": datetime.utcnow()
        }}
    )
    
    return {"message": "Kehadiran orang tua berhasil dikonfirmasi"}


# ======================
# 🔥 GET OVERDUE DOCUMENTS
# ======================
def get_overdue_documents():
    db = get_db()
    check_deadlines()
    
    data = list(db.documents.aggregate([
        {"$match": {"status": "Melewati Deadline", "is_active": True}},
        {
            "$lookup": {
                "from": "students",
                "localField": "student_id",
                "foreignField": "_id",
                "as": "student"
            }
        },
        {"$unwind": {"path": "$student", "preserveNullAndEmptyArrays": True}},
        {"$sort": {"deadline": 1}}
    ]))
    
    result = []
    for d in data:
        student_name = d.get("student", {}).get("name", "Siswa Tidak Diketahui")
        case_id = str(d.get("case_id", ""))
        
        result.append({
            "id": str(d["_id"]),
            "student_name": student_name,
            "student_id": str(d.get("student_id", "")),
            "case_id": case_id,
            "deadline": d["deadline"].isoformat() if d.get("deadline") else None,
            "title": d.get("title", "Surat Peringatan")
        })
        
    return result

# ======================
# 🔥 GET ALL DOCUMENTS
# ======================
def get_documents():
    check_deadlines()
    db = get_db()

    data = list(db.documents.find({"is_active": {"$ne": False}}).sort("created_at", -1))

    return _serialize(data)


# ======================
# 🔥 GET BY CASE
# ======================
def get_documents_by_case(case_id):
    check_deadlines()
    db = get_db()

    data = list(db.documents.find({
        "case_id": to_object_id(case_id),
        "is_active": {"$ne": False}
    }).sort("created_at", -1))

    return _serialize(data)


# ======================
# 🔥 GET BY COUNSELING
# ======================
def get_documents_by_counseling(counseling_id):
    check_deadlines()
    db = get_db()

    data = list(db.documents.find({
        "counseling_id": to_object_id(counseling_id),
        "is_active": {"$ne": False}
    }).sort("created_at", -1))

    return _serialize(data)


# ======================
# 🔥 DELETE DOCUMENT
# ======================
def delete_document(doc_id):
    db = get_db()

    try:
        doc = db.documents.find_one({"_id": ObjectId(doc_id)})
    except:
        return {"error": "ID tidak valid"}, 400

    if not doc:
        return {"error": "Document tidak ditemukan"}, 404

    if os.path.exists(doc["file_path"]):
        os.remove(doc["file_path"])

    db.documents.delete_one({"_id": ObjectId(doc_id)})

    return {"message": "Document deleted"}


# ======================
# 🔥 SERIALIZER (🔥 FIX UTAMA DI SINI)
# ======================
def _serialize(data):
    result = []

    for d in data:
        item = {}

        for key, value in d.items():

            # 🔥 convert ObjectId → string
            if isinstance(value, ObjectId):
                item[key] = str(value)

            # 🔥 convert datetime → iso
            elif isinstance(value, datetime):
                item[key] = value.isoformat()

            else:
                item[key] = value

        # 🔥 fallback safety
        item["title"] = item.get("title", "-")
        item["file_type"] = item.get("file_type", "-")
        item["status"] = item.get("status", "Selesai")
        item["is_active"] = item.get("is_active", True)

        result.append(item)

    return result

# ======================
# 🔥 GET MANAGEMENT DATA (NEW PAGE)
# ======================
def get_management_data():
    db = get_db()
    check_deadlines()
    
    # 1. Get all cases
    cases = list(db.cases.find())
    
    # 2. Get students map
    student_ids = list(set([c["student_id"] for c in cases if "student_id" in c]))
    students = list(db.students.find({"_id": {"$in": student_ids}}))
    student_map = {str(s["_id"]): s for s in students}
    
    # 3. Get category map
    category_ids = list(set([c["category_id"] for c in cases if c.get("category_id")]))
    categories = list(db.case_categories.find({"_id": {"$in": category_ids}}))
    category_map = {str(c["_id"]): c for c in categories}
    
    # 4. Get active documents map
    docs = list(db.documents.find({"is_active": True}))
    doc_map = {str(d.get("case_id")): d for d in docs if d.get("case_id")}
    
    result = []
    for c in cases:
        case_id_str = str(c["_id"])
        student_id_str = str(c["student_id"])
        student = student_map.get(student_id_str)
        
        # Category Name
        category_name = None
        if c.get("category_id"):
            cat = category_map.get(str(c["category_id"]))
            if cat:
                category_name = cat["name"]
        if not category_name:
            category_name = c.get("custom_category", "Tidak diketahui")
            
        doc = doc_map.get(case_id_str)
        
        if doc:
            status = doc.get("status", "Selesai")
            doc_id = str(doc["_id"])
            title = doc.get("title", "-")
            created_at = doc.get("created_at")
            deadline = doc.get("deadline")
        else:
            status = "Belum Dibuat"
            doc_id = None
            title = "-"
            created_at = c.get("date")
            deadline = None
            
        result.append({
            "case_id": case_id_str,
            "student_name": student["name"] if student else "Unknown",
            "student_id": student_id_str,
            "category_name": category_name,
            "document_id": doc_id,
            "title": title,
            "status": status,
            "created_at": created_at.isoformat() if created_at else None,
            "deadline": deadline.isoformat() if deadline else None
        })
        
    # Sort by created_at desc (newest first)
    result.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return result