from datetime import datetime
from typing import Dict, Any, List, Optional
from app.utils.db import get_db


# ======================
# CONFIG (TUNABLE)
# ======================
WEIGHTS = {
    "points_weight": 1.5,
    "cases_weight": 3,
    "ml_bahaya_bonus": 60,
    "ml_waspada_bonus": 25,
    "anomaly_bonus": 100,

    # LEVEL 4
    "counseling_effect": -20,
    "recovery_bonus": -30,

    # BEHAVIOR
    "worsening_bonus": 40,
    "improving_penalty": -20,

    # 🔥 RULE BOOST (NEW)
    "rule_high_bonus": 40,
    "rule_medium_bonus": 15
}

THRESHOLDS = {
    "intervensi": 140,
    "konseling": 70,
    "monitoring": 30
}


# ======================
# SAFE PARSER
# ======================
def _to_int(val, default=0):
    try:
        return int(val)
    except:
        return default


def _to_bool(val):
    return bool(val)


# ======================
# 🔥 SYNC RULE (SAMA PERSIS DENGAN point_service)
# ======================
def sync_rule_risk(points: int) -> str:
    if points <= 20:
        return "Aman"
    elif points <= 50:
        return "Perhatian"
    elif points <= 100:
        return "Risiko Tinggi"
    else:
        return "Kasus Khusus"


# ======================
# PRIORITY SCORE ENGINE
# ======================
def calculate_priority(student: Dict[str, Any]) -> int:

    total_points = _to_int(student.get("total_points", 0))
    total_cases = _to_int(student.get("total_cases", 0))
    total_counseling = _to_int(student.get("total_counseling", 0))

    ml_risk = (student.get("risk_level_ml") or "Aman").strip()
    is_anomaly = _to_bool(student.get("is_anomaly"))
    behavior = (student.get("behavior_trend") or "Stabil").strip()
    rule_risk = (student.get("risk_level") or "Aman").strip()

    score = 0

    # ======================
    # BASE
    # ======================
    score += total_points * WEIGHTS["points_weight"]
    score += total_cases * WEIGHTS["cases_weight"]

    # ======================
    # ML
    # ======================
    if ml_risk == "Bahaya":
        score += WEIGHTS["ml_bahaya_bonus"]
    elif ml_risk == "Waspada":
        score += WEIGHTS["ml_waspada_bonus"]

    # ======================
    # ANOMALY
    # ======================
    if is_anomaly:
        score += WEIGHTS["anomaly_bonus"]

    # ======================
    # RULE BOOST (🔥 STABILIZER)
    # ======================
    if rule_risk == "Risiko Tinggi" or rule_risk == "Kasus Khusus":
        score += WEIGHTS["rule_high_bonus"]
    elif rule_risk == "Perhatian":
        score += WEIGHTS["rule_medium_bonus"]

    # ======================
    # COUNSELING EFFECT
    # ======================
    if total_counseling > 0:
        score += total_counseling * WEIGHTS["counseling_effect"]

    # ======================
    # RECOVERY
    # ======================
    if total_points <= 20 and total_counseling > 0:
        score += WEIGHTS["recovery_bonus"]

    # ======================
    # SMART BOOST
    # ======================
    if total_points >= 80:
        score += 50
    elif total_points >= 60:
        score += 30

    # ======================
    # BEHAVIOR EFFECT
    # ======================
    if behavior == "Memburuk":
        score += WEIGHTS["worsening_bonus"]
    elif behavior == "Membaik":
        score += WEIGHTS["improving_penalty"]

    # ======================
    # SAFETY
    # ======================
    score = max(0, score)

    return int(score)


# ======================
# ACTION DECISION
# ======================
def generate_action(score: int) -> str:

    if score >= THRESHOLDS["intervensi"]:
        return "Intervensi Segera"
    elif score >= THRESHOLDS["konseling"]:
        return "Konseling Intensif"
    elif score >= THRESHOLDS["monitoring"]:
        return "Monitoring"
    return "Aman"


# ======================
# UPDATE SINGLE STUDENT
# ======================
def update_single_student(student: Dict[str, Any]) -> Dict[str, Any]:

    total_points = _to_int(student.get("total_points", 0))
    current_risk = (student.get("risk_level") or "Aman").strip()

    # 🔥 SYNC RULE DARI POINT_SERVICE
    expected_risk = sync_rule_risk(total_points)

    score = calculate_priority(student)
    action = generate_action(score)

    payload = {
        "priority_score": score,
        "recommended_action": action,
        "needs_attention": action != "Aman",
        "last_recommendation_at": datetime.utcnow()
    }

    # ======================
    # 🔥 AUTO HEAL DATA (PENTING)
    # ======================
    if current_risk != expected_risk:
        payload["risk_level"] = expected_risk

    return payload


# ======================
# RUN ALL STUDENTS
# ======================
def run_recommendation(limit: Optional[int] = None):

    db = get_db()

    cursor = db.students.find()

    if isinstance(limit, int) and limit > 0:
        cursor = cursor.limit(limit)

    students = list(cursor)

    if not students:
        return {"message": "Tidak ada data siswa", "updated": 0}

    updated = 0

    for s in students:
        payload = update_single_student(s)

        db.students.update_one(
            {"_id": s["_id"]},
            {"$set": payload}
        )

        updated += 1

    return {
        "message": "Recommendation updated",
        "updated": updated,
        "timestamp": datetime.utcnow().isoformat()
    }


# ======================
# GET TOP PRIORITY
# ======================
def get_top_priority(limit: int = 10) -> List[Dict[str, Any]]:

    db = get_db()

    data = list(
        db.students
        .find()
        .sort("priority_score", -1)
        .limit(limit)
    )

    for d in data:
        d["_id"] = str(d["_id"])

    return data


# ======================
# GET CRITICAL STUDENTS
# ======================
def get_critical_students(limit: int = 20) -> List[Dict[str, Any]]:

    db = get_db()

    data = list(
        db.students
        .find({"recommended_action": "Intervensi Segera"})
        .sort("priority_score", -1)
        .limit(limit)
    )

    for d in data:
        d["_id"] = str(d["_id"])

    return data