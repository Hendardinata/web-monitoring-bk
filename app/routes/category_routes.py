from flask import Blueprint, request, jsonify, render_template
from app.services.category_service import *
from app.utils.db import get_db
from app.utils.auth import permission_required
from flask_login import login_required, current_user
from app.services.audit_service import log_action

category_bp = Blueprint("category", __name__, url_prefix="/categories")


# ======================
# 🔥 PAGE
# ======================
@category_bp.route("/page")
@login_required
@permission_required('categories')
def page():
    return render_template("category/index.html")


# ======================
# 🔥 GET ALL CATEGORY (RESMI)
# ======================
@category_bp.route("/all", methods=["GET"])
@login_required
@permission_required('categories')
def get_all():
    db = get_db()

    data = list(db.case_categories.find())

    for d in data:
        d["_id"] = str(d["_id"])

    return jsonify(data)


# ======================
# 🔥 GET PENDING
# ======================
@category_bp.route("/pending", methods=["GET"])
@login_required
@permission_required('categories')
def pending():
    return jsonify(get_pending_categories())


# ======================
# 🔥 ADD CATEGORY (MASUK PENDING)
# ======================
@category_bp.route("/add", methods=["POST"])
@login_required
@permission_required('categories')
def add():
    data = request.json
    name = data.get("name")
    points = data.get("points")

    if not name:
        return jsonify({"error": "Nama wajib diisi"}), 400

    if points is None:
        return jsonify({"error": "Point wajib diisi"}), 400

    res = add_category(name, points)
    if "id" in res:
        log_action(current_user.id, "add", "category", res["id"], {"name": name})
    return jsonify(res)

# ======================
# 🔥 APPROVE
# ======================
@category_bp.route("/approve/<id>", methods=["POST"])
@login_required
@permission_required('categories')
def approve(id):
    res = approve_category(id)
    log_action(current_user.id, "approve", "category", id)
    return jsonify(res)


# ======================
# 🔥 REJECT
# ======================
@category_bp.route("/reject/<id>", methods=["POST"])
@login_required
@permission_required('categories')
def reject(id):
    res = reject_category(id)
    log_action(current_user.id, "reject", "category", id)
    return jsonify(res)