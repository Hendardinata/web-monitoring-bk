import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.db import get_db

db = get_db()
users = list(db.users.find())
with open("debug_users.txt", "w") as f:
    for u in users:
        f.write(f"{u.get('username')} | {u.get('role')} | {u.get('password')}\n")
print("Done")
