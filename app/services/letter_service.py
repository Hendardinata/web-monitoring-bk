import os
from datetime import datetime, timedelta
from bson import ObjectId

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from app.utils.db import get_db
from app.services.point_service import calculate_risk
from app.utils.helpers import to_object_id


# ======================
# 🔥 BASE PATH
# ======================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "documents")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ======================
# 🔥 HELPER
# ======================



# ======================
# 🔥 GENERATE LETTER
# ======================
def generate_letter(case_id, template_type=None):
    db = get_db()

    # ======================
    # 🔥 VALIDASI ID
    # ======================
    case_id = to_object_id(case_id)
    if not case_id:
        return {"error": "ID case tidak valid"}, 400

    case = db.cases.find_one({"_id": case_id})
    if not case:
        return {"error": "Case tidak ditemukan"}, 404

    # ======================
    # 🔥 AMBIL STUDENT (FIX HYBRID)
    # ======================
    student_id = case.get("student_id")

    student = db.students.find_one({
        "$or": [
            {"_id": to_object_id(student_id)},
            {"_id": student_id}
        ]
    })

    if not student:
        return {"error": "Siswa tidak ditemukan"}, 404

    # ======================
    # 🔥 CEK DUPLIKAT SURAT & ATURAN SATU SURAT AKTIF
    # ======================
    existing_docs = list(db.documents.find({
        "case_id": case["_id"],
        "title": {"$regex": "Surat"}
    }))

    is_reprint = False
    for doc in existing_docs:
        # Jika sudah terkonfirmasi atau selesai, blokir
        if doc.get("status") in ["Terkonfirmasi", "Selesai"]:
            return {
                "error": "Surat telah ditindaklanjuti dan tidak dapat digenerate kembali."
            }, 400
        
        # Jika belum (Menunggu/Melewati Deadline), nonaktifkan surat lama
        if doc.get("is_active", True):
            db.documents.update_one(
                {"_id": doc["_id"]},
                {"$set": {"is_active": False}}
            )
            is_reprint = True

    # ======================
    # 🔥 DATA DASAR
    # ======================
    student_name = student.get("name", "Tidak diketahui")
    student_class = student.get("class", "-")
    total_points = student.get("total_points", 0)

    # ======================
    # 🔥 AMBIL KATEGORI
    # ======================
    category_name = case.get("custom_category")

    if case.get("category_id"):
        category = db.case_categories.find_one({
            "_id": to_object_id(case["category_id"])
        })
        if category:
            category_name = category.get("name")

    description = case.get("description", "-")

    # ======================
    # 🔥 HITUNG RISK
    # ======================
    risk = calculate_risk(total_points)

    # ======================
    # 🔥 TEMPLATE DINAMIS / OVERRIDE
    # ======================
    if template_type == "pembinaan" or (not template_type and total_points <= 10):
        base_title = "Surat Pembinaan"
        content = f"""
        Siswa atas nama {student_name} masih berada dalam kategori pembinaan awal.<br/>
        Pelanggaran: {category_name}.<br/><br/>

        Deskripsi: {description}<br/><br/>

        Diharapkan siswa dapat memperbaiki sikap dan tidak mengulangi pelanggaran.
        """

    elif template_type == "sp1" or (not template_type and total_points <= 20):
        base_title = "Surat Peringatan SP1"
        content = f"""
        Siswa atas nama {student_name} telah memasuki kategori peringatan.<br/>
        Pelanggaran: {category_name}.<br/><br/>

        Deskripsi: {description}<br/><br/>

        Diharapkan siswa meningkatkan kedisiplinan dan tidak mengulangi kesalahan.
        """

    elif template_type == "sp2" or (not template_type and total_points <= 30):
        base_title = "Surat Peringatan SP2"
        content = f"""
        Siswa atas nama {student_name} telah memasuki kategori peringatan lanjut.<br/>
        Pelanggaran: {category_name}.<br/><br/>

        Deskripsi: {description}<br/><br/>

        Diharapkan siswa segera memperbaiki sikap agar tidak mendapatkan sanksi yang lebih berat.
        """

    else:
        base_title = "Surat Peringatan SP3 / Panggilan Orang Tua"
        content = f"""
        Siswa atas nama {student_name} telah memasuki kategori kritis.<br/>
        Pelanggaran: {category_name}.<br/><br/>

        Deskripsi: {description}<br/><br/>

        Dengan ini kami mengundang orang tua/wali untuk hadir ke sekolah
        guna membahas pembinaan lebih lanjut.
        """

    title = f"{base_title} (Cetak Ulang)" if is_reprint else base_title

    # ======================
    # 🔥 GENERATE PDF
    # ======================
    filename = f"surat_{student_name.replace(' ', '_')}_{int(datetime.utcnow().timestamp())}.pdf"
    file_path = os.path.join(UPLOAD_FOLDER, filename)

    doc = SimpleDocTemplate(file_path)
    styles = getSampleStyleSheet()

    elements = []

    # HEADER
    elements.append(Paragraph("SURAT RESMI BIMBINGAN KONSELING", styles["Title"]))
    elements.append(Spacer(1, 12))

    # DATA SISWA
    elements.append(Paragraph(f"Nama: {student_name}", styles["Normal"]))
    elements.append(Paragraph(f"Kelas: {student_class}", styles["Normal"]))
    elements.append(Paragraph(f"Total Poin: {total_points}", styles["Normal"]))
    elements.append(Paragraph(f"Status: {risk}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    # JUDUL
    elements.append(Paragraph(title, styles["Heading2"]))
    elements.append(Spacer(1, 12))

    # ISI
    elements.append(Paragraph(content, styles["Normal"]))
    elements.append(Spacer(1, 20))

    # PENUTUP
    elements.append(Paragraph("Demikian surat ini dibuat untuk menjadi perhatian.", styles["Normal"]))
    elements.append(Spacer(1, 30))
    elements.append(Paragraph("Guru BK", styles["Normal"]))

    doc.build(elements)

    # ======================
    # 🔥 SAVE KE DB (DENGAN DEADLINE)
    # ======================
    db.documents.insert_one({
        "title": title,
        "file_name": filename,
        "file_path": file_path,
        "file_type": "pdf",
        "case_id": case["_id"],
        "student_id": student["_id"],
        "status": "Menunggu Konfirmasi",
        "deadline": datetime.utcnow() + timedelta(days=7),
        "is_active": True,
        "created_at": datetime.utcnow()
    })

    return {
        "message": f"{title} berhasil dibuat",
        "risk": risk,
        "file": filename
    }