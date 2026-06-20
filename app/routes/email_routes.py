from flask import Blueprint, jsonify
from app.services.email_service import send_warning_email

email_bp = Blueprint("email", __name__)

@email_bp.route("/send-email/<student_id>", methods=["POST"])
def send_email_route(student_id):
    result = send_warning_email(student_id)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
    return jsonify(result)