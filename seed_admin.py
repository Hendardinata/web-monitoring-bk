import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.utils.db import get_db
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db = get_db()
    
    # Check if admin already exists
    if db.users.find_one({"username": "admin"}):
        print("Admin user already exists.")
    else:
        password = input("Enter password for admin user: ")
        if not password:
            print("Password cannot be empty.")
        else:
            db.users.insert_one({
                "username": "admin",
                "password": generate_password_hash(password),
                "role": "admin"
            })
            print("Admin user created successfully.")
