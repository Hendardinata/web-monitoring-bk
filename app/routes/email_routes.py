from flask import Blueprint, jsonify
from flask_login import login_required
from app.services.email_service import send_warning_email
from app.utils.auth import permission_required

email_bp = Blueprint("email", __name__)

@email_bp.route("/send-email/<student_id>", methods=["POST"])
@login_required
@permission_required('students')
def send_email_route(student_id):
    result = send_warning_email(student_id)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
    return jsonify(result)