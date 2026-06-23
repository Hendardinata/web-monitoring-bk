# Prompt

> **Pertahankan arsitektur Machine Learning yang sudah ada (K-Means + DBSCAN). Jangan mengganti algoritma dan jangan menghapus DBSCAN. Fokus hanya pada penyempurnaan (improvement) agar hasil lebih stabil, lebih mudah dijelaskan, dan lebih sesuai dengan konteks Bimbingan Konseling.**
>
> ## Tujuan
>
> Sistem harus tetap menggunakan:
>
> ```
> Feature Extraction
>      ↓
> StandardScaler
>      ↓
> K-Means
>      ↓
> Risk Level
>      ↓
> DBSCAN
>      ↓
> Anomaly Detection
>      ↓
> Business Rule / Post Processing
>      ↓
> ML Insight
>      ↓
> Recommendation Engine
> ```
>
> ---
>
> # 1. Pertahankan K-Means
>
> Jangan mengubah jumlah cluster dan jangan mengganti algoritma.
>
> Tetap gunakan K-Means untuk menentukan:
>
> * Aman
> * Perhatian
> * Risiko Tinggi
>
> Tetapi saat menentukan ranking cluster, jangan langsung menggunakan centroid hasil StandardScaler.
>
> Lakukan:
>
> ```python
> original_centroids = scaler.inverse_transform(kmeans.cluster_centers_)
> ```
>
> Kemudian hitung weighted score menggunakan nilai asli:
>
> ```python
> score =
> total_points * 3 +
> case_count * 2 +
> counseling_count * 1 +
> trend_7days * 2 +
> trend_30days * 1.5
> ```
>
> Sehingga urutan cluster lebih mudah dijelaskan kepada guru BK dan lebih sesuai dengan nilai sebenarnya.
>
> ---
>
> # 2. Pertahankan DBSCAN
>
> Jangan menghapus DBSCAN.
>
> DBSCAN tetap digunakan untuk mendeteksi siswa yang memiliki pola perilaku berbeda dari mayoritas.
>
> Pertahankan:
>
> ```python
> eps = 1.8
> min_samples = 4
> ```
>
> karena parameter tersebut merupakan bagian dari penelitian.
>
> ---
>
> # 3. Perbaiki False Positive dengan Post Processing
>
> Jangan menganggap semua label -1 dari DBSCAN sebagai kasus berbahaya.
>
> Tambahkan validasi business rule setelah DBSCAN:
>
> ```python
> if anomaly:
>     lakukan validasi tambahan
> ```
>
> Contoh:
>
> ### Override siswa baik
>
> ```python
> if anomaly and total_points <= 20:
>     anomaly = False
> ```
>
> ### Prioritaskan anomali yang memiliki:
>
> * total_points tinggi
> * peningkatan poin 7 hari terakhir
> * jumlah kasus banyak
> * frekuensi konseling tinggi
>
> Sehingga hanya anomali yang relevan terhadap BK yang dipertahankan.
>
> ---
>
> # 4. Tambahkan Layer Business Rule (Post Processing)
>
> Setelah hasil K-Means dan DBSCAN diperoleh, tambahkan layer validasi sebelum menghasilkan insight akhir.
>
> Arsitektur:
>
> ```
> KMeans
> ↓
> Risk Level
>
> DBSCAN
> ↓
> Anomaly
>
> Rule Validation
> ↓
> Final ML Insight
> ↓
> Recommendation Engine
> ```
>
> Contoh:
>
> ### Risiko Tinggi + Anomali
>
> ```
> insight:
> "Kasus Khusus"
>
> recommendation:
> - Tindakan Darurat
> - Konseling Intensif
> - Panggil Orang Tua
> ```
>
> ### Risiko Tinggi tanpa Anomali
>
> ```
> insight:
> "Perlu Pemantauan Ketat"
>
> recommendation:
> - Konseling Rutin
> - Monitoring Mingguan
> ```
>
> ### Risiko Sedang + Anomali
>
> ```
> insight:
> "Perubahan Perilaku Tidak Biasa"
>
> recommendation:
> - Observasi Guru BK
> - Konseling Awal
> ```
>
> ### Risiko Rendah + Anomali
>
> ```
> insight:
> "Perilaku Berbeda dari Mayoritas"
>
> recommendation:
> - Pemantauan Berkala
> ```
>
> ---
>
> # 5. Tambahkan Explainability
>
> Setiap insight ML harus memiliki alasan yang dapat dijelaskan.
>
> Contoh:
>
> ```json
> {
>   "risk_level": "Risiko Tinggi",
>   "anomaly": true,
>   "ml_insight": "Kasus Khusus",
>   "explanation": [
>       "Total poin sangat tinggi",
>       "Terjadi peningkatan poin dalam 7 hari terakhir",
>       "Jumlah kasus lebih banyak dari rata-rata siswa",
>       "DBSCAN mendeteksi pola perilaku yang berbeda dari mayoritas"
>   ]
> }
> ```
>
> Jangan hanya menghasilkan label, tetapi juga alasan yang dapat dipahami guru BK.
>
> ---
>
> # 6. Pertahankan Konsep Penelitian
>
> Jangan mengganti:
>
> ```
> K-Means + DBSCAN
> ```
>
> Jangan mengganti menjadi:
>
> * Decision Tree
> * Random Forest
> * Rule Engine saja
> * K-Means saja
>
> Karena kombinasi K-Means + DBSCAN merupakan metodologi penelitian yang harus tetap dipertahankan.
>
> Fokus utama adalah meningkatkan kualitas hasil melalui post-processing dan explainability, bukan mengganti algoritma yang sudah ada.
