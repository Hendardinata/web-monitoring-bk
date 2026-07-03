from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.utils.db import get_db
from bson import ObjectId
from datetime import datetime

parent_bp = Blueprint("parent", __name__, url_prefix="/parent")

@parent_bp.route("/", endpoint="dashboard")
@login_required
def dashboard():
    if current_user.role != "orang_tua":
        flash("Akses ditolak.", "danger")
        return redirect(url_for("dashboard.index"))

    db = get_db()
    student_id = current_user.student_id

    if not student_id:
        flash("Akun Anda belum terhubung dengan data siswa.", "warning")
        return render_template("parent/dashboard.html", student=None, documents=[], cases=[])

    try:
        obj_id = ObjectId(student_id)
    except:
        obj_id = student_id

    student = db.students.find_one({
        "$or": [
            {"_id": obj_id},
            {"_id": str(obj_id)}
        ]
    })
    
    if not student:
        flash("Data siswa tidak ditemukan.", "warning")
        return render_template("parent/dashboard.html", student=None, documents=[], cases=[])

    # Ambil kasus
    cases = list(db.cases.find({
        "$or": [
            {"student_id": obj_id},
            {"student_id": str(obj_id)}
        ]
    }).sort("date", -1).limit(5))
    
    for c in cases:
        category = db.case_categories.find_one({"_id": ObjectId(c.get("category_id"))}) if c.get("category_id") else None
        c["category_name"] = category["name"] if category else c.get("custom_category", "Lainnya")

    # Ambil surat/dokumen untuk dikonfirmasi
    documents = list(db.documents.find({
        "is_active": {"$ne": False},
        "$or": [
            {"student_id": obj_id},
            {"student_id": str(obj_id)}
        ]
    }).sort("created_at", -1))

    return render_template("parent/dashboard.html", student=student, documents=documents, cases=cases)

@parent_bp.route("/confirm-document/<doc_id>", methods=["POST"])
@login_required
def confirm_document(doc_id):
    if current_user.role != "orang_tua":
        return {"error": "Unauthorized"}, 403

    db = get_db()
    
    try:
        obj_id = ObjectId(doc_id)
    except:
        return {"error": "Invalid ID"}, 400

    doc = db.documents.find_one({"_id": obj_id})
    if not doc:
        return {"error": "Surat tidak ditemukan"}, 404

    if str(doc.get("student_id")) != str(current_user.student_id):
        return {"error": "Unauthorized"}, 403

    db.documents.update_one(
        {"_id": obj_id},
        {
            "$set": {
                "status": "Terkonfirmasi",
                "confirmed_at": datetime.utcnow()
            }
        }
    )

    return {"success": True, "message": "Surat berhasil dikonfirmasi"}
