import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "bk_monitoring")

def seed_master_data():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    print("Seeding Roles...")
    db.roles.delete_many({})
    roles = [
        {"name": "admin", "display_name": "Administrator"},
        {"name": "kepala_sekolah", "display_name": "Kepala Sekolah"},
        {"name": "guru_bk", "display_name": "Guru BK"}
    ]
    db.roles.insert_many(roles)
    print("Roles seeded.")

    print("Seeding Grades...")
    db.grades.delete_many({})
    grades = [
        {"name": "7"},
        {"name": "8"},
        {"name": "9"}
    ]
    db.grades.insert_many(grades)
    print("Grades seeded.")

    print("Seeding Permissions...")
    db.permissions.delete_many({})
    permissions = [
        {
            "role": "admin",
            "menus": [
                "dashboard",
                "students",
                "users",
                "cases",
                "classes",
                "settings",
                "documents",
                "categories",
                "audit",
                "ml_detection",
                "points",
                "counseling"
            ]
        },
        {
            "role": "kepala_sekolah",
            "menus": [
                "dashboard",
                "students",
                "cases",
                "documents",
                "points",
                "counseling"
            ]
        },
        {
            "role": "guru_bk",
            "menus": [
                "dashboard",
                "students",
                "cases",
                "documents",
                "points",
                "counseling"
            ]
        }
    ]
    db.permissions.insert_many(permissions)
    print("Permissions seeded.")

    # Optionally seed some classes if empty
    if db.classes.count_documents({}) == 0:
        print("Seeding Classes...")
        classes = [
            {"grade": "7", "section": "A", "name": "7A"},
            {"grade": "7", "section": "B", "name": "7B"},
            {"grade": "8", "section": "A", "name": "8A"},
            {"grade": "9", "section": "A", "name": "9A"}
        ]
        db.classes.insert_many(classes)
        print("Classes seeded.")

    print("Seeding complete.")

if __name__ == "__main__":
    seed_master_data()
