from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
from app.utils.auth import role_required
from app.utils.db import get_db

audit_bp = Blueprint("audit", __name__, url_prefix="/audit")

@audit_bp.route("/page")
@login_required
@role_required(["admin", "kepala_sekolah"])
def page():
    return render_template("audit/index.html")

@audit_bp.route("/", methods=["GET"])
@login_required
@role_required(["admin", "kepala_sekolah"])
def get_all():
    db = get_db()
    logs = list(db.audit_logs.find().sort("timestamp", -1).limit(200))
    for log in logs:
        log["_id"] = str(log["_id"])
        if log.get("timestamp"):
            log["timestamp"] = log["timestamp"].isoformat()
    return jsonify(logs)
