from flask import Blueprint, jsonify
from flask_login import login_required
from bson import ObjectId
from app.utils.db import get_db
from app.services.point_service import get_point_trend

point_bp = Blueprint("points", __name__, url_prefix="/points")

@point_bp.route("/trend/<student_id>")
@login_required
def trend(student_id):
    return jsonify(get_point_trend(student_id))