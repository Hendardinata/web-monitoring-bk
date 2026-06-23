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
# FEATURE EXTRACTION (OPTIMIZED)
# =========================
def extract_features():
    db = get_db()

    students = list(db.students.find())

    now = datetime.utcnow()
    last_7d = now - timedelta(days=7)
    last_30d = now - timedelta(days=30)

    # =============================================
    # 🔥 AGGREGATION PIPELINE: Single Source of Truth
    # Hitung total_points, trend_7d, trend_30d
    # langsung dari point_logs (bukan dari field students)
    # =============================================
    pipeline_points = [
        {"$group": {
            "_id": "$student_id",
            "total_points": {"$sum": "$points"},
            "trend_7d": {
                "$sum": {
                    "$cond": [{"$gte": ["$date", last_7d]}, "$points", 0]
                }
            },
            "trend_30d": {
                "$sum": {
                    "$cond": [{"$gte": ["$date", last_30d]}, "$points", 0]
                }
            }
        }}
    ]
    points_map = {
        str(r["_id"]): {
            "total_points": r["total_points"],
            "trend_7d": r["trend_7d"],
            "trend_30d": r["trend_30d"]
        }
        for r in db.point_logs.aggregate(pipeline_points)
    }

    # Pre-aggregate active cases per student
    pipeline_cases = [
        {"$match": {"status": {"$in": ["open", "ongoing"]}}},
        {"$group": {"_id": "$student_id", "count": {"$sum": 1}}}
    ]
    active_cases_map = {str(r["_id"]): r["count"] for r in db.cases.aggregate(pipeline_cases)}

    # Pre-aggregate ongoing counseling per student
    pipeline_counseling = [
        {"$match": {"status": "ongoing"}},
        {"$group": {"_id": "$student_id", "count": {"$sum": 1}}}
    ]
    ongoing_counseling_map = {str(r["_id"]): r["count"] for r in db.counselings.aggregate(pipeline_counseling)}

    X = []
    mapping = {}

    for i, s in enumerate(students):
        sid = s["_id"]
        sid_str = str(sid)

        pt = points_map.get(sid_str, {"total_points": 0, "trend_7d": 0, "trend_30d": 0})

        total_points = float(pt["total_points"])
        trend_7d = float(pt["trend_7d"])
        trend_30d = float(pt["trend_30d"])
        active_cases = float(active_cases_map.get(sid_str, 0))
        ongoing_counseling = float(ongoing_counseling_map.get(sid_str, 0))

        X.append([
            total_points,
            trend_7d,
            trend_30d,
            active_cases,
            ongoing_counseling
        ])

        mapping[i] = {"sid": sid_str, "student": s}

    return np.array(X), mapping


# =========================
# ANOMALY OVERRIDE (POST PROCESSING)
# =========================
def apply_override(student_data, anomaly, features):
    """
    Business rule untuk memfilter false positive DBSCAN.
    Siswa 'baik' yang kebetulan outlier tidak boleh dianggap anomali berbahaya.
    """
    total_points = features[0]
    trend_7d = features[1]
    trend_30d = features[2]
    active_cases = features[3]

    # 🔥 Override: siswa baik (poin rendah, tidak ada kasus, tidak ada aktivitas baru)
    if total_points <= 20 and trend_30d <= 10 and active_cases == 0:
        return False

    # 🔥 Override: tidak ada aktivitas sama sekali dalam 30 hari terakhir
    if trend_30d == 0:
        return False

    return anomaly


