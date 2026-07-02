from bson import ObjectId

class Grade:
    def __init__(self, grade_data):
        self.id = str(grade_data.get("_id", ""))
        self.name = grade_data.get("name", "")

    def to_dict(self):
        return {
            "name": self.name
        }
