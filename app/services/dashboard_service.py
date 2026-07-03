from app.utils.db import get_db
from app.services.ml_service import run_clustering
from app.services.recommendation_service import RecommendationService
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import calendar

def get_today_stats(user):
    db = get_db()
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    # Base filter for User with Assignments
    student_query = {}
    if hasattr(user, "assignments") and user.assignments:
        student_query["class"] = {"$in": user.assignments}
        
    students = list(db.students.find(student_query, {"_id": 1}))
    student_ids = [s["_id"] for s in students]
    
    case_query = {"date": {"$gte": today, "$lt": tomorrow}}
    counseling_query = {"date": {"$gte": today, "$lt": tomorrow}}
    
    if hasattr(user, "assignments") and user.assignments:
        case_query["student_id"] = {"$in": student_ids}
        counseling_query["student_id"] = {"$in": student_ids}

    new_cases = db.cases.count_documents(case_query)
    new_counseling = db.counselings.count_documents(counseling_query)
    
    # Letters (Documents)
    doc_query = {"created_at": {"$gte": today, "$lt": tomorrow}}
    deadline_query = {"status": "Menunggu Konfirmasi"} # Or specific deadline check for today
    
    if hasattr(user, "assignments") and user.assignments:
        all_cases = list(db.cases.find({"student_id": {"$in": student_ids}}, {"_id": 1}))
        case_ids = [c["_id"] for c in all_cases]
        doc_query["case_id"] = {"$in": case_ids}
        deadline_query["case_id"] = {"$in": case_ids}
        
    new_letters = db.documents.count_documents(doc_query)
    deadlines = db.documents.count_documents(deadline_query)
    
    return {
        "new_cases": new_cases,
        "new_counseling": new_counseling,
        "new_letters": new_letters,
        "deadlines": deadlines
    }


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


def get_dashboard_kpi(user=None):
    db = get_db()
    
    query = {}
    if user and hasattr(user, "assignments") and user.assignments:
        query["class"] = {"$in": user.assignments}
        
    total = db.students.count_documents(query)
    aman = db.students.count_documents({**query, "risk_level": "Aman"})
    perhatian = db.students.count_documents({**query, "risk_level": "Perhatian"})
    tinggi = db.students.count_documents({**query, "risk_level": "Risiko Tinggi"})

    # ML Insight counts
    ml_anomali = db.students.count_documents({**query, "ml_anomaly": True})
    ml_normal = db.students.count_documents({**query, "ml_anomaly": {"$ne": True}})

    # Konflik = ml_risk berbeda dengan risk_level (dan ml_risk tidak None)
    pipeline = [
        {"$match": {**query, "ml_risk": {"$exists": True, "$ne": None}}},
        {"$project": {"is_konflik": {"$ne": ["$ml_risk", "$risk_level"]}}},
        {"$match": {"is_konflik": True}},
        {"$count": "total"}
    ]
    konflik_result = list(db.students.aggregate(pipeline))
    ml_konflik = konflik_result[0]["total"] if konflik_result else 0

    return {
        "total": total,
        "aman": aman,
        "perhatian": perhatian,
        "tinggi": tinggi,
        "ml_normal": ml_normal,
        "ml_konflik": ml_konflik,
        "ml_anomali": ml_anomali,
        # Legacy
        "anomaly": ml_anomali
    }


def run_ml_dashboard():
    # generate recommendation output (FOR FRONTEND)
    # Note: RecommendationService().generate() internally calls run_clustering()
    return RecommendationService().generate()

def get_full_dashboard():
    return {
        "summary": get_summary()
    }

