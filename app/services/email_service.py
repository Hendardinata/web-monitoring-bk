import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from bson import ObjectId
from app.utils.db import get_db


import os

# ======================
# 🔥 KONFIG SMTP (GMAIL)
# ======================
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")


# ======================
# 🔥 CORE SEND FUNCTION
# ======================
def send_email(to_emails, subject, message):
    # SIMULASI JIKA TIDAK ADA KREDENSIAL (Untuk Local Development)
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print(f"⚠️ [MOCK EMAIL] To: {to_emails} | Subject: {subject}")
        print(f"Message: {message[:50]}...")
        return True

    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_SENDER
        msg["To"] = ", ".join(to_emails)
        msg["Subject"] = subject

        msg.attach(MIMEText(message, "plain"))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, to_emails, msg.as_string())
        server.quit()

        return True

    except Exception as e:
        print("❌ Email error:", str(e))
        return False


# ======================
# 🔥 MAIN SERVICE
# ======================
def send_warning_email(student_id):
    db = get_db()

    student = db.students.find_one({
        "_id": ObjectId(student_id)
    })

    if not student:
        return {"error": "Student tidak ditemukan"}, 404

    # ======================
    # 🔥 VALIDASI TRIGGER (REMOVED FOR MANUAL SENDING)
    # ======================

    # ======================
    # 🔥 AMBIL EMAIL
    # ======================
    emails = []

    if student.get("email"):
        emails.append(student["email"])

    if student.get("parent_email"):
        emails.append(student["parent_email"])

    if not emails:
        return {"error": "Email siswa / orang tua belum diisi"}, 400

    # ======================
    # 🔥 TEMPLATE EMAIL
    # ======================
    subject = f"Peringatan BK - {student['name']}"

    message = f"""
Yth. Orang Tua / Wali,

Kami informasikan bahwa siswa:

Nama: {student['name']}
Kelas: {student.get('class', '-')}

Saat ini berada pada kategori:
{student['risk_level']}

Total Poin: {student['total_points']}

Kami harap orang tua dapat bekerja sama dengan pihak sekolah
untuk memberikan perhatian lebih kepada siswa.

Terima kasih.

Guru BK
"""

    # ======================
    # 🔥 KIRIM EMAIL
    # ======================
    success = send_email(emails, subject, message)

    if not success:
        return {"error": "Gagal mengirim email"}, 500

    # ======================
    # 🔥 UPDATE STUDENT STATE
    # ======================
    db.students.update_one(
        {"_id": student["_id"]},
        {
            "$set": {
                "email_notification_ready": False,
                "last_notified_level": student["risk_level"],
                "email_sent_at": datetime.utcnow()
            }
        }
    )

    # ======================
    # 🔥 LOG EMAIL
    # ======================
    db.email_logs.insert_one({
        "student_id": student["_id"],
        "to": emails,
        "subject": subject,
        "message": message,
        "risk_level": student["risk_level"],
        "date": datetime.utcnow()
    })

    return {"message": "Email berhasil dikirim"}