from flask import Blueprint, jsonify, render_template
from app.services.dashboard_service import *

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


# ✅ HALAMAN UTAMA (SERVER RENDER)
@dashboard_bp.route("/")
def index():
    summary = get_summary()
    top_students = get_top_students()

    return render_template(
        "dashboard/index.html",
        summary=summary,
        top_students=top_students
    )


# 🔹 OPTIONAL API (kalau nanti butuh AJAX)
@dashboard_bp.route("/api/summary")
def api_summary():
    return jsonify(get_summary())
