import os
import sys
import random
from datetime import datetime, timedelta
from bson import ObjectId

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.utils.db import get_db
from app.services.point_service import calculate_risk

app = create_app()

def generate_dummy_data():
    with app.app_context():
        db = get_db()
        
        print("Mengahapus data siswa, kasus, konseling, dan log poin lama...")
        db.students.delete_many({})
        db.cases.delete_many({})
        db.point_logs.delete_many({})
        db.counselings.delete_many({})
        
        now = datetime.utcnow()
        
        # Profil sebaran data untuk testing KMeans & DBSCAN
        profiles = [
            {"count": 60, "point_range": (0, 20), "case_chance": 0.2, "counseling_chance": 0.05, "anomaly": False},
            {"count": 20, "point_range": (21, 50), "case_chance": 0.6, "counseling_chance": 0.2, "anomaly": False},
            {"count": 15, "point_range": (51, 100), "case_chance": 0.9, "counseling_chance": 0.5, "anomaly": False},
            {"count": 4, "point_range": (101, 150), "case_chance": 1.0, "counseling_chance": 0.8, "anomaly": False},
            # Profil Anomaly (Poin tinggi tapi 0 kasus aktif dan 0 aktivitas 30 hari terakhir)
            {"count": 1, "point_range": (100, 120), "case_chance": 0, "counseling_chance": 0, "anomaly": True}
        ]
        
        student_idx = 1
        
        for profile in profiles:
            for _ in range(profile["count"]):
                total_points = random.randint(*profile["point_range"])
                
                student = {
                    "nis": f"1{student_idx:03d}",
                    "name": f"Siswa Dummy {student_idx}",
                    "class": random.choice(["7A", "7B", "8A", "8B", "9A", "9B"]),
                    "total_points": total_points,
                    "email": f"siswa{student_idx}@example.com",
                    "parent_email": f"ortu{student_idx}@example.com",
                    "total_cases": 0,
                    "total_counseling": 0,
                    "risk_level": calculate_risk(total_points),
                    "email_notification_ready": False,
                    "created_at": now - timedelta(days=random.randint(30, 90))
                }
                
                student_id = db.students.insert_one(student).inserted_id
                
                points_left = total_points
                active_cases_count = 0
                ongoing_counseling_count = 0
                
                while points_left > 0:
                    pts = min(random.randint(5, 20), points_left)
                    points_left -= pts
                    
                    if profile["anomaly"]:
                        # Anomaly: semua kejadian sudah > 30 hari yang lalu
                        log_date = now - timedelta(days=random.randint(31, 60))
                    else:
                        # Normal: Acak 1-45 hari yang lalu
                        log_date = now - timedelta(days=random.randint(1, 45))
                    
                    db.point_logs.insert_one({
                        "student_id": student_id,
                        "points": pts,
                        "type": "penalty",
                        "reason": "Pelanggaran Dummy",
                        "date": log_date
                    })
                    
                    if random.random() < profile["case_chance"]:
                        is_active = random.choice([True, False])
                        if profile["anomaly"]:
                            is_active = False
                            
                        db.cases.insert_one({
                            "student_id": student_id,  # ObjectId
                            "custom_category": "Pelanggaran Dummy",
                            "description": "Kasus di-generate otomatis oleh seeder",
                            "points": pts,
                            "status": "open" if is_active else "completed",
                            "date": log_date
                        })
                        if is_active:
                            active_cases_count += 1
                
                if random.random() < profile["counseling_chance"] and not profile["anomaly"]:
                    db.counselings.insert_one({
                        "student_id": student_id, # ObjectId
                        "type": "general",
                        "points": 0,
                        "status": "ongoing",
                        "date": now - timedelta(days=random.randint(1, 5)),
                        "deadline": now + timedelta(days=random.randint(1, 7))
                    })
                    ongoing_counseling_count += 1
                
                db.students.update_one(
                    {"_id": student_id},
                    {"$set": {
                        "total_cases": active_cases_count,
                        "total_counseling": ongoing_counseling_count
                    }}
                )
                
                student_idx += 1
                
        print("✅ Berhasil men-generate 100 data dummy siswa beserta kasus, log poin, dan konseling!")

if __name__ == "__main__":
    generate_dummy_data()
