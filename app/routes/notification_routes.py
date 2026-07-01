from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
from app.utils.db import get_db
from bson import ObjectId

notification_bp = Blueprint("notifications", __name__, url_prefix="/notifications")

@notification_bp.route("/page")
@login_required
def page():
    return render_template("notifications/index.html")

@notification_bp.route("/", methods=["GET"])
@login_required
def get_all():
    db = get_db()
    notifs = list(db.notifications.find({
        "$or": [
            {"user_id": current_user.id},
            {"user_id": None}
        ]
    }).sort("timestamp", -1))
    
    for n in notifs:
        n["_id"] = str(n["_id"])
        if n.get("timestamp"):
            n["timestamp"] = n["timestamp"].isoformat()
            
    return jsonify(notifs)

@notification_bp.route("/read/<id>", methods=["POST"])
@login_required
def mark_read(id):
    db = get_db()
    db.notifications.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"is_read": True}}
    )
    return jsonify({"success": True})

@notification_bp.route("/read-all", methods=["POST"])
@login_required
def mark_all_read():
    db = get_db()
    db.notifications.update_many(
        {
            "is_read": False,
            "$or": [
                {"user_id": current_user.id},
                {"user_id": None}
            ]
        },
        {"$set": {"is_read": True}}
    )
    return jsonify({"success": True})
