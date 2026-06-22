# UI/UX Modernization (Tanpa Mengubah Fitur dan Logika)

Lakukan redesign pada seluruh tampilan aplikasi agar terlihat lebih modern, clean, profesional, dan nyaman digunakan dalam jangka waktu lama. Fokus utama hanya pada peningkatan UI/UX dan visual consistency. Jangan menghapus fitur, jangan mengubah alur kerja, dan jangan mengurangi informasi yang sudah ada. Semua fungsi dan data yang saat ini tersedia harus tetap dipertahankan.

Tujuan redesign adalah membuat sistem terasa seperti aplikasi SaaS modern dengan tampilan yang lebih ringan, terstruktur, dan mudah dibaca oleh guru BK maupun administrator.

## 1. Gunakan Konsep Minimalis Modern

Kurangi kesan terlalu ramai dan terlalu banyak warna mencolok. Gunakan desain yang lebih tenang dengan:

* Background abu-abu terang atau putih kebiruan.
* Card putih dengan shadow yang lembut.
* Border tipis dengan opacity rendah.
* Radius sudut 20–24px.
* Spacing yang lebih lega antar komponen.
* Typography yang lebih rapi dan konsisten.

Prioritaskan keterbacaan dibanding dekorasi berlebihan.

---

## 2. Perbaiki Hirarki Visual

Pastikan mata pengguna dapat langsung memahami halaman tanpa merasa penuh atau kebingungan.

Gunakan urutan visual:

1. Header halaman
2. KPI Summary
3. Grafik
4. Filter
5. Data utama
6. Detail dan aksi

Jangan membuat semua elemen memiliki tingkat perhatian yang sama.

---

## 3. Sederhanakan Warna

Pertahankan warna utama ungu sebagai identitas aplikasi.

Gunakan warna berdasarkan fungsi:

* Ungu → Primary
* Hijau → Aman / Berhasil
* Kuning → Perhatian
* Merah → Risiko Tinggi
* Oranye → Konflik
* Abu-abu → Kasus Khusus
* Ungu muda → Anomali

Kurangi gradient yang terlalu kuat dan hindari penggunaan banyak warna dalam satu area.

---

## 4. Modern KPI Card

Buat KPI card lebih elegan:

* Tinggi lebih rendah.
* Icon dalam lingkaran transparan.
* Angka lebih besar dan tegas.
* Deskripsi lebih kecil.
* Shadow lembut.
* Hover effect ringan.
* Tidak terlalu banyak border.

Gunakan gaya seperti dashboard modern SaaS.

---

## 5. Perbaiki White Space

Saat ini beberapa area terlihat terlalu padat sedangkan area lain terlalu kosong.

Atur ulang:

* Margin antar section lebih konsisten.
* Jarak antar card lebih proporsional.
* Padding card 20–24px.
* Tidak ada elemen yang terlalu menempel.

Berikan ruang napas pada setiap komponen.

---

## 6. Modernisasi Tabel

Tabel Prioritas Penanganan Siswa harus lebih nyaman dibaca.

Gunakan:

* Header sticky.
* Zebra row yang sangat halus.
* Hover row.
* Radius pada container tabel.
* Shadow lembut.
* Tinggi row lebih proporsional.
* Badge lebih kecil dan modern.

Hilangkan kesan tabel yang terlalu kaku.

---

## 7. Redesign Card Rekomendasi

Card rekomendasi saat ini terlalu besar dan memakan ruang.

Ubah menjadi:

* Lebih compact.
* Padding lebih kecil.
* Ikon lebih kecil.
* Tombol aksi lebih modern.
* Tambahkan hover effect.
* Gunakan warna pastel yang lembut.

Fokus pada keterbacaan dan prioritas tindakan.

---

## 8. Timeline Kasus dan Konseling

Perbaiki tampilan timeline agar lebih profesional:

* Garis timeline lebih tipis.
* Card lebih compact.
* Jarak antar item lebih rapi.
* Badge poin lebih kecil.
* Typography lebih jelas.
* Informasi penting lebih menonjol.
* Gunakan warna lembut dan konsisten.

Buat timeline menyerupai activity feed modern.

---

## 9. Grafik Lebih Modern

Grafik harus:

* Memiliki background putih.
* Radius besar.
* Grid tipis.
* Tooltip modern.
* Area fill transparan.
* Legend lebih kecil.
* Font lebih bersih.

Hindari tampilan grafik yang terlalu ramai.

---

## 10. Filter dan Search Bar

Perbaiki area filter:

* Tinggi komponen konsisten.
* Radius 14–16px.
* Icon lebih kecil.
* Shadow sangat tipis.
* Hover dan focus state yang jelas.

Buat area filter terasa seperti dashboard profesional.

---

## 11. Konsistensi Badge

Semua badge harus memiliki:

* Radius penuh (pill shape).
* Padding yang sama.
* Font semi-bold.
* Warna pastel.
* Shadow ringan.

Jangan gunakan warna terlalu mencolok.

---

## 12. Typography

Gunakan hierarki font yang konsisten:

Heading:

* Font weight 700.

Subheading:

* Font weight 500.

Isi:

* Font weight 400.

Gunakan ukuran:

* Judul halaman: 32px.
* Judul card: 18–20px.
* Isi card: 14–15px.
* Badge: 12–13px.

Prioritaskan keterbacaan.

---

## 13. Animasi Halus

Tambahkan transisi ringan:

* Hover card.
* Hover button.
* Hover tabel.
* Dropdown.
* Tab switching.

Durasi:

```css
transition: all .2s ease;
```

Hindari animasi berlebihan.

---

## 14. Dark Mode Friendly

Pastikan seluruh warna dan komponen memiliki struktur yang siap mendukung dark mode di masa depan.

Gunakan CSS variable:

```css
--primary-color
--background-color
--card-color
--text-color
--border-color
```

Jangan hardcode warna secara langsung.

---

## 15. Pertahankan Semua Fitur

Sangat penting:

* Jangan menghapus fitur apa pun.
* Jangan mengubah struktur data.
* Jangan mengubah backend.
* Jangan mengubah route.
* Jangan mengubah logika Machine Learning.
* Jangan mengubah fungsi dashboard.

Fokus redesign hanya pada:

* Visual.
* Layout.
* Typography.
* White space.
* Warna.
* Shadow.
* Border radius.
* Hover effect.
* Responsivitas.

Target akhir adalah membuat aplikasi terlihat seperti dashboard SaaS modern tahun 2025–2026 dengan tampilan yang clean, profesional, ringan, dan nyaman digunakan dalam waktu lama tanpa mengurangi satu pun fitur yang sudah ada.
