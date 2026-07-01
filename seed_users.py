import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.utils.db import get_db
from werkzeug.security import generate_password_hash

app = create_app()

def seed_users():
    with app.app_context():
        db = get_db()
        
        users_to_create = [
            {
                "username": "admin",
                "role": "admin",
                "assignments": []
            },
            {
                "username": "kepsek",
                "role": "kepala_sekolah",
                "assignments": []
            },
            {
                "username": "gurubk_7",
                "role": "guru_bk",
                "assignments": ["7A", "7B"]
            },
            {
                "username": "gurubk_8",
                "role": "guru_bk",
                "assignments": ["8A", "8B"]
            },
            {
                "username": "gurubk_9",
                "role": "guru_bk",
                "assignments": ["9A", "9B"]
            }
        ]
        
        for u in users_to_create:
            if not db.users.find_one({"username": u["username"]}):
                db.users.insert_one({
                    "username": u["username"],
                    "password": generate_password_hash("password123"), # Default password
                    "role": u["role"],
                    "assignments": u["assignments"]
                })
                print(f"Created user: {u['username']} (Role: {u['role']})")
            else:
                # Update assignments if already exists
                db.users.update_one(
                    {"username": u["username"]},
                    {"$set": {"assignments": u["assignments"], "role": u["role"]}}
                )
                print(f"Updated user: {u['username']}")
                
        print("Done seeding users. Default password is 'password123'")

if __name__ == "__main__":
    seed_users()
