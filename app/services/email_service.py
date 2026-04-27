from bson import ObjectId
from app.utils.db import get_db
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# ======================
# 🔥 CONFIG SMTP
# ======================
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_EMAIL = "your_email@gmail.com"
SMTP_PASSWORD = "your_app_password"


# ======================
# 🔥 SEND EMAIL FUNCTION
# ======================
def send_email(to_emails, subject, message):
    try:
        msg = MIMEMultipart()
        msg["From"] = SMTP_EMAIL
        msg["Subject"] = subject

        msg.attach(MIMEText(message, "plain"))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)

        for email in to_emails:
            msg["To"] = email
            server.sendmail(SMTP_EMAIL, email, msg.as_string())

        server.quit()
        return True

    except Exception as e:
        print("❌ EMAIL ERROR:", e)
        return False


# ======================
# 🔥 MAIN SERVICE
# ======================
def send_warning_email(student_id):
    db = get_db()

    # ======================
    # VALIDASI ID
    # ======================
    try:
        student_id = ObjectId(student_id)
    except:
        return {"error": "student_id tidak valid"}, 400

    student = db.students.find_one({"_id": student_id})

    if not student:
        return {"error": "Student tidak ditemukan"}, 404

    # ======================
    # CEK FLAG
    # ======================
    if not student.get("email_notification_ready"):
        return {"error": "Belum perlu kirim email"}, 400

    # ======================
    # VALIDASI EMAIL
    # ======================
    emails = []

    if student.get("email"):
        emails.append(student["email"])

    if student.get("parent_email"):
        emails.append(student["parent_email"])

    if not emails:
        return {"error": "Email siswa & orang tua kosong"}, 400

    # ======================
    # CONTENT
    # ======================
    subject = f"Peringatan BK - {student['name']}"
    message = f"""
Yth Orang Tua / Wali,

Kami ingin memberitahukan bahwa siswa:

Nama: {student['name']}

Saat ini berada pada kategori:
{student['risk_level']}

Total poin pelanggaran:
{student['total_points']}

Mohon perhatian dan kerja sama untuk membantu perbaikan perilaku siswa.

Terima kasih.
Guru BK
"""

    # ======================
    # KIRIM EMAIL
    # ======================
    success = send_email(emails, subject, message)

    if not success:
        return {"error": "Gagal mengirim email"}, 500

    # ======================
    # UPDATE STATE (ANTI DOUBLE SEND)
    # ======================
    db.students.update_one(
        {"_id": student_id},
        {
            "$set": {
                "email_notification_ready": False,
                "last_notified_level": student["risk_level"],
                "email_sent_at": datetime.utcnow()
            }
        }
    )

    # ======================
    # LOG
    # ======================
    db.email_logs.insert_one({
        "student_id": student_id,
        "to": emails,
        "subject": subject,
        "message": message,
        "risk_level": student["risk_level"],
        "date": datetime.utcnow()
    })

    return {"message": "Email berhasil dikirim"}