from flask import Blueprint, jsonify
from app.services.ml_service import run_full_ml
from app.services.recommendation_service import run_recommendation

ml_bp = Blueprint("ml", __name__)


@ml_bp.route("/ml/run", methods=["POST"])
def run_ml():
    try:
        result = run_full_ml()
        return jsonify(result)
    except Exception as e:
        print("❌ ERROR ML:", e)
        return jsonify({"error": str(e)}), 500


@ml_bp.route("/ml/recommendation", methods=["POST"])
def recommendation():
    try:
        result = run_recommendation()
        return jsonify(result)
    except Exception as e:
        print("❌ ERROR RECOMMENDATION:", e)
        return jsonify({"error": str(e)}), 500