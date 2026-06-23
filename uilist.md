Berikut prompt yang lebih detail agar AI fokus memperbaiki **UI List Student** menjadi lebih modern, informatif, dan nyaman digunakan, tanpa mengubah backend maupun fungsi yang sudah ada.

---

# Prompt

> **Perbaiki UI halaman "Daftar Siswa" agar lebih modern, clean, dan lebih informatif. Fokus hanya pada UI/UX tanpa mengubah backend, endpoint, maupun fungsi yang sudah ada.**
>
> ## 1. Perbaiki Search Box
>
> Search box saat ini terlalu kosong dan kurang proporsional.
>
> Ubah menjadi:
>
> * Lebar ±350px.
> * Tinggi 52px.
> * Border radius 16px.
> * Background putih.
> * Shadow ringan.
> * Icon search berada di dalam input.
> * Placeholder:
>
> ```
> Cari nama siswa atau NIS...
> ```
>
> * Saat focus:
>
>   * border berwarna primary.
>   * ada efek glow halus.
> * Tambahkan tombol clear (×) ketika ada isi.
>
> Tampilan:
>
> ```
> 🔍 Cari nama siswa atau NIS...
> ```
>
> ---
>
> ## 2. Tambahkan Filter
>
> Di sebelah search box tambahkan filter modern.
>
> ### Filter Kelas
>
> Dropdown:
>
> ```
> Semua Kelas
> 8A
> 8B
> 9A
> 9B
> ```
>
> ### Filter Status Risiko
>
> Dropdown:
>
> ```
> Semua Status
> Aman
> Perhatian
> Risiko Tinggi
> Kasus Khusus
> ```
>
> ### Filter Poin
>
> Dropdown:
>
> ```
> Semua
> 0-20
> 21-50
> 51-100
> >100
> ```
>
> Semua filter harus bekerja bersamaan dengan search yang sudah ada.
>
> Jangan mengubah endpoint backend.
>
> ---
>
> ## 4. Tambahkan Sorting
>
> Di atas tabel tambahkan dropdown:
>
> ```
> Urutkan Berdasarkan
> ```
>
> Pilihan:
>
> * Nama A-Z
> * Nama Z-A
> * Poin Tertinggi
> * Poin Terendah
> * Risiko Tertinggi
> * Terbaru Ditambahkan
>
> Jangan mengubah struktur data yang sudah ada.

> Fokus hanya pada UI/UX.
>
> Jangan mengubah backend, route, endpoint, maupun fungsi yang sudah berjalan.
