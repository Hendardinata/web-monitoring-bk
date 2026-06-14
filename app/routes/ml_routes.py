from flask import Blueprint, jsonify
from app.services.ml_service import run_clustering

ml_bp = Blueprint("ml", __name__, url_prefix="/ml")


# =========================
# RUN FULL ML PIPELINE
# =========================
@ml_bp.route("/run")
def run_ml():
    result = run_clustering()
    return jsonify({
        "message": "ML executed successfully",
        "data": result
    })