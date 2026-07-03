from flask_login import UserMixin
from bson import ObjectId

class User(UserMixin):
    def __init__(self, user_data, permissions=None):
        self.id = str(user_data["_id"])
        self.username = user_data["username"]
        self.role = user_data.get("role", "admin")
        self.assignments = user_data.get("assignments", [])  # For Guru BK (list of classes)
        self.student_id = user_data.get("student_id")  # For Orang Tua
        self.permissions = permissions or []

    def has_permission(self, menu_code):
        if self.role == 'admin':
            return True
        return menu_code in self.permissions