# =========================
# CLUSTER INTERPRETATION (INVERSE TRANSFORM)
# =========================
def build_cluster_rank(centroids, scaler):
    """
    Hitung ranking cluster menggunakan centroid yang sudah
    di-inverse_transform ke nilai asli, lalu terapkan bobot domain.
    """
    # 🔥 INVERSE TRANSFORM: kembalikan centroid ke skala asli
    original_centroids = scaler.inverse_transform(centroids)

    scores = []

    for idx, c in enumerate(original_centroids):
        # 🔥 WEIGHTED SCORE menggunakan nilai asli (sesuai algo.md)
        # c[0] = total_points
        # c[1] = trend_7d
        # c[2] = trend_30d
        # c[3] = active_cases
        # c[4] = ongoing_counseling
        score = (
            c[0] * 3.0 +     # total_points (bobot tertinggi)
            c[1] * 2.0 +     # trend 7 hari
            c[2] * 1.5 +     # trend 30 hari
            c[3] * 2.0 +     # jumlah kasus aktif
            c[4] * 1.0        # jumlah konseling ongoing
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
# BUSINESS RULE: ML INSIGHT + RECOMMENDATION
# =========================
def generate_insight(risk, anomaly):
    """
    Menghasilkan ml_insight dan recommendation berdasarkan
    kombinasi risk_level dan anomaly status.
    """
    if risk == "Risiko Tinggi" and anomaly:
        return {
            "ml_insight": "Kasus Khusus",
            "recommendation": [
                "Tindakan Darurat",
                "Konseling Intensif",
                "Panggil Orang Tua"
            ]
        }
    elif risk == "Risiko Tinggi" and not anomaly:
        return {
            "ml_insight": "Perlu Pemantauan Ketat",
            "recommendation": [
                "Konseling Rutin",
                "Monitoring Mingguan"
            ]
        }
    elif risk == "Perhatian" and anomaly:
        return {
            "ml_insight": "Perubahan Perilaku Tidak Biasa",
            "recommendation": [
                "Observasi Guru BK",
                "Konseling Awal"
            ]
        }
    elif risk == "Perhatian" and not anomaly:
        return {
            "ml_insight": "Perlu Perhatian",
            "recommendation": [
                "Monitoring Berkala",
                "Pendekatan Personal"
            ]
        }
    elif risk == "Aman" and anomaly:
        return {
            "ml_insight": "Perilaku Berbeda dari Mayoritas",
            "recommendation": [
                "Pemantauan Berkala"
            ]
        }
    else:
        # Aman, tidak anomali
        return {
            "ml_insight": "Status Aman",
            "recommendation": [
                "Pertahankan Prestasi"
            ]
        }


# =========================
# EXPLAINABILITY
# =========================
def generate_explanation(features, risk, anomaly, mean_values):
    """
    Menghasilkan array penjelasan yang bisa dipahami guru BK.
    features: [total_points, trend_7d, trend_30d, active_cases, counseling]
    mean_values: rata-rata setiap fitur di seluruh populasi
    """
    total_points = features[0]
    trend_7d = features[1]
    trend_30d = features[2]
    active_cases = features[3]
    counseling = features[4]

    explanation = []

    # --- Penjelasan berdasarkan fitur ---
    if total_points > mean_values[0] * 1.5:
        explanation.append(f"Total poin sangat tinggi ({int(total_points)} poin)")
    elif total_points > mean_values[0]:
        explanation.append(f"Total poin di atas rata-rata ({int(total_points)} poin)")

    if trend_7d > 0 and trend_7d > mean_values[1]:
        explanation.append(f"Terjadi peningkatan poin dalam 7 hari terakhir (+{int(trend_7d)})")

    if trend_30d > 0 and trend_30d > mean_values[2]:
        explanation.append(f"Akumulasi poin 30 hari terakhir cukup tinggi ({int(trend_30d)})")

    if active_cases > 0:
        explanation.append(f"Memiliki {int(active_cases)} kasus aktif yang belum diselesaikan")

    if counseling > 0:
        explanation.append(f"Sedang menjalani {int(counseling)} sesi konseling")

    # --- Penjelasan anomali ---
    if anomaly:
        explanation.append("DBSCAN mendeteksi pola perilaku yang berbeda dari mayoritas siswa")

    # --- Fallback jika tidak ada penjelasan spesifik ---
    if not explanation:
        if risk == "Aman":
            explanation.append("Tidak ada indikator risiko yang terdeteksi")
        else:
            explanation.append("Kombinasi beberapa indikator menunjukkan perlunya perhatian")

    return explanation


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

    # 🔥 Gunakan inverse_transform sebelum ranking
    cluster_rank = build_cluster_rank(kmeans.cluster_centers_, scaler)

    # =========================
    # DBSCAN
    # =========================
    dbscan = DBSCAN(eps=DBSCAN_EPS, min_samples=DBSCAN_MIN_SAMPLES)
    d_labels = dbscan.fit_predict(X_scaled)

    # =========================
    # HITUNG RATA-RATA POPULASI (untuk explainability)
    # =========================
    mean_values = X.mean(axis=0)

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

        # 🔥 BUSINESS RULE: generate insight + recommendation
        insight_data = generate_insight(risk, anomaly)

        # 🔥 EXPLAINABILITY: generate explanation
        explanation = generate_explanation(X[i], risk, anomaly, mean_values)

        # =========================
        # SAVE ML RESULT
        # =========================
        db.students.update_one(
            {"_id": ObjectId(sid)},
            {"$set": {
                "ml_risk": risk,
                "ml_anomaly": anomaly,
                "ml_cluster": int(k_labels[i]),
                "ml_insight": insight_data["ml_insight"],
                "ml_recommendation": insight_data["recommendation"],
                "ml_explanation": explanation
            }}
        )

        results.append({
            "student_id": sid,
            "name": student.get("name"),
            "class": student.get("class"),
            "points": int(X[i][0]),
            "risk_level": student.get("risk_level"),  # 🔥 ORIGINAL (rule-based)
            "ml_risk": risk,
            "anomaly": anomaly,
            "ml_insight": insight_data["ml_insight"],
            "recommendation": insight_data["recommendation"],
            "explanation": explanation
        })

    return results