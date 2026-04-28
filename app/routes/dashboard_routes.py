from flask import Blueprint, jsonify, render_template

from app.services.dashboard_service import (
    get_summary,
    get_top_students,
    get_anomaly_count,
    get_risk_distribution,
    get_category_distribution,
    get_case_trend
)

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
def index():
    data = get_top_students()

    print("🔥 DASHBOARD LOAD")
    for d in data:
        print(d.get("name"), d.get("total_points"), d.get("risk_level"))

    return render_template(
        "dashboard/index.html",
        summary=get_summary(),
        top_students=data,
        anomaly_count=get_anomaly_count()
    )


@dashboard_bp.route("/chart-data")
def chart_data():

    risk = get_risk_distribution()
    category = get_category_distribution()
    trend = get_case_trend()

    return jsonify({
        "risk_labels": risk.get("labels", []),
        "risk_values": risk.get("values", []),
        "category_labels": category.get("labels", []),
        "category_values": category.get("values", []),
        "trend_labels": trend.get("labels", []),
        "trend_values": trend.get("values", [])
    })