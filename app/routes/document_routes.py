from flask import Blueprint, request, send_file, render_template, jsonify
from flask_login import login_required
from app.utils.auth import permission_required
from app.services.document_service import (
    save_document, 
    get_documents, 
    delete_document,
    confirm_document,
    get_overdue_documents
)
from app.services.letter_service import generate_letter
from bson import ObjectId
from app.utils.db import get_db
import os

document_bp = Blueprint("document", __name__)


# ======================
# PAGE
# ======================
@document_bp.route("/documents/page")
@login_required
@permission_required('documents')
def page():
    return render_template("documents/index.html")


# ======================
# MANAGEMENT PAGE
# ======================
@document_bp.route("/documents/management")
@login_required
@permission_required('documents')
def management_page():
    return render_template("documents/management.html")

@document_bp.route("/documents/management-data", methods=["GET"])
@login_required
@permission_required('documents')
def get_management_data_route():
    from app.services.document_service import get_management_data
    return jsonify(get_management_data())


# ======================
# UPLOAD
# ======================
@document_bp.route("/documents/upload", methods=["POST"])
@login_required
@permission_required('documents')
def upload_document():
    file = request.files.get("file")
    title = request.form.get("title")

    case_id = request.form.get("case_id")
    counseling_id = request.form.get("counseling_id")

    if not file:
        return jsonify({"error": "File wajib diupload"}), 400

    if not title:
        return jsonify({"error": "Judul wajib diisi"}), 400

    # 🔥 VALIDASI EXT
    ALLOWED_EXTENSIONS = ["pdf", "docx"]

    filename = file.filename

    if "." not in filename:
        return jsonify({"error": "Format file tidak valid"}), 400

    ext = filename.split(".")[-1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Format file tidak didukung (PDF/DOCX)"}), 400

    result = save_document(
        file=file,
        title=title,
        case_id=case_id,
        counseling_id=counseling_id
    )

    return jsonify(result)


# ======================
# DELETE
# ======================
@document_bp.route("/documents/delete/<doc_id>", methods=["DELETE"])
@login_required
@permission_required('documents')
def delete_document_route(doc_id):
    db = get_db()

    try:
        doc = db.documents.find_one({"_id": ObjectId(doc_id)})
    except Exception as e:
        return jsonify({"error": "ID tidak valid"}), 400

    if not doc:
        return jsonify({"error": "Document tidak ditemukan"}), 404

    file_path = doc.get("file_path")

    if file_path and os.path.exists(file_path):
        os.remove(file_path)

    db.documents.delete_one({"_id": ObjectId(doc_id)})

    return jsonify({"message": "Document deleted"})


# ======================
# GET ALL
# ======================
@document_bp.route("/documents", methods=["GET"])
@login_required
@permission_required('documents')
def list_documents():
    return jsonify(get_documents())


# ======================
# GET BY CASE
# ======================
@document_bp.route("/documents/case/<case_id>", methods=["GET"])
@login_required
@permission_required('documents')
def get_by_case(case_id):
    from app.services.document_service import _serialize
    db = get_db()

    try:
        data = list(db.documents.find({
            "case_id": ObjectId(case_id)
        }))
    except Exception as e:
        return jsonify([])

    return jsonify(_serialize(data))


# ======================
# GET BY COUNSELING
# ======================
@document_bp.route("/documents/counseling/<cid>", methods=["GET"])
@login_required
@permission_required('documents')
def get_by_counseling(cid):
    from app.services.document_service import _serialize
    db = get_db()

    try:
        data = list(db.documents.find({
            "counseling_id": ObjectId(cid)
        }))
    except Exception as e:
        return jsonify([])

    return jsonify(_serialize(data))


# ======================
# DOWNLOAD / PREVIEW
# ======================
@document_bp.route("/documents/download/<doc_id>", methods=["GET"])
@login_required
@permission_required('documents')
def download_document(doc_id):
    db = get_db()

    try:
        doc = db.documents.find_one({"_id": ObjectId(doc_id)})
    except Exception as e:
        return jsonify({"error": "ID tidak valid"}), 400

    if not doc:
        return jsonify({"error": "Document tidak ditemukan"}), 404

    file_path = doc.get("file_path")

    if not file_path or not os.path.exists(file_path):
        return jsonify({"error": "File tidak ditemukan di server"}), 404

    # Path traversal protection
    from app.services.document_service import UPLOAD_FOLDER
    real_path = os.path.realpath(file_path)
    if not real_path.startswith(os.path.realpath(UPLOAD_FOLDER)):
        return jsonify({"error": "Access denied"}), 403

    preview = request.args.get("preview")

    return send_file(
        file_path,
        as_attachment=False if preview == "true" else True
    )


# ======================
# 🔥 GENERATE LETTER
# ======================
@document_bp.route("/documents/generate-letter/<case_id>", methods=["POST"])
@login_required
@permission_required('documents')
def generate_letter_route(case_id):
    data = request.json or {}
    template_type = data.get("template_type")
    result = generate_letter(case_id, template_type)

    # handle error tuple (message, status)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]

    return jsonify(result)

# ======================
# 🔥 DEADLINE & KONFIRMASI
# ======================
@document_bp.route("/documents/confirm/<doc_id>", methods=["POST"])
@login_required
@permission_required('documents')
def confirm_document_route(doc_id):
    result = confirm_document(doc_id)
    if "error" in result:
        return jsonify(result), 400
    return jsonify(result)

@document_bp.route("/documents/overdue", methods=["GET"])
@login_required
@permission_required('documents')
def get_overdue_route():
    result = get_overdue_documents()
    return jsonify(result)