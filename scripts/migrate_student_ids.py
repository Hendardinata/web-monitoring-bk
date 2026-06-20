from app import create_app
from app.utils.db import get_db
from bson import ObjectId

app = create_app()

with app.app_context():
    db = get_db()
    
    print("Migrating student_id to ObjectId in point_logs...")
    updated = 0
    
    for log in db.point_logs.find():
        if isinstance(log.get("student_id"), str):
            try:
                db.point_logs.update_one(
                    {"_id": log["_id"]},
                    {"$set": {"student_id": ObjectId(log["student_id"])}}
                )
                updated += 1
            except Exception as e:
                print(f"Error updating log {log['_id']}: {e}")
                
    print(f"Done! Updated {updated} point_logs records.")
