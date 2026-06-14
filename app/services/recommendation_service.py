from app.services.ml_service import run_clustering


class RecommendationService:

    def generate(self):
        data = run_clustering()

        result = []

        for s in data:
            result.append({
                "student_id": s["student_id"],
                "name": s.get("name"),
                "class": s.get("class"),
                "points": s.get("points", 0),

                # ✅ SYSTEM
                "risk_level": s.get("risk_level"),

                # ✅ ML
                "ml_risk": s.get("ml_risk"),
                "anomaly": s.get("anomaly", False),

                "recommendations": self.map_action(
                    s.get("risk_level"),
                    s.get("anomaly", False)
                )
            })

        return result

    def map_action(self, level, anomaly):
        actions = []

        if level == "Risiko Tinggi":
            actions += [
                "konseling_intensif",
                "notifikasi_orangtua",
                "monitor_harian"
            ]
        elif level == "Perhatian":
            actions += [
                "konseling_ringan",
                "monitor_mingguan"
            ]
        else:
            actions += ["monitoring"]

        if anomaly:
            actions.append("investigasi_khusus")

        return actions