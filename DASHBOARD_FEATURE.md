### IMPROVEMENT DASHBOARD PRIORITAS PENANGANAN SISWA

Pada halaman **Prioritas Penanganan Siswa**, terdapat beberapa penyesuaian UI dan logika yang perlu diperbaiki agar lebih konsisten dengan konsep Machine Learning Risk Assessment dan lebih mudah dipahami oleh pengguna BK.

#### 1. Perubahan Warna Badge "Kasus Khusus"

Saat ini badge **Kasus Khusus** menggunakan warna hijau yang secara visual memberikan kesan kondisi aman atau positif.

Hal ini kurang tepat karena status **Kasus Khusus** bukan merupakan kondisi aman, melainkan kategori khusus yang memerlukan perhatian tersendiri.

Lakukan perubahan sebagai berikut:

* Ubah warna badge **Kasus Khusus** menjadi abu-abu netral.
* Gunakan warna yang berbeda dari:

  * Hijau (Aman)
  * Kuning (Perhatian)
  * Merah (Risiko Tinggi)
* Warna abu-abu digunakan untuk menunjukkan bahwa siswa berada pada kategori khusus yang memerlukan penanganan tersendiri, namun tidak secara langsung merepresentasikan tingkat risiko.

Contoh style:

```css
background: #ECEFF1;
color: #455A64;
border: 1px solid #CFD8DC;
```

Tujuan perubahan ini adalah agar pengguna tidak salah mengartikan bahwa **Kasus Khusus** merupakan status aman.

---

#### 2. Perbaikan KPI Card Dashboard

Saat ini KPI Card pada bagian atas dashboard masih terasa membingungkan karena mencampurkan beberapa kategori yang berbeda.

Contoh saat ini:

* Total Siswa
* Aman
* Perhatian
* Risiko Tinggi
* Anomali

Masalahnya:

* Aman, Perhatian, dan Risiko Tinggi merupakan kategori Risk Level.
* Anomali merupakan hasil deteksi Machine Learning.
* Kedua kategori tersebut berasal dari sumber klasifikasi yang berbeda.

Akibatnya KPI terlihat tidak konsisten dan sulit dipahami.

---

### Struktur KPI yang Disarankan

Pisahkan KPI berdasarkan kelompok data.

#### KPI Risk Level

Menampilkan jumlah siswa berdasarkan tingkat risiko:

* Aman
* Perhatian
* Risiko Tinggi

#### KPI Machine Learning Insight

Menampilkan jumlah siswa berdasarkan hasil analisis AI:

* Normal
* Konflik
* Anomali

Contoh:

```text
TOTAL SISWA

RISK LEVEL
- Aman
- Perhatian
- Risiko Tinggi

ML INSIGHT
- Normal
- Konflik
- Anomali
```

Dengan struktur ini pengguna dapat langsung memahami bahwa:

* Risk Level = Tingkat Risiko Siswa
* ML Insight = Hasil Analisis AI

Kedua kategori tidak tercampur.

---

#### 3. Tambahkan Filter ML Insight

Saat ini filter hanya tersedia untuk:

* Nama/Kelas
* Risk Level
* Status ML
* Sorting Poin

Namun filter ML Insight belum sepenuhnya mendukung seluruh kategori yang ditampilkan pada tabel.

Tambahkan filter khusus ML Insight dengan pilihan:

```text
Semua ML Insight
Normal
Konflik
Anomali
```

Filter ini harus bekerja pada seluruh data siswa yang tampil di tabel.

---

#### 4. Tambahkan Badge/Card ML Insight

Pada tabel siswa, saat ini hanya Risk Level yang terlihat cukup dominan.

Tambahkan visualisasi yang lebih jelas untuk ML Insight agar pengguna dapat langsung mengenali hasil analisis AI.

Contoh:

##### Normal

```text
🟢 Normal
```

Style:

```css
background: #E8F5E9;
color: #2E7D32;
```

##### Konflik

```text
🟠 Konflik
```

Style:

```css
background: #FFF3E0;
color: #E65100;
```

##### Anomali

```text
🟣 Anomali
```

Style:

```css
background: #F3E5F5;
color: #6A1B9A;
```

Badge ini harus tampil konsisten pada:

* Dashboard Prioritas Penanganan
* Detail Siswa
* Halaman Monitoring
* Halaman AI Recommendation

---

#### 5. Konsistensi Visual Dashboard

Pastikan setiap kategori memiliki warna yang konsisten di seluruh sistem:

| Kategori      | Warna   |
| ------------- | ------- |
| Aman          | Hijau   |
| Perhatian     | Kuning  |
| Risiko Tinggi | Merah   |
| Kasus Khusus  | Abu-abu |
| Normal        | Hijau   |
| Konflik       | Oranye  |
| Anomali       | Ungu    |

Jangan menggunakan warna yang sama untuk kategori yang memiliki arti berbeda.

Tujuan utama perubahan ini adalah meningkatkan keterbacaan dashboard, memperjelas perbedaan antara Risk Level dan ML Insight, serta mengurangi kebingungan pengguna saat melakukan analisis dan pengambilan keputusan terhadap siswa yang memerlukan penanganan khusus.
