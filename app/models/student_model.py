from datetime import datetime

def student_schema(data):
    return {
        "nis": data.get("nis"),
        "name": data.get("name"),
        "class": data.get("class"),
        "parent_contact": data.get("parent_contact", ""),
        "total_points": 0,        
        "total_cases": 0,
        "total_counseling": 0,
        "risk_level": "Aman",
        "created_at": datetime.utcnow()
    }