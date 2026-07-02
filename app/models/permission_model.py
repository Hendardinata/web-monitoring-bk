from bson import ObjectId

class Permission:
    def __init__(self, permission_data):
        self.id = str(permission_data.get("_id", ""))
        self.role = permission_data.get("role", "")
        self.menus = permission_data.get("menus", [])

    def to_dict(self):
        return {
            "role": self.role,
            "menus": self.menus
        }
