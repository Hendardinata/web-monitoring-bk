import os
from datetime import datetime
from bson import ObjectId
from werkzeug.utils import secure_filename
from app.models.document_model import document_schema
from app.utils.db import get_db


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


def to_object_id(val):
    if not val:
        return None
    try:
        return ObjectId(val)
    except:
        return None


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
# 🔥 GET ALL DOCUMENTS
# ======================
def get_documents():
    db = get_db()

    data = list(db.documents.find().sort("created_at", -1))

    return _serialize(data)


# ======================
# 🔥 GET BY CASE
# ======================
def get_documents_by_case(case_id):
    db = get_db()

    data = list(db.documents.find({
        "case_id": to_object_id(case_id)
    }).sort("created_at", -1))

    return _serialize(data)


# ======================
# 🔥 GET BY COUNSELING
# ======================
def get_documents_by_counseling(counseling_id):
    db = get_db()

    data = list(db.documents.find({
        "counseling_id": to_object_id(counseling_id)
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

        result.append(item)

    return result