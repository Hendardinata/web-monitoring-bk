# Analisis Sistem Monitoring BK Berbasis Machine Learning

Berikut adalah hasil analisis menyeluruh terhadap kode (source code) yang Anda bangun, dengan fokus khusus pada logika **Machine Learning (K-Means & DBSCAN)** serta evaluasi terhadap **arsitektur dan keamanan** website secara keseluruhan.

---

## 1. Analisis Algoritma Clustering (K-Means & DBSCAN)

Secara garis besar, implementasi `ml_service.py` sudah berhasil menggabungkan pendekatan _clustering_ dan _anomaly detection_, yang merupakan konsep yang bagus. Namun, ada beberapa celah konseptual dan teknis yang perlu diperhatikan:

### A. Analisis K-Means (Penentuan Risk Level)
**Cara Kerja Saat Ini:**
K-Means digunakan untuk membagi siswa ke dalam 3 klaster (Aman, Perhatian, Risiko Tinggi). Data diekstrak, dilakukan standardisasi (`StandardScaler`), diklasterkan, lalu peringkat klaster (`build_cluster_rank`) ditentukan dengan rumus _weighted sum_ (penjumlahan berbobot) dari titik tengah (centroid) klaster.

**Masalah / Evaluasi:**
1. **Penerapan Bobot pada Nilai yang Di-Scale (Scaled Data):**
   Pada fungsi `build_cluster_rank(centroids)`, bobot dikalikan langsung dengan koordinat centroid hasil _scaling_ (`StandardScaler`). Perlu diingat bahwa nilai setelah di-scale memiliki *mean* 0 dan variansi 1 (bisa bernilai negatif atau desimal kecil). Mengalikan bobot tetap (misal `1.5` atau `3.0`) pada rentang ini secara matematis bisa mengurutkan data (karena order-nya tetap), namun dapat **mendistorsi rasio kepentingan** antar fitur. Fitur yang rentangnya aslinya sangat kecil (misal kasus=0-1) akan disamakan distribusinya dengan poin (0-100), sehingga kasus yang jarang terjadi akan sangat mendominasi _score_.
2. **Sensitivitas Terhadap Outlier:**
   K-Means sangat rentan terhadap _outlier_. Jika ada 1 siswa dengan poin pelanggaran 500 (sementara yang lain 10-20), centroid "Risiko Tinggi" akan sangat tertarik ke arah siswa tersebut. Siswa dengan poin 80 mungkin akhirnya jatuh ke klaster "Perhatian" atau bahkan "Aman" karena jaraknya jauh dari 500.

### B. Analisis DBSCAN (Deteksi Anomali)
**Cara Kerja Saat Ini:**
DBSCAN digunakan untuk menemukan "anomali" (siswa dengan perilaku yang tidak biasa/outlier) menggunakan label `-1`. Jika terdeteksi anomali, kode akan memanggil `apply_override` untuk membatalkan anomali jika siswa tersebut adalah siswa "baik" yang pasif/tidak ada poin.

**Masalah / Evaluasi:**
1. **Hyperparameter Hardcode (`EPS=1.8`, `MIN_SAMPLES=4`):**
   Ini adalah kelemahan terbesar pada penerapan algoritma DBSCAN Anda. DBSCAN **sangat sensitif** terhadap kepadatan data (density). Jika jumlah siswa di sekolah tersebut bertambah dari 50 menjadi 1000 siswa, kepadatan data akan meningkat drastis. Akibatnya, `eps=1.8` mungkin akan mengelompokkan **semua siswa** ke dalam 1 klaster (tidak ada anomali), atau sebaliknya. Nilai `eps` sebaiknya ditentukan secara dinamis (misal menggunakan _K-Distance Graph_).
2. **Plesetan Konsep Anomali (False Positives pada Siswa Baik):**
   DBSCAN mencari data yang "berbeda/menyendiri". Dalam konteks BK, siswa teladan yang poinnya 0 mutlak dan tidak pernah berkonseling bisa saja dianggap "anomali" oleh DBSCAN karena mereka terpisah dari gerombolan siswa biasa. Anda menyadari hal ini dengan menambahkan fungsi `apply_override` (membatalkan status anomali jika `total_points <= 20`). Walaupun ini adalah "band-aid" (solusi tambal sulam) yang cerdik dari sisi _business logic_, secara *Data Science*, ini menandakan bahwa model DBSCAN Anda belum benar-benar merepresentasikan definisi "anomali berbahaya".

---

## 2. Kekurangan Website Secara Keseluruhan (Arsitektur & Keamanan)

Selain dari model Machine Learning, ada temuan yang **sangat krusial** terkait bagaimana aplikasi web ini dibangun, yang harus segera diperbaiki sebelum aplikasi digunakan di sekolah:

### A. Celah Keamanan Fatal (Missing Authentication)
- **Temuan:** Aplikasi menggunakan modul `flask_login` (terlihat di `auth_routes.py`), tetapi **TIDAK ADA SATUPUN** rute lain yang dilindungi.
- **Dampak:** File seperti `dashboard_routes.py`, `student_routes.py`, dll, tidak memiliki dekorator `@login_required`. Artinya, **siapa saja yang mengetahui URL website ini dapat membuka dashboard, melihat data siswa, hingga menghapus/mengubah poin tanpa perlu login**.
- **Solusi:** Wajib menambahkan `from flask_login import login_required` dan letakkan dekorator `@login_required` di setiap _endpoint_ yang tidak boleh diakses publik.

### B. Optimasi Database di Machine Learning (N+1 Query Issue)
- **Temuan:** Di dalam `extract_features()` pada `ml_service.py`, Anda mengambil semua siswa (`list(db.students.find())`) dan semua log poin (`list(db.point_logs.find())`) sekaligus. Anda sudah mengoptimalkan kasus dan konseling menggunakan _aggregate_ MongoDB, namun penggabungan `point_logs` masih dilakukan di _Python memory_.
- **Dampak:** Jika suatu saat ada 2.000 siswa dan 50.000 histori pelanggaran, menumpuknya query di level array Python akan membuat proses komputasi RAM meledak dan loading Dashboard menjadi sangat lambat (Timeout).
- **Solusi:** Gunakan MongoDB Aggregation Pipeline untuk langsung menghitung jumlah `points` 7 hari terakhir dan 30 hari terakhir langsung dari level Database, bukan di perulangan Python.

### C. Inkonsistensi Data Poin (Data Integrity)
- **Temuan:** Model ML mengambil `total_points` dari data `student.get("total_points", 0)` (yang tersimpan di tabel student). Namun untuk data 7 dan 30 hari, ML menghitung ulang dari `point_logs`.
- **Dampak:** Jika terjadi proses di mana log poin dihapus, namun `total_points` di tabel `students` lupa di-update (inkonsistensi), maka algoritma ML akan bingung (poin 30 hari terakhir bisa lebih besar dari poin total). Sebaiknya semua metrik direkalkulasi langsung dari sumber kebenaran tunggal (_Single Source of Truth_), yaitu tabel `point_logs`.

---

## Kesimpulan & Rekomendasi Langkah Selanjutnya

Konsep penggabungan ML Anda **sudah bagus dan berjalan sesuai bentuk prototipe**. K-Means untuk peringkat ordinal dan DBSCAN untuk deteksi perilaku di luar kebiasaan adalah ide yang inovatif untuk sekolah. 

Namun, agar layak digunakan di dunia nyata (_Production Grade_), sebaiknya Anda:
1. **(URGENT)**: Tambahkan `@login_required` pada semua Blueprint routes selain auth.
2. Tinjau kembali penggunaan _hyperparameter_ DBSCAN. Jika memungkinkan, sediakan fitur bagi guru BK untuk menyesuaikan nilai sensitivitas (`eps`) dari UI.
3. Ubah rumus pembobotan di K-Means agar memberikan bobot ke data asli (_inverse transform_ dahulu), bukan ke data yang sudah distandardisasi.
