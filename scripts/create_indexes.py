from app import create_app
from app.utils.db import get_db

app = create_app()

with app.app_context():
    db = get_db()
    
    print("Creating indexes...")
    
    db.students.create_index("nis", unique=True)
    db.cases.create_index("student_id")
    db.cases.create_index("status")
    db.counselings.create_index("student_id")
    db.counselings.create_index([("status", 1), ("deadline", 1)])
    db.point_logs.create_index([("student_id", 1), ("date", 1)])
    db.documents.create_index("case_id")
    db.documents.create_index("counseling_id")
    db.audit_logs.create_index([("timestamp", -1)])
    
    print("Done!")