def get_dashboard_trend(user=None):
    db = get_db()
    
    student_ids = None
    if user and hasattr(user, "assignments") and user.assignments:
        students = list(db.students.find({"class": {"$in": user.assignments}}, {"_id": 1}))
        student_ids = [s["_id"] for s in students]

    # Get last 6 months
    now = datetime.utcnow()
    labels = []
    cases_data = []
    counseling_data = []
    
    cases_this_month = 0
    cases_last_month = 0
    counseling_this_month = 0
    counseling_last_month = 0

    for i in range(5, -1, -1):
        target_month = now - relativedelta(months=i)
        start_date = datetime(target_month.year, target_month.month, 1)
        # End date is the first day of next month
        if target_month.month == 12:
            end_date = datetime(target_month.year + 1, 1, 1)
        else:
            end_date = datetime(target_month.year, target_month.month + 1, 1)

        month_label = calendar.month_abbr[target_month.month] + f" '{str(target_month.year)[2:]}"
        labels.append(month_label)
        
        case_query = {"date": {"$gte": start_date, "$lt": end_date}}
        counseling_query = {"date": {"$gte": start_date, "$lt": end_date}}
        if student_ids is not None:
            case_query["student_id"] = {"$in": student_ids}
            counseling_query["student_id"] = {"$in": student_ids}
            
        c_cases = db.cases.count_documents(case_query)
        cases_data.append(c_cases)
        
        c_counseling = db.counselings.count_documents(counseling_query)
        counseling_data.append(c_counseling)
        
        if i == 0:
            cases_this_month = c_cases
            counseling_this_month = c_counseling
        elif i == 1:
            cases_last_month = c_cases
            counseling_last_month = c_counseling

    # Calculate percentages
    def calc_perc(curr, prev):
        if prev == 0:
            return 100 if curr > 0 else 0
        return round(((curr - prev) / prev) * 100)

    cases_perc = calc_perc(cases_this_month, cases_last_month)
    counseling_perc = calc_perc(counseling_this_month, counseling_last_month)

    # Insight text logic
    if counseling_this_month > 0 and (counseling_perc > cases_perc or cases_this_month == 0):
        insight_text = "Penanganan berjalan efektif"
        insight_type = "positive"
    elif cases_this_month > 0 and cases_perc > counseling_perc:
        insight_text = "Jumlah kasus meningkat lebih cepat dibanding tindakan konseling."
        insight_type = "warning"
    else:
        insight_text = "Tren penanganan stabil."
        insight_type = "neutral"

    return {
        "labels": labels,
        "cases": cases_data,
        "counseling": counseling_data,
        "summary": {
            "cases_this_month": cases_this_month,
            "cases_perc": cases_perc,
            "counseling_this_month": counseling_this_month,
            "counseling_perc": counseling_perc,
            "insight_text": insight_text,
            "insight_type": insight_type
        }
    }

def get_reminders(user):
    db = get_db()
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    next_3_days = today + timedelta(days=3)
    
    student_ids = []
    if hasattr(user, "assignments") and user.assignments:
        students = list(db.students.find({"class": {"$in": user.assignments}}, {"_id": 1}))
        student_ids = [s["_id"] for s in students]

    reminders = []

    # 1. Jadwal Konseling
    query_counseling = {"date": {"$gte": today, "$lte": next_3_days}, "status": {"$ne": "Completed"}}
    if student_ids:
        query_counseling["student_id"] = {"$in": student_ids}

    counselings = db.counselings.find(query_counseling)
    for c in counselings:
        student = db.students.find_one({"_id": c.get("student_id")})
        student_name = student["name"] if student else "Siswa"
        diff = (c["date"].replace(tzinfo=None) - datetime.utcnow().replace(tzinfo=None)).days
        
        if diff <= 0:
            time_text = "Hari ini"
            type_class = "danger"
        elif diff == 1:
            time_text = "Besok"
            type_class = "warning"
        else:
            time_text = f"Dalam {diff} hari"
            type_class = "info"

        reminders.append({
            "title": f"Konseling: {student_name}",
            "time_text": time_text,
            "type_class": type_class,
            "icon": "fa-user-md",
            "date": c["date"]
        })

    # 2. Deadline Surat
    query_doc = {"is_active": True, "status": "Menunggu Konfirmasi"}
    if student_ids:
        query_doc["student_id"] = {"$in": student_ids}

    docs = db.documents.find(query_doc)
    for d in docs:
        if d.get("deadline"):
            deadline = d["deadline"]
            diff = (deadline.replace(tzinfo=None) - datetime.utcnow().replace(tzinfo=None)).days
            
            if diff < 0:
                time_text = f"Terlewat {abs(diff)} hari"
                type_class = "danger"
            elif diff == 0:
                time_text = "Hari ini"
                type_class = "danger"
            elif diff == 1:
                time_text = "Besok"
                type_class = "warning"
            elif diff <= 3:
                time_text = f"Dalam {diff} hari"
                type_class = "info"
            else:
                continue

            student = db.students.find_one({"_id": d.get("student_id")})
            student_name = student["name"] if student else "Siswa"

            reminders.append({
                "title": f"Deadline: {d.get('title')} ({student_name})",
                "time_text": time_text,
                "type_class": type_class,
                "icon": "fa-envelope",
                "date": deadline
            })

    # Sort by date
    reminders.sort(key=lambda x: x["date"])
    return reminders