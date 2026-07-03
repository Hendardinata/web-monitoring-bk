from datetime import datetime

def student_schema(data):
    return {
        "nis": data.get("nis"),
        "name": data.get("name"),
        "class": data.get("class"),

        # ======================
        # 🔥 DATA PRIBADI
        # ======================
        "tempat_lahir": data.get("tempat_lahir", ""),
        "tanggal_lahir": data.get("tanggal_lahir", ""),
        "alamat": data.get("alamat", ""),

        # ======================
        # 🔥 KONTAK
        # ======================
        "email": data.get("email", ""),
        "parent_email": data.get("parent_email", ""),
        "parent_contact": data.get("parent_contact", ""),

        # ======================
        # 🔥 STATISTIK
        # ======================
        "total_points": 0,
        "total_cases": 0,
        "total_counseling": 0,

        # ======================
        # 🔥 RISK (RULE BASED)
        # ======================
        "risk_level": "Aman",

        # ======================
        # 🔥 EMAIL SYSTEM
        # ======================
        "email_notification_ready": False,
        "last_notified_level": "Aman",
        "email_sent_at": None,

        # ======================
        # 🔥 META
        # ======================
        "created_at": datetime.utcnow()
    }