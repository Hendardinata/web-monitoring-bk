from flask import Blueprint, request, jsonify, render_template
from app.services.student_service import *

student_bp = Blueprint("student", __name__, url_prefix="/students")

@student_bp.route("/", methods=["POST"])
def create():
    data = request.json
    result, status = create_student(data)
    return jsonify(result), status

@student_bp.route("/create-page")
def create_page():
    return render_template("students/create.html")


@student_bp.route("/", methods=["GET"])
def get_all():
    return jsonify(get_all_students())


@student_bp.route("/<id>", methods=["GET"])
def get_one(id):
    student = get_student_by_id(id)

    if not student:
        return {"error": "Not found"}, 404

    return jsonify(student)


@student_bp.route("/<id>", methods=["DELETE"])
def delete(id):
    return jsonify(delete_student(id))

@student_bp.route("/<id>", methods=["PUT"])
def update(id):
    data = request.json
    result, status = update_student(id, data)
    return jsonify(result), status

@student_bp.route("/list")
def list_page():
    return render_template("students/list.html")

@student_bp.route("/detail/<id>")
def detail_page(id):
    return render_template("students/detail.html", student_id=id)

@student_bp.route("/detail-data/<id>")
def detail_data(id):
    data = get_student_detail(id)
    return jsonify(data)