from bson import ObjectId

class ClassModel:
    def __init__(self, class_data):
        self.id = str(class_data.get("_id", ""))
        self.grade = class_data.get("grade", "")
        self.section = class_data.get("section", "")
        self.name = class_data.get("name", f"{self.grade}{self.section}")

    def to_dict(self):
        return {
            "grade": self.grade,
            "section": self.section,
            "name": self.name
        }
