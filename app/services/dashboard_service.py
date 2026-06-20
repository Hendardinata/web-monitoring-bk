from app.utils.db import get_db
from app.services.ml_service import run_clustering
from app.services.recommendation_service import RecommendationService


def get_summary():
    db = get_db()

    risk = {
        "Aman": db.students.count_documents({"ml_risk": "Aman"}),
        "Perhatian": db.students.count_documents({"ml_risk": "Perhatian"}),
        "Risiko Tinggi": db.students.count_documents({"ml_risk": "Risiko Tinggi"})
    }

    return {
        "total_students": db.students.count_documents({}),
        "risk_distribution": risk,
        "anomaly_count": db.students.count_documents({"ml_anomaly": True})
    }


def get_dashboard_kpi():
    s = get_summary()
    r = s["risk_distribution"]

    return {
        "total": s["total_students"],
        "aman": r["Aman"],
        "perhatian": r["Perhatian"],
        "tinggi": r["Risiko Tinggi"],
        "anomaly": s["anomaly_count"]
    }


def run_ml_dashboard():
    # generate recommendation output (FOR FRONTEND)
    # Note: RecommendationService().generate() internally calls run_clustering()
    return RecommendationService().generate()

def get_full_dashboard():
    return {
        "summary": get_summary()
    }