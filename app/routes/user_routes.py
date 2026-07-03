from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.services.user_service import (
    get_all_users, get_all_roles, add_user, delete_user, add_role,
    edit_role, delete_role, edit_user, MENU_PERMISSIONS
)
from app.utils.auth import permission_required

user_bp = Blueprint('user', __name__, url_prefix='/users')

@user_bp.route('/', methods=['GET'])
@login_required
@permission_required('users')
def management_page():
    users = get_all_users()
    roles = get_all_roles()

    from app.utils.db import get_db
    db = get_db()
    classes = list(db.classes.find().sort([("grade", 1), ("section", 1)]))
    students = list(db.students.find().sort("name", 1))

    return render_template(
        'users/management.html',
        users=users, roles=roles, classes=classes, students=students,
        menu_permissions=MENU_PERMISSIONS
    )

@user_bp.route('/add', methods=['POST'])
@login_required
@permission_required('users')
def add_user_route():
    data = request.json
    success, message = add_user(
        data.get('username'), 
        data.get('password'), 
        data.get('role_code'), 
        assignments=data.get('assignments', []),
        student_id=data.get('student_id')
    )
    if success:
        return jsonify({"success": True, "message": message})
    return jsonify({"success": False, "message": message}), 400

@user_bp.route('/edit/<user_id>', methods=['PUT'])
@login_required
@permission_required('users')
def edit_user_route(user_id):
    data = request.json
    success, message = edit_user(
        user_id,
        data.get('role_code'),
        data.get('assignments', []),
        username=data.get('username'),
        password=data.get('password'),
        student_id=data.get('student_id')
    )
    if success:
        return jsonify({"success": True, "message": message})
    return jsonify({"success": False, "message": message}), 400

@user_bp.route('/delete/<user_id>', methods=['DELETE'])
@login_required
@permission_required('users')
def delete_user_route(user_id):
    success, message = delete_user(user_id)
    if success:
        return jsonify({"success": True, "message": message})
    return jsonify({"success": False, "message": message}), 400

@user_bp.route('/roles/add', methods=['POST'])
@login_required
@permission_required('users')
def add_role_route():
    data = request.json
    success, message = add_role(
        data.get('name'),
        data.get('code'),
        data.get('description'),
        menus=data.get('menus', [])
    )
    if success:
        return jsonify({"success": True, "message": message})
    return jsonify({"success": False, "message": message}), 400

@user_bp.route('/roles/edit/<role_id>', methods=['PUT'])
@login_required
@permission_required('users')
def edit_role_route(role_id):
    data = request.json
    success, message = edit_role(
        role_id,
        data.get('name'),
        data.get('description'),
        data.get('menus', [])
    )
    if success:
        return jsonify({"success": True, "message": message})
    return jsonify({"success": False, "message": message}), 400

@user_bp.route('/roles/delete/<role_id>', methods=['DELETE'])
@login_required
@permission_required('users')
def delete_role_route(role_id):
    success, message = delete_role(role_id)
    if success:
        return jsonify({"success": True, "message": message})
    return jsonify({"success": False, "message": message}), 400
