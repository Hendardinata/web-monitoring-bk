from bson import ObjectId
from app.utils.db import get_db
from app.models.category_model import category_schema, pending_category_schema


def add_category(name, points):
    db = get_db()

    existing = db.case_categories.find_one({"name": name})
    if existing:
        return {"message": "Category already exists"}

    pending = db.pending_categories.find_one({"name": name})
    if pending:
        return {"message": "Category already pending"}

    db.pending_categories.insert_one(
        pending_category_schema(name, points)
    )

    return {"message": "Category submitted for approval"}


def get_pending_categories():
    db = get_db()

    data = list(db.pending_categories.find())

    for d in data:
        d["_id"] = str(d["_id"])

    return data


def approve_category(pending_id):
    db = get_db()

    pending = db.pending_categories.find_one({"_id": ObjectId(pending_id)})

    if not pending:
        return {"error": "Not found"}

    name = pending["name"]
    points = pending.get("points", 0)

    result = db.case_categories.insert_one(
        category_schema(name, points)
    )

    category_id = result.inserted_id

    # 🔥 MIGRASI CASE LAMA
    db.cases.update_many(
        {"custom_category": name},
        {
            "$set": {
                "category_id": category_id,
                "points": points  # 🔥 sync point
            }
        }
    )

    db.pending_categories.delete_one({"_id": ObjectId(pending_id)})

    return {"message": "Category approved"}


def reject_category(pending_id):
    db = get_db()

    db.pending_categories.delete_one({"_id": ObjectId(pending_id)})

    return {"message": "Category rejected"}