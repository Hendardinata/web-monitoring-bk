from flask import Blueprint, request, jsonify, render_template
from app.services.counseling_service import *

counseling_bp = Blueprint("counseling", __name__, url_prefix="/counseling")

@counseling_bp.route("/page")
def page():
    return render_template("counseling/index.html")

@counseling_bp.route("/", methods=["GET"])
def get_all():
    return jsonify(get_counseling())


@counseling_bp.route("/", methods=["POST"])
def create():
    data = request.json
    return jsonify(create_counseling(data))


@counseling_bp.route("/complete/<id>", methods=["POST"])
def complete(id):
    return jsonify(complete_counseling(id))

@counseling_bp.route("/cancel/<id>", methods=["POST"])
def cancel(id):
    return jsonify(cancel_counseling(id))