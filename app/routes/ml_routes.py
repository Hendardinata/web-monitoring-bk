from flask import Blueprint, jsonify
from app.services.ml_service import run_clustering
from app.utils.auth import permission_required
from flask_login import login_required, current_user
from app.services.audit_service import log_action

ml_bp = Blueprint("ml", __name__, url_prefix="/ml")


# =========================
# RUN FULL ML PIPELINE
# =========================
@ml_bp.route("/run")
@login_required
@permission_required('ml_detection')
def run_ml():
    result = run_clustering()
    log_action(current_user.id, "run_ml", "system", "ml_pipeline")
    return jsonify({
        "message": "ML executed successfully",
        "data": result
    })