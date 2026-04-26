from flask import Blueprint, request, jsonify, render_template
from app.services.case_service import *

case_bp = Blueprint("case", __name__, url_prefix="/cases")


# =====================
# 🔥 PAGE (FRONTEND)
# =====================
@case_bp.route("/page")
def page():
    return render_template("cases/index.html")


# =====================
# 🔥 CREATE CASE
# =====================
@case_bp.route("/", methods=["POST"])
def create():
    data = request.json
    result = create_case(data)
    return jsonify(result)


# =====================
# 🔥 GET ALL CASES
# =====================
@case_bp.route("/", methods=["GET"])
def get_all():
    return jsonify(get_cases())
