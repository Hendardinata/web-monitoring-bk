from app.utils.db import get_db
from werkzeug.security import generate_password_hash
from bson import ObjectId
from datetime import datetime

BUILT_IN_ROLES = ['admin', 'guru_bk', 'kepala_sekolah', 'siswa', 'orang_tua']

MENU_PERMISSIONS = [
    {"code": "dashboard", "label": "Dashboard"},
    {"code": "students", "label": "Data Siswa"},
    {"code": "cases", "label": "Kasus (Cases)"},
    {"code": "counseling", "label": "Konseling"},
    {"code": "documents", "label": "Dokumentasi & Surat"},
    {"code": "categories", "label": "Kategori"},
    {"code": "classes", "label": "Kelas"},
    {"code": "audit", "label": "Audit Log"},
    {"code": "users", "label": "Pengaturan Pengguna"},
    {"code": "ml_detection", "label": "Deteksi ML"},
]

def seed_default_roles():
    db = get_db()
    default_roles = [
        {"name": "Admin", "code": "admin", "description": "Administrator sistem dengan akses penuh"},
        {"name": "Guru BK", "code": "guru_bk", "description": "Guru Bimbingan dan Konseling"},
        {"name": "Kepala Sekolah", "code": "kepala_sekolah", "description": "Kepala Sekolah (Read-Only)"},
        {"name": "Siswa", "code": "siswa", "description": "Akun Siswa"},
        {"name": "Orang Tua", "code": "orang_tua", "description": "Akun Orang Tua"}
    ]
    
    for role in default_roles:
        existing = db.roles.find_one({"code": role["code"]})
        if not existing:
            role["created_at"] = datetime.utcnow()
            db.roles.insert_one(role)

def get_all_roles():
    seed_default_roles()
    db = get_db()
    roles = list(db.roles.find().sort("name", 1))

    perms_by_role = {p["role"]: p.get("menus", []) for p in db.permissions.find()}
    for role in roles:
        role["menus"] = perms_by_role.get(role["code"], [])

    return roles

def add_role(name, code, description, menus=None):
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

    db.permissions.insert_one({
        "role": code,
        "menus": menus or []
    })
    return True, "Role berhasil ditambahkan"

def edit_role(role_id, name, description, menus):
    db = get_db()
    try:
        role = db.roles.find_one({"_id": ObjectId(role_id)})
        if not role:
            return False, "Role tidak ditemukan"

        db.roles.update_one(
            {"_id": ObjectId(role_id)},
            {"$set": {"name": name, "description": description}}
        )

        db.permissions.update_one(
            {"role": role["code"]},
            {"$set": {"menus": menus or []}},
            upsert=True
        )
        return True, "Role berhasil diperbarui"
    except Exception as e:
        return False, str(e)

def delete_role(role_id):
    db = get_db()
    try:
        # Check if role is assigned to any user
        role = db.roles.find_one({"_id": ObjectId(role_id)})
        if not role:
            return False, "Role tidak ditemukan"

        if role["code"] in BUILT_IN_ROLES:
            return False, "Role bawaan sistem tidak dapat dihapus"

        if db.users.find_one({"role": role["code"]}):
            return False, "Tidak dapat menghapus role karena masih digunakan oleh pengguna"

        db.roles.delete_one({"_id": ObjectId(role_id)})
        db.permissions.delete_one({"role": role["code"]})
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
        "assignments": kwargs.get('assignments', []),
        "student_id": kwargs.get('student_id')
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

def edit_user(user_id, role_code, assignments, username=None, password=None, student_id=None):
    db = get_db()
    try:
        user = db.users.find_one({"_id": ObjectId(user_id)})
        if not user:
            return False, "Pengguna tidak ditemukan"

        # Prevent stripping admin role from the last remaining admin
        if user["role"] == "admin" and role_code != "admin":
            admin_count = db.users.count_documents({"role": "admin"})
            if admin_count <= 1:
                return False, "Tidak dapat mengubah role satu-satunya Admin"

        update_data = {
            "role": role_code,
            "assignments": assignments
        }

        if student_id is not None:
            update_data["student_id"] = student_id

        if username:
            username = username.strip()
            if username != user["username"]:
                if db.users.find_one({"username": username, "_id": {"$ne": ObjectId(user_id)}}):
                    return False, "Username sudah digunakan"
                update_data["username"] = username

        if password:
            update_data["password"] = generate_password_hash(password)

        db.users.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
        return True, "Pengguna berhasil diperbarui"
    except Exception as e:
        return False, str(e)
