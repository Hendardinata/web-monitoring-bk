from bson import ObjectId

class Role:
    def __init__(self, role_data):
        self.id = str(role_data.get("_id", ""))
        self.name = role_data.get("name", "")
        self.display_name = role_data.get("display_name", "")

    def to_dict(self):
        return {
            "name": self.name,
            "display_name": self.display_name
        }
