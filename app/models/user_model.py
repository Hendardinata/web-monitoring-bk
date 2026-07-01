from flask_login import UserMixin
from bson import ObjectId

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data["_id"])
        self.username = user_data["username"]
        self.role = user_data.get("role", "admin")
        self.assignments = user_data.get("assignments", [])  # For Guru BK (list of classes)
