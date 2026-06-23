from app.services.ml_service import run_clustering


class RecommendationService:

    def generate(self):
        data = run_clustering()

        result = []

        for s in data:
            rule_risk = s.get("risk_level", "Aman")
            ml_risk = s.get("ml_risk", "Aman")
            
            levels = {"Aman": 0, "Perhatian": 1, "Risiko Tinggi": 2, "Kasus Khusus": 3}
            rule_level = levels.get(rule_risk, 0)
            ml_level = levels.get(ml_risk, 0)
            
            combined_risk = rule_risk if rule_level >= ml_level else ml_risk

            result.append({
                "student_id": s["student_id"],
                "name": s.get("name"),
                "class": s.get("class"),
                "points": s.get("points", 0),

                # ✅ SYSTEM
                "risk_level": rule_risk,

                # ✅ ML
                "ml_risk": ml_risk,
                "anomaly": s.get("anomaly", False),

                # ✅ ML INSIGHT & EXPLAINABILITY (NEW)
                "ml_insight": s.get("ml_insight", ""),
                "explanation": s.get("explanation", []),

                "recommendations": self.map_action(
                    combined_risk,
                    s.get("anomaly", False),
                    s["student_id"],
                    s.get("ml_insight", "")
                )
            })

        return result

    def map_action(self, level, anomaly, student_id, ml_insight=""):
        raw_actions = []

        if level == "Kasus Khusus" or ml_insight == "Kasus Khusus":
            raw_actions += [
                "penanganan_khusus_segera",
                "konseling_intensif",
                "panggilan_orangtua_darurat"
            ]
        elif level == "Risiko Tinggi":
            raw_actions += [
                "konseling_intensif",
                "notifikasi_orangtua",
                "monitor_harian"
            ]
        elif level == "Perhatian":
            raw_actions += [
                "konseling_ringan",
                "monitor_mingguan"
            ]
        else:
            raw_actions += ["monitoring"]

        if anomaly:
            raw_actions.append("investigasi_khusus")

        # Mapping dictionary
        dict_actions = {
            "penanganan_khusus_segera": {
                "id": "penanganan_khusus_segera",
                "title": "Tindakan Darurat Khusus",
                "desc": "Tindak lanjuti segera kasus ekstrem ini tanpa penundaan.",
                "icon": "fa-ambulance",
                "priority": "danger",
                "action_url": f"/students/detail/{student_id}#cases"
            },
            "konseling_intensif": {
                "id": "konseling_intensif",
                "title": "Konseling Intensif",
                "desc": "Jadwalkan sesi konseling khusus dan mendalam sesegera mungkin.",
                "icon": "fa-user-md",
                "priority": "danger",
                "action_url": f"/students/detail/{student_id}#counseling"
            },
            "panggilan_orangtua_darurat": {
                "id": "panggilan_orangtua_darurat",
                "title": "Panggil Orang Tua",
                "desc": "Buat surat panggilan orang tua secara resmi untuk klarifikasi.",
                "icon": "fa-envelope-open-text",
                "priority": "danger",
                "action_url": f"/students/detail/{student_id}#documents"
            },
            "notifikasi_orangtua": {
                "id": "notifikasi_orangtua",
                "title": "Notifikasi Orang Tua",
                "desc": "Kirim email/surat pemberitahuan kepada orang tua terkait kondisi siswa.",
                "icon": "fa-paper-plane",
                "priority": "warning",
                "action_url": f"/students/detail/{student_id}#email" 
            },
            "monitor_harian": {
                "id": "monitor_harian",
                "title": "Monitor Harian",
                "desc": "Pantau aktivitas harian siswa untuk mencegah penambahan kasus.",
                "icon": "fa-binoculars",
                "priority": "warning",
                "action_url": f"/students/detail/{student_id}" 
            },
            "konseling_ringan": {
                "id": "konseling_ringan",
                "title": "Konseling Ringan",
                "desc": "Lakukan pendekatan personal untuk memahami keluhan siswa.",
                "icon": "fa-comments",
                "priority": "warning",
                "action_url": f"/students/detail/{student_id}#counseling"
            },
            "monitor_mingguan": {
                "id": "monitor_mingguan",
                "title": "Monitor Mingguan",
                "desc": "Cek perkembangan data siswa di akhir minggu.",
                "icon": "fa-calendar-check",
                "priority": "info",
                "action_url": f"/students/detail/{student_id}"
            },
            "monitoring": {
                "id": "monitoring",
                "title": "Status Aman",
                "desc": "Perkembangan normal, pertahankan prestasi.",
                "icon": "fa-check-circle",
                "priority": "success",
                "action_url": f"/students/detail/{student_id}"
            },
            "investigasi_khusus": {
                "id": "investigasi_khusus",
                "title": "Investigasi Anomali",
                "desc": "Pola aktivitas poin tidak wajar terdeteksi. Lakukan verifikasi.",
                "icon": "fa-search",
                "priority": "warning",
                "action_url": f"/students/detail/{student_id}"
            }
        }

        actions = [dict_actions.get(act) for act in raw_actions if act in dict_actions]

        return actions