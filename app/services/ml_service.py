from app.utils.db import get_db
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from datetime import datetime
import numpy as np
from app.services.recommendation_service import run_recommendation
from app.services.behavior_service import analyze_behavior


# ======================
# 🔥 RULE SOURCE OF TRUTH
# ======================
def sync_rule(points):
    if points <= 20:
        return "Aman"
    elif points <= 50:
        return "Perhatian"
    elif points <= 100:
        return "Risiko Tinggi"
    else:
        return "Kasus Khusus"


# ======================
# FEATURE ENGINEERING
# ======================
def build_features():
    db = get_db()
    students = list(db.students.find())

    X, ids, raw_points = [], [], []

    for s in students:
        total_points = int(s.get("total_points", 0) or 0)
        total_cases = int(s.get("total_cases", 0) or 0)
        total_counseling = int(s.get("total_counseling", 0) or 0)

        avg_points = total_points / total_cases if total_cases else 0

        recovery_score = total_counseling / (total_cases + 1)
        effective_points = total_points * (1 - recovery_score)

        X.append([effective_points, avg_points, recovery_score])
        ids.append(s["_id"])
        raw_points.append(total_points)

    return ids, X, raw_points


def normalize(X):
    scaler = StandardScaler()
    return scaler.fit_transform(X)


def run_kmeans(X):
    model = KMeans(n_clusters=3, random_state=42, n_init=10)
    labels = model.fit_predict(X)
    return model, labels


def run_dbscan(X):
    model = DBSCAN(eps=2.2, min_samples=2)
    labels = model.fit_predict(X)
    return labels


def map_clusters(X_scaled, labels):
    cluster_scores = {}

    for i, label in enumerate(labels):
        cluster_scores.setdefault(label, []).append(X_scaled[i][0])

    avg_scores = {k: np.mean(v) for k, v in cluster_scores.items()}
    sorted_clusters = sorted(avg_scores, key=avg_scores.get)

    return {
        sorted_clusters[0]: "Aman",
        sorted_clusters[1]: "Waspada",
        sorted_clusters[2]: "Bahaya"
    }


# ======================
# MAIN EXECUTOR (FIXED TOTAL)
# ======================
def run_full_ml():
    db = get_db()

    # 🔥 1. BEHAVIOR HARUS DULUAN
    analyze_behavior()

    ids, X, raw_points = build_features()

    if len(X) < 3:
        return {"error": "Data siswa belum cukup"}

    if len(set(tuple(x) for x in X)) == 1:
        return {"error": "Data terlalu homogen"}

    X_scaled = normalize(X)

    kmeans_model, kmeans_labels = run_kmeans(X_scaled)
    dbscan_labels = run_dbscan(X_scaled)

    risk_map = map_clusters(X_scaled, kmeans_labels)

    updated = 0
    anomaly_count = 0

    for i, student_id in enumerate(ids):
        cluster_id = int(kmeans_labels[i])
        risk_ml = str(risk_map.get(cluster_id, "Aman"))
        is_anomaly = bool(dbscan_labels[i] == -1)

        total_points = raw_points[i]

        # ======================
        # 🔥 RULE (SOURCE OF TRUTH)
        # ======================
        rule_risk = sync_rule(total_points)

        # ======================
        # 🔥 OVERRIDE ML LOGIC
        # ======================
        if total_points <= 20:
            risk_ml = "Aman"
            is_anomaly = False
        elif total_points <= 40 and risk_ml == "Bahaya":
            risk_ml = "Waspada"

        if is_anomaly:
            risk_ml = "Bahaya"
            anomaly_count += 1

        # ======================
        # 🔥 SAVE FINAL (FIX UTAMA)
        # ======================
        db.students.update_one(
            {"_id": student_id},
            {
                "$set": {
                    "cluster_id": cluster_id,
                    "risk_level_ml": risk_ml,
                    "risk_level": rule_risk,  # 🔥 FIX UTAMA
                    "is_anomaly": is_anomaly,
                    "ml_last_updated": datetime.utcnow()
                }
            }
        )

        updated += 1

    # 🔥 2. DECISION TERAKHIR
    run_recommendation()

    return {
        "message": "ML berhasil dijalankan",
        "updated": updated,
        "anomaly_detected": anomaly_count
    }