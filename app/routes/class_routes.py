from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.utils.db import get_db
from bson import ObjectId
from app.utils.auth import permission_required

class_bp = Blueprint('class', __name__, url_prefix='/classes')

@class_bp.route('/', methods=['GET'])
@login_required
@permission_required('classes')
def management_page():
    db = get_db()
    classes_cursor = db.classes.find().sort([("grade", 1), ("section", 1)])
    classes = list(classes_cursor)
    
    grades_cursor = db.grades.find().sort("name", 1)
    grades = list(grades_cursor)
    
    return render_template('classes/management.html', classes=classes, grades=grades)

@class_bp.route('/add', methods=['POST'])
@login_required
@permission_required('classes')
def add_class_route():
    data = request.json
    grade = data.get('grade')
    section = data.get('section')
    
    if not grade or not section:
        return jsonify({"success": False, "message": "Grade and section are required"}), 400
        
    name = f"{grade}{section}"
    db = get_db()
    
    if db.classes.find_one({"name": name}):
        return jsonify({"success": False, "message": f"Class {name} already exists"}), 400
        
    db.classes.insert_one({
        "grade": grade,
        "section": section,
        "name": name
    })
    
    return jsonify({"success": True, "message": "Class added successfully"})

@class_bp.route('/edit/<class_id>', methods=['PUT'])
@login_required
@permission_required('classes')
def edit_class_route(class_id):
    data = request.json
    grade = data.get('grade')
    section = data.get('section')
    
    if not grade or not section:
        return jsonify({"success": False, "message": "Grade and section are required"}), 400
        
    name = f"{grade}{section}"
    db = get_db()
    
    existing = db.classes.find_one({"name": name, "_id": {"$ne": ObjectId(class_id)}})
    if existing:
        return jsonify({"success": False, "message": f"Class {name} already exists"}), 400
        
    db.classes.update_one(
        {"_id": ObjectId(class_id)},
        {"$set": {"grade": grade, "section": section, "name": name}}
    )
    
    return jsonify({"success": True, "message": "Class updated successfully"})

@class_bp.route('/delete/<class_id>', methods=['DELETE'])
@login_required
@permission_required('classes')
def delete_class_route(class_id):
    db = get_db()
    result = db.classes.delete_one({"_id": ObjectId(class_id)})
    if result.deleted_count > 0:
        return jsonify({"success": True, "message": "Class deleted successfully"})
    return jsonify({"success": False, "message": "Class not found"}), 404
