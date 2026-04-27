from flask import Blueprint, request, jsonify, render_template
from app.services.category_service import *
from app.utils.db import get_db

category_bp = Blueprint("category", __name__, url_prefix="/categories")


# ======================
# 🔥 PAGE
# ======================
@category_bp.route("/page")
def page():
    return render_template("category/index.html")


# ======================
# 🔥 GET ALL CATEGORY (RESMI)
# ======================
@category_bp.route("/all", methods=["GET"])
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
def pending():
    return jsonify(get_pending_categories())


# ======================
# 🔥 ADD CATEGORY (MASUK PENDING)
# ======================
@category_bp.route("/add", methods=["POST"])
def add():
    data = request.json
    name = data.get("name")
    points = data.get("points")

    if not name:
        return jsonify({"error": "Nama wajib diisi"}), 400

    if points is None:
        return jsonify({"error": "Point wajib diisi"}), 400

    return jsonify(add_category(name, points))

# ======================
# 🔥 APPROVE
# ======================
@category_bp.route("/approve/<id>", methods=["POST"])
def approve(id):
    return jsonify(approve_category(id))


# ======================
# 🔥 REJECT
# ======================
@category_bp.route("/reject/<id>", methods=["POST"])
def reject(id):
    return jsonify(reject_category(id))