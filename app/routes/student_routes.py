from flask import Blueprint, request, jsonify
from app.services.student_service import *

student_bp = Blueprint("student", __name__, url_prefix="/students")


@student_bp.route("/", methods=["POST"])
def create():
    data = request.json
    result = create_student(data)
    return jsonify(result)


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

from flask import render_template

@student_bp.route("/create-page")
def create_page():
    return render_template("students/create.html")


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