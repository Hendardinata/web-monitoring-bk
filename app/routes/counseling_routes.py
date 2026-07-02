from flask import Blueprint, request, jsonify, render_template
from app.services.counseling_service import create_counseling, get_counseling, complete_counseling, cancel_counseling
from flask_login import login_required, current_user
from app.services.audit_service import log_action
from app.utils.auth import permission_required

counseling_bp = Blueprint("counseling", __name__, url_prefix="/counseling")

@counseling_bp.route("/page")
@login_required
@permission_required('counseling')
def page():
    return render_template("counseling/index.html")

@counseling_bp.route("/", methods=["GET"])
@login_required
@permission_required('counseling')
def get_all():
    return jsonify(get_counseling(current_user))


@counseling_bp.route("/", methods=["POST"])
@login_required
@permission_required('counseling')
def create():
    data = request.json
    result = create_counseling(data)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
    
    if "id" in result:
        log_action(current_user.id, "create", "counseling", result["id"], {"student_id": data.get("student_id")})
        
    return jsonify(result)


@counseling_bp.route("/complete/<id>", methods=["POST"])
@login_required
@permission_required('counseling')
def complete(id):
    result = complete_counseling(id)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
        
    log_action(current_user.id, "complete", "counseling", id)
    return jsonify(result)

@counseling_bp.route("/cancel/<id>", methods=["POST"])
@login_required
@permission_required('counseling')
def cancel(id):
    result = cancel_counseling(id)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
        
    log_action(current_user.id, "cancel", "counseling", id)
    return jsonify(result)