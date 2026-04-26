from flask import Blueprint, request, jsonify
from app.services.category_service import *

category_bp = Blueprint("category", __name__, url_prefix="/categories")


@category_bp.route("/pending", methods=["GET"])
def pending():
    return jsonify(get_pending_categories())


@category_bp.route("/approve/<id>", methods=["POST"])
def approve(id):
    return jsonify(approve_category(id))


@category_bp.route("/reject/<id>", methods=["POST"])
def reject(id):
    return jsonify(reject_category(id))