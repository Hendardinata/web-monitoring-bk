from datetime import datetime
from app.utils.db import get_db


def analyze_behavior():
    db = get_db()
    students = list(db.students.find())

    for s in students:
        current_points = int(s.get("total_points", 0))
        previous_points = int(s.get("previous_points", current_points))

        trend_score = previous_points - current_points

        # ======================
        # DETECT TREND
        # ======================
        if trend_score > 5:
            trend = "Membaik"
        elif trend_score < -5:
            trend = "Memburuk"
        else:
            trend = "Stabil"

        db.students.update_one(
            {"_id": s["_id"]},
            {
                "$set": {
                    "behavior_trend": trend,
                    "trend_score": trend_score,
                    "previous_points": current_points,
                    "last_points_update": datetime.utcnow()
                }
            }
        )

    return {"message": "Behavior analysis updated"}