from flask import Blueprint, jsonify, render_template
from flask_login import login_required
from app.services.dashboard_service import run_ml_dashboard, get_dashboard_kpi, get_dashboard_trend

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/", endpoint="index")
@login_required
def dashboard_page():
    from flask_login import current_user
    from app.services.dashboard_service import get_today_stats, get_reminders
    today_stats = get_today_stats(current_user)
    reminders = get_reminders(current_user)
    return render_template("dashboard/index.html", today_stats=today_stats, reminders=reminders)

@dashboard_bp.route("/siswa", endpoint="siswa_dashboard")
@login_required
def siswa_dashboard():
    from flask_login import current_user
    from app.services.student_service import get_student_detail
    from flask import redirect, url_for
    
    if current_user.role != "siswa":
        return redirect(url_for("dashboard.index"))
        
    student_data = get_student_detail(current_user.student_id)
    return render_template("dashboard/siswa.html", data=student_data)

@dashboard_bp.route("/request_counseling", methods=["POST"])
@login_required
def request_counseling():
    from flask_login import current_user
    from flask import request
    from app.services.counseling_service import request_counseling_by_student

    if current_user.role != "siswa":
        return jsonify({"error": "Akses ditolak. Hanya siswa yang dapat menggunakan fitur ini."}), 403
    
    data = request.json
    result = request_counseling_by_student(current_user.student_id, data)
    
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
    return jsonify(result)


@dashboard_bp.route("/run-ml")
@login_required
def run_ml():
    return jsonify(run_ml_dashboard())


@dashboard_bp.route("/kpi")
@login_required
def kpi():
    from flask_login import current_user
    return jsonify(get_dashboard_kpi(current_user))

@dashboard_bp.route("/trend")
@login_required
def trend():
    from flask_login import current_user
    return jsonify(get_dashboard_trend(current_user))