from datetime import datetime

def document_schema(data):
    return {
        "title": data.get("title"),
        "file_name": data.get("file_name"),
        "file_path": data.get("file_path"),
        "file_type": data.get("file_type"),
        "uploaded_by": data.get("uploaded_by"),
        "category": data.get("category", "Umum"),
        
        # 🔥 RELASI
        "case_id": data.get("case_id"),
        "counseling_id": data.get("counseling_id"),
        
        "created_at": datetime.utcnow()
    }