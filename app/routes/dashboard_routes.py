from flask import Blueprint, jsonify, render_template
from flask_login import login_required
from app.services.dashboard_service import run_ml_dashboard, get_dashboard_kpi, get_dashboard_trend

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/", endpoint="index")
@login_required
def dashboard_page():
    return render_template("dashboard/index.html")


@dashboard_bp.route("/run-ml")
@login_required
def run_ml():
    return jsonify(run_ml_dashboard())


@dashboard_bp.route("/kpi")
@login_required
def kpi():
    return jsonify(get_dashboard_kpi())

@dashboard_bp.route("/trend")
@login_required
def trend():
    return jsonify(get_dashboard_trend())