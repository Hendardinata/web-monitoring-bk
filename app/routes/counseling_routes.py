from flask import Blueprint, request, jsonify, render_template
from app.services.counseling_service import create_counseling, get_counseling, complete_counseling, cancel_counseling, approve_counseling
from flask_login import login_required, current_user
from app.services.audit_service import log_action
from app.utils.auth import permission_required

counseling_bp = Blueprint("counseling", __name__, url_prefix="/counseling")

@counseling_bp.route("/page")
@login_required
@permission_required('counseling')
def page():
    return render_template("counseling/index.html")

@counseling_bp.route("/", methods=["GET"])
@login_required
@permission_required('counseling')
def get_all():
    return jsonify(get_counseling(current_user))


@counseling_bp.route("/", methods=["POST"])
@login_required
@permission_required('counseling')
def create():
    data = request.json
    result = create_counseling(data)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
    
    if "id" in result:
        log_action(current_user.id, "create", "counseling", result["id"], {"student_id": data.get("student_id")})
        
    return jsonify(result)


@counseling_bp.route("/complete/<id>", methods=["POST"])
@login_required
@permission_required('counseling')
def complete(id):
    result = complete_counseling(id)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
        
    log_action(current_user.id, "complete", "counseling", id)
    return jsonify(result)

@counseling_bp.route("/approve/<id>", methods=["POST"])
@login_required
@permission_required('counseling')
def approve(id):
    data = request.json if request.is_json else None
    result = approve_counseling(id, data)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
        
    log_action(current_user.id, "approve", "counseling", id)
    return jsonify(result)

@counseling_bp.route("/cancel/<id>", methods=["POST"])
@login_required
@permission_required('counseling')
def cancel(id):
    result = cancel_counseling(id)
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]
        
    log_action(current_user.id, "cancel", "counseling", id)
    return jsonify(result)

@counseling_bp.route("/calendar")
@login_required
@permission_required('counseling')
def calendar_page():
    return render_template("counseling/calendar.html")

@counseling_bp.route("/calendar-events", methods=["GET"])
@login_required
@permission_required('counseling')
def get_calendar_events():
    from app.utils.db import get_db
    db = get_db()
    events = []
    
    # Base query for guru_bk
    student_ids = []
    if current_user.role == 'guru_bk' and current_user.assignments:
        students = list(db.students.find({"class": {"$in": current_user.assignments}}, {"_id": 1}))
        student_ids = [s["_id"] for s in students]

    # 1. Jadwal Konseling
    query_counseling = {}
    if student_ids:
        query_counseling["student_id"] = {"$in": student_ids}

    counselings = db.counselings.find(query_counseling)
    for c in counselings:
        student = db.students.find_one({"_id": c.get("student_id")})
        student_name = student["name"] if student else "Siswa"
        
        color = "#3b82f6"
        if c.get("status") == "completed": color = "#10b981"
        elif c.get("status") == "canceled": color = "#ef4444"
        
        events.append({
            "id": f"c_{c['_id']}",
            "title": f"Konseling: {student_name}",
            "start": c.get("date").isoformat() if c.get("date") else None,
            "backgroundColor": color,
            "borderColor": color
        })

        if c.get("deadline") and c.get("status") == "ongoing":
            events.append({
                "id": f"cd_{c['_id']}",
                "title": f"Batas Sesi: {student_name}",
                "start": c.get("deadline").isoformat(),
                "backgroundColor": "#f43f5e", # rose color to differentiate from canceled
                "borderColor": "#f43f5e"
            })
        
    # 2. Deadline Surat (Documents)
    query_doc = {"is_active": True}
    if student_ids:
        query_doc["student_id"] = {"$in": student_ids}
        
    docs = db.documents.find(query_doc)
    for d in docs:
        if d.get("deadline"):
            student = db.students.find_one({"_id": d.get("student_id")})
            student_name = student["name"] if student else "Siswa"
            
            color = "#f59e0b"
            if d.get("status") == "Terkonfirmasi": color = "#10b981"
            
            events.append({
                "id": f"d_{d['_id']}",
                "title": f"Surat: {d.get('title')} ({student_name})",
                "start": d.get("deadline").isoformat(),
                "backgroundColor": color,
                "borderColor": color
            })
            
    return jsonify(events)