import numpy as np
from datetime import datetime, timedelta
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from bson import ObjectId
from app.utils.db import get_db


# =========================
# CONFIG
# =========================
KMEANS_K = 3
DBSCAN_EPS = 1.8
DBSCAN_MIN_SAMPLES = 4


# =========================
# FEATURE EXTRACTION
# =========================
def extract_features():
    db = get_db()

    students = list(db.students.find())
    logs = list(db.point_logs.find())

    now = datetime.utcnow()
    last_7d = now - timedelta(days=7)
    last_30d = now - timedelta(days=30)

    # 🔥 GROUP LOG BY STUDENT (OPTIMIZED)
    log_map = {}
    for l in logs:
        sid = l["student_id"]
        log_map.setdefault(sid, []).append(l)

    X = []
    mapping = {}

    # Pre-aggregate active cases per student
    pipeline_cases = [
        {"$match": {"status": {"$in": ["open", "ongoing"]}}},
        {"$group": {"_id": "$student_id", "count": {"$sum": 1}}}
    ]
    active_cases_map = {str(r["_id"]): r["count"] for r in db.cases.aggregate(pipeline_cases)}

    pipeline_counseling = [
        {"$match": {"status": "ongoing"}},
        {"$group": {"_id": "$student_id", "count": {"$sum": 1}}}
    ]
    ongoing_counseling_map = {str(r["_id"]): r["count"] for r in db.counselings.aggregate(pipeline_counseling)}

    for i, s in enumerate(students):
        sid = s["_id"]
        sid_str = str(sid)
        student_logs = log_map.get(sid, [])

        recent_7d = sum(
            l["points"] for l in student_logs if l["date"] >= last_7d
        )

        recent_30d = sum(
            l["points"] for l in student_logs if l["date"] >= last_30d
        )

        active_cases = active_cases_map.get(sid_str, 0)
        ongoing_counseling = ongoing_counseling_map.get(sid_str, 0)

        X.append([
            float(s.get("total_points", 0)),
            float(recent_7d),
            float(recent_30d),
            float(active_cases),
            float(ongoing_counseling)
        ])

        mapping[i] = {"sid": sid_str, "student": s}

    return np.array(X), mapping


# =========================
# ANOMALY OVERRIDE (DOMAIN LOGIC)
# =========================
def apply_override(student, anomaly, features):
    total_points = student.get("total_points", 0)
    recent_30d = features[2]
    active_cases = features[3]

    # 🔥 LOW RISK FILTER
    if total_points <= 20 and recent_30d <= 10 and active_cases == 0:
        return False

    # 🔥 NO ACTIVITY
    if recent_30d == 0:
        return False

    return anomaly


# =========================
# CLUSTER INTERPRETATION
# =========================
def build_cluster_rank(centroids):
    scores = []

    for idx, c in enumerate(centroids):
        # 🔥 WEIGHTED SCORE (DOMAIN-AWARE)
        score = (
            c[0] * 1.0 +   # total points
            c[1] * 1.5 +   # 7d activity
            c[2] * 2.0 +   # 30d activity
            c[3] * 3.0 +   # cases
            c[4] * 3.0     # counseling
        )
        scores.append((idx, score))

    # sort ascending (low risk → high risk)
    scores.sort(key=lambda x: x[1])

    return {
        scores[0][0]: "Aman",
        scores[1][0]: "Perhatian",
        scores[2][0]: "Risiko Tinggi"
    }


# =========================
# MAIN ML PIPELINE
# =========================
def run_clustering():
    db = get_db()

    X, mapping = extract_features()

    if len(X) < 3:
        return []

    # =========================
    # SCALING
    # =========================
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # =========================
    # KMEANS
    # =========================
    kmeans = KMeans(n_clusters=KMEANS_K, random_state=42, n_init=10)
    k_labels = kmeans.fit_predict(X_scaled)

    cluster_rank = build_cluster_rank(kmeans.cluster_centers_)

    # =========================
    # DBSCAN
    # =========================
    dbscan = DBSCAN(eps=DBSCAN_EPS, min_samples=DBSCAN_MIN_SAMPLES)
    d_labels = dbscan.fit_predict(X_scaled)

    results = []

    # =========================
    # LOOP STUDENTS
    # =========================
    for i in range(len(X)):
        sid = mapping[i]["sid"]
        student = mapping[i]["student"]

        if not student:
            continue

        # 🔥 SAFE TYPE CONVERSION
        raw_anomaly = bool(d_labels[i] == -1)
        anomaly = apply_override(student, raw_anomaly, X[i])

        risk = cluster_rank[int(k_labels[i])]

        # =========================
        # SAVE ML RESULT (NO OVERRIDE BUSINESS LOGIC)
        # =========================
        db.students.update_one(
            {"_id": ObjectId(sid)},
            {"$set": {
                "ml_risk": risk,
                "ml_anomaly": anomaly,
                "ml_cluster": int(k_labels[i])
            }}
        )

        results.append({
            "student_id": sid,
            "name": student.get("name"),
            "class": student.get("class"),
            "points": student.get("total_points", 0),
            "risk_level": student.get("risk_level"),  # 🔥 ORIGINAL
            "ml_risk": risk,
            "anomaly": anomaly
        })

    return results