# Rencana Implementasi Tahap 2 — Digitalisasi BK

Rencana ini berfokus pada pengembangan fitur-fitur di **Tahap 2** berdasarkan file `new.md`, yang mencakup Portal Orang Tua, Kalender BK, Reminder, dan Template Surat.

## User Review Required

> [!IMPORTANT]
> **Autentikasi Orang Tua:** Untuk Parent Portal, kita perlu membuat akun `User` dengan role `orang_tua`. Akun ini harus memiliki relasi dengan `student_id`. Mohon konfirmasi apakah akun orang tua ini akan dibuatkan secara otomatis ketika siswa ditambahkan, atau dibuat secara manual oleh Admin/Guru BK?

> [!WARNING]
> **Template Surat:** Apakah pemilihan template surat (SP1, SP2, SP3, Panggilan Orang Tua, Undangan Mediasi) akan dipilih secara **manual** oleh Guru BK saat melakukan generate surat, atau harus **otomatis** berdasarkan akumulasi poin pelanggaran siswa? Pada plan ini saya asumsikan pemilihan template dapat dilakukan secara otomatis berdasarkan poin, namun bisa di-override/dipilih manual oleh Guru BK.

## Proposed Changes

---

### 1. Parent Portal (Portal Orang Tua)

Portal ini memungkinkan orang tua untuk login, melihat surat, dan melakukan konfirmasi langsung.

#### [MODIFY] [user_model.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/models/user_model.py)
- Tambahkan dukungan untuk relasi ke `student_id` khusus untuk role `orang_tua`.

#### [MODIFY] [auth_routes.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/routes/auth_routes.py) (Asumsi)
- Tambahkan logika login/redirect khusus untuk role `orang_tua` agar diarahkan ke Parent Portal, bukan dashboard admin.

#### [NEW] [parent_routes.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/routes/parent_routes.py)
- Blueprint baru khusus untuk portal orang tua (Dashboard orang tua, melihat list surat anaknya).
- Endpoint untuk melakukan "Konfirmasi Surat".

#### [NEW] `app/templates/parent/dashboard.html`
- Tampilan UI untuk orang tua (menampilkan poin anak, kasus, dan surat yang butuh konfirmasi).

---

### 2. Kalender BK

Fitur ini membantu Guru BK dalam melihat dan mengatur jadwal konseling dan pertemuan.

#### [MODIFY] [counseling_routes.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/routes/counseling_routes.py)
- Tambahkan endpoint `GET /counseling/calendar-events` yang mengembalikan data konseling dan deadline surat dalam format JSON yang dapat dibaca oleh library kalender.

#### [NEW] `app/templates/counseling/calendar.html`
- Tampilan kalender menggunakan library seperti FullCalendar.js.
- Menampilkan event seperti: Konseling, Panggilan Orang Tua, dan Deadline Surat.

---

### 3. Reminder (Pengingat)

Menampilkan ringkasan tugas/jadwal yang harus diselesaikan dalam waktu dekat (misal: besok atau minggu ini).

#### [MODIFY] [dashboard_routes.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/routes/dashboard_routes.py) (Asumsi)
- Hitung data "Reminder" di backend:
  - Jumlah konseling besok/hari ini.
  - Jumlah surat yang belum dikonfirmasi dan mendekati deadline.
  - Kasus baru yang belum ditindaklanjuti.

#### [MODIFY] `app/templates/dashboard/index.html` (Asumsi)
- Tambahkan Widget/Card "Reminder" di dashboard Guru BK yang berisi ringkasan angka (misal: "Besok ada: 5 Konseling, 2 Surat").

---

### 4. Template Surat

Membuat generate surat menjadi berbasis template spesifik.

#### [MODIFY] [letter_service.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/services/letter_service.py)
- Refactor fungsi `generate_letter` agar dapat menerima parameter tipe template (SP1, SP2, SP3, Panggilan Orang Tua, Undangan Mediasi).
- Pisahkan konten dinamis ke dalam template-template spesifik tersebut, menggantikan logika `if-else` poin yang kaku dengan sistem template yang lebih rapi (bisa menggunakan reportlab dengan format yang lebih resmi).

#### [MODIFY] [document_routes.py](file:///d:/Hendardinata/Basement/Project/bk-monitoring/app/routes/document_routes.py)
- Ubah endpoint `generate-letter` untuk menerima payload/form berupa jenis template yang ingin digenerate oleh Guru BK.

---

## Verification Plan

### Automated / Backend Tests
- Memastikan login sebagai `orang_tua` hanya bisa melihat data anaknya.
- Endpoint `calendar-events` harus mengembalikan data yang valid.
- `generate_letter` harus berhasil membuat file PDF sesuai dengan parameter template yang diminta.

### Manual Verification
- Login sebagai Guru BK, pastikan Widget Reminder muncul di dashboard dengan data yang akurat.
- Buka halaman Kalender, pastikan event jadwal konseling tampil di tanggal yang sesuai.
- Generate surat SP1, pastikan PDF terbentuk dan masuk ke list.
- Login sebagai Orang Tua, pastikan surat SP1 tersebut terlihat, dan klik tombol "Konfirmasi".
- Cek kembali di akun Guru BK bahwa status surat sudah berubah menjadi "Terkonfirmasi".
