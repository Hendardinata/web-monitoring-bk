from flask import Blueprint, jsonify, render_template
from app.services.dashboard_service import run_ml_dashboard, get_dashboard_kpi, get_dashboard_trend

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/", endpoint="index")
def dashboard_page():
    return render_template("dashboard/index.html")


@dashboard_bp.route("/run-ml")
def run_ml():
    return jsonify(run_ml_dashboard())


@dashboard_bp.route("/kpi")
def kpi():
    return jsonify(get_dashboard_kpi())

@dashboard_bp.route("/trend")
def trend():
    return jsonify(get_dashboard_trend())