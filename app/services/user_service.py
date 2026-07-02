from app.utils.db import get_db
from werkzeug.security import generate_password_hash
from bson import ObjectId
from datetime import datetime

def seed_default_roles():
    db = get_db()
    default_roles = [
        {"name": "Admin", "code": "admin", "description": "Administrator sistem dengan akses penuh"},
        {"name": "Guru BK", "code": "guru_bk", "description": "Guru Bimbingan dan Konseling"},
        {"name": "Kepala Sekolah", "code": "kepala_sekolah", "description": "Kepala Sekolah (Read-Only)"}
    ]
    
    for role in default_roles:
        existing = db.roles.find_one({"code": role["code"]})
        if not existing:
            role["created_at"] = datetime.utcnow()
            db.roles.insert_one(role)

def get_all_roles():
    seed_default_roles()
    db = get_db()
    return list(db.roles.find().sort("name", 1))

def add_role(name, code, description):
    db = get_db()
    # Check if role code exists
    if db.roles.find_one({"code": code}):
        return False, "Role dengan kode ini sudah ada"
    
    role = {
        "name": name,
        "code": code,
        "description": description,
        "created_at": datetime.utcnow()
    }
    db.roles.insert_one(role)
    return True, "Role berhasil ditambahkan"

def delete_role(role_id):
    db = get_db()
    try:
        # Check if role is assigned to any user
        role = db.roles.find_one({"_id": ObjectId(role_id)})
        if not role:
            return False, "Role tidak ditemukan"
            
        if db.users.find_one({"role": role["code"]}):
            return False, "Tidak dapat menghapus role karena masih digunakan oleh pengguna"
            
        db.roles.delete_one({"_id": ObjectId(role_id)})
        return True, "Role berhasil dihapus"
    except Exception as e:
        return False, str(e)

def get_all_users():
    db = get_db()
    users = list(db.users.find().sort("username", 1))
    
    # Enrich with role names
    roles = {r["code"]: r["name"] for r in get_all_roles()}
    
    for user in users:
        user["role_name"] = roles.get(user.get("role"), user.get("role", "Unknown"))
        if "assignments" not in user:
            user["assignments"] = []
            
    return users

def add_user(username, password, role_code, **kwargs):
    db = get_db()
    if db.users.find_one({"username": username}):
        return False, "Username sudah digunakan"
        
    user = {
        "username": username,
        "password": generate_password_hash(password),
        "role": role_code,
        "created_at": datetime.utcnow(),
        "assignments": kwargs.get('assignments', [])
    }
    
    db.users.insert_one(user)
    return True, "Pengguna berhasil ditambahkan"

def delete_user(user_id):
    db = get_db()
    try:
        # Prevent deleting the last admin
        user = db.users.find_one({"_id": ObjectId(user_id)})
        if not user:
            return False, "Pengguna tidak ditemukan"
            
        if user["role"] == "admin":
            admin_count = db.users.count_documents({"role": "admin"})
            if admin_count <= 1:
                return False, "Tidak dapat menghapus satu-satunya Admin"
                
        db.users.delete_one({"_id": ObjectId(user_id)})
        return True, "Pengguna berhasil dihapus"
    except Exception as e:
        return False, str(e)

def edit_user(user_id, role_code, assignments):
    db = get_db()
    try:
        user = db.users.find_one({"_id": ObjectId(user_id)})
        if not user:
            return False, "Pengguna tidak ditemukan"
            
        update_data = {
            "role": role_code,
            "assignments": assignments
        }
        
        db.users.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
        return True, "Pengguna berhasil diperbarui"
    except Exception as e:
        return False, str(e)
