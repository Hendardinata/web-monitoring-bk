from flask import Blueprint, jsonify, render_template
from app.services.dashboard_service import *

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


# ======================
# PAGE DASHBOARD
# ======================
@dashboard_bp.route("/")
def index():
    return render_template(
        "dashboard/index.html",
        summary=get_summary(),
        top_students=get_top_students()
    )


# ======================
# 🔥 SINGLE SOURCE OF TRUTH (FIXED)
# ======================
@dashboard_bp.route("/chart-data")
def chart_data():

    risk = get_risk_distribution()
    category = get_category_distribution()
    trend = get_case_trend()

    return jsonify({
        # PIE CHART
        "risk_labels": risk.get("labels", []),
        "risk_values": risk.get("values", []),

        # BAR CHART
        "category_labels": category.get("labels", []),
        "category_values": category.get("values", []),

        # LINE CHART
        "trend_labels": trend.get("labels", []),
        "trend_values": trend.get("values", [])
    })