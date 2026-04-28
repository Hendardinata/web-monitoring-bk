from datetime import datetime

def student_schema(data):
    return {
        "nis": data.get("nis"),
        "name": data.get("name"),
        "class": data.get("class"),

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
        # 🔥 ML SYSTEM
        # ======================
        "cluster_id": None,
        "risk_level_ml": "Aman",
        "is_anomaly": False,
        "ml_last_updated": None,

        # ======================
        # 🔥 BEHAVIOR TRACKING (LEVEL 4 🔥)
        # ======================
        # menyimpan poin sebelumnya untuk dibandingkan
        "previous_points": 0,

        # hasil analisis: Membaik / Memburuk / Stabil
        "behavior_trend": "Stabil",

        # selisih perubahan poin (previous - current)
        "trend_score": 0,

        # kapan terakhir perubahan poin dianalisis
        "last_points_update": None,

        # counter untuk mendeteksi pola berulang (optional advanced)
        "improvement_streak": 0,
        "worsening_streak": 0,

        # ======================
        # 🔥 RECOMMENDATION SYSTEM
        # ======================
        "priority_score": 0,
        "needs_attention": False,
        "recommended_action": "Aman",
        "last_recommendation_at": None,

        # ======================
        # 🔥 META
        # ======================
        "created_at": datetime.utcnow()
    }