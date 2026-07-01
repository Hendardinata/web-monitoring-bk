from flask import Blueprint, request, jsonify, render_template
from app.services.student_service import create_student, get_all_students, get_student_by_id, delete_student, update_student, get_student_detail
from app.utils.auth import admin_required, role_required, guru_bk_or_admin_required
from flask_login import login_required, current_user
from app.services.audit_service import log_action

student_bp = Blueprint("student", __name__, url_prefix="/students")

@student_bp.route("/", methods=["POST"])
@login_required
@guru_bk_or_admin_required
def create():
    data = request.json
    result, status = create_student(data)
    if status == 201 and "id" in result:
        log_action(current_user.id, "create", "student", result["id"], {"name": data.get("name")})
    return jsonify(result), status

@student_bp.route("/create-page")
@login_required
def create_page():
    return render_template("students/create.html")


@student_bp.route("/", methods=["GET"])
@login_required
def get_all():
    return jsonify(get_all_students(current_user))


@student_bp.route("/<id>", methods=["GET"])
@login_required
def get_one(id):
    student = get_student_by_id(id)

    if not student:
        return {"error": "Not found"}, 404

    return jsonify(student)


@student_bp.route("/<id>", methods=["DELETE"])
@login_required
@admin_required
def delete(id):
    res = delete_student(id)
    log_action(current_user.id, "delete", "student", id)
    return jsonify(res)

@student_bp.route("/<id>", methods=["PUT"])
@login_required
@guru_bk_or_admin_required
def update(id):
    data = request.json
    result, status = update_student(id, data)
    if status == 200:
        log_action(current_user.id, "update", "student", id, {"name": data.get("name")})
    return jsonify(result), status

@student_bp.route("/list")
@login_required
def list_page():
    return render_template("students/list.html")

@student_bp.route("/detail/<id>")
@login_required
def detail_page(id):
    return render_template("students/detail.html", student_id=id)

@student_bp.route("/detail-data/<id>")
@login_required
def detail_data(id):
    data = get_student_detail(id)
    return jsonify(data)