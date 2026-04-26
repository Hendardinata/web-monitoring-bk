from app import create_app
from app.utils.db import get_db

app = create_app()

@app.route("/")
def home():
    db = get_db()
    collections = db.list_collection_names()

    return {
        "status": "OK",
        "collections": collections
    }


@app.route("/test-insert")
def test_insert():
    from datetime import datetime
    db = get_db()

    db.students.insert_one({
        "nis": "123",
        "name": "Test User",
        "class": "8A",
        "total_points": 0,
        "created_at": datetime.utcnow()
    })

    return {"message": "Inserted"}


if __name__ == "__main__":
    app.run(debug=True)