from app import create_app
from app.utils.db import get_db
from bson import ObjectId

app = create_app()

with app.app_context():
    db = get_db()

    for c in db.counselings.find():
        sid = c.get("student_id")

        if isinstance(sid, str):
            try:
                db.counselings.update_one(
                    {"_id": c["_id"]},
                    {"$set": {"student_id": ObjectId(sid)}}
                )
                print(f"Updated {c['_id']}")
            except Exception as e:
                print(f"ERROR {c['_id']}: {e}")

    print("DONE")