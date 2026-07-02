from flask import Blueprint, request, jsonify, render_template
from app.services.case_service import create_case, get_cases
from flask_login import login_required, current_user
from app.services.audit_service import log_action
from app.utils.auth import permission_required

case_bp = Blueprint("case", __name__, url_prefix="/cases")


# =====================
# 🔥 PAGE (FRONTEND)
# =====================
@case_bp.route("/page")
@login_required
@permission_required('cases')
def page():
    return render_template("cases/index.html")


# =====================
# 🔥 CREATE CASE
# =====================
@case_bp.route("/", methods=["POST"])
@login_required
@permission_required('cases')
def create():
    data = request.json
    result = create_case(data)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
    
    if "id" in result:
        log_action(current_user.id, "create", "case", result["id"], {"student_id": data.get("student_id")})
        
    return jsonify(result)


# =====================
# 🔥 GET ALL CASES
# =====================
@case_bp.route("/", methods=["GET"])
@login_required
@permission_required('cases')
def get_all():
    return jsonify(get_cases(current_user))
