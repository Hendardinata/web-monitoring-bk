# Implementasi Panel Monitoring Surat pada Sidebar Documentation

Pada menu sidebar, tepat di atas menu **Documentation**, tambahkan menu baru bernama **Manajemen Surat**. Menu ini digunakan sebagai pusat monitoring seluruh surat yang telah dibuat, sehingga Guru BK tidak perlu masuk ke detail siswa terlebih dahulu untuk melihat status surat.

Gunakan konsep desain yang sama seperti halaman-halaman lain . Jangan membuat style baru yang berbeda agar tampilan tetap seragam dengan Dashboard, Cases, dan Counseling.

---

## Header Halaman

Buat header seperti halaman Documentation:

```text
📄 Monitoring Surat Peringatan / Panggilan
Kelola dan pantau seluruh surat berdasarkan status tindak lanjut.
```

---

## KPI Card Status Surat

Pada bagian atas halaman tampilkan 4 card statistik yang memiliki ukuran dan style sama seperti KPI card pada halaman lain.

### Belum Dibuat

Warna abu-abu

Menampilkan jumlah kasus yang belum memiliki surat.

Contoh:

```
3
BELUM DIBUAT
```

---

### Menunggu Konfirmasi

Warna biru

Menampilkan jumlah surat yang telah dicetak namun orang tua belum dikonfirmasi hadir.

Contoh:

```
7
MENUNGGU
```

---

### Deadline Terlewati

Warna merah

Menampilkan jumlah surat yang melewati batas waktu.

Contoh:

```
2
DEADLINE TERLEWATI
```

---

### Selesai

Warna hijau

Menampilkan jumlah surat yang telah dikonfirmasi.

Contoh:

```
12
SELESAI
```

Gunakan desain card yang sama dengan card-card statistik yang ada pada Dashboard.

---

# Search Bar

Di bawah KPI Card, tambahkan Search Bar modern dengan icon search di sebelah kiri.

Placeholder:

```text
Cari nama siswa, nama pelanggaran, tanggal, atau ID kasus...
```

Search harus mendukung pencarian berdasarkan:

* Nama siswa
* Nama pelanggaran
* ID Kasus
* Jenis surat
* Tanggal surat

Gunakan style search yang sama dengan halaman "Prioritas Penanganan Siswa".

---

# Daftar Surat

Di bawah Search Bar, tampilkan daftar surat dalam bentuk card timeline seperti pada tab Kasus dan Konseling.

Setiap card berisi:

### Sebelah kiri

Icon dokumen

Judul:

```
Surat Peringatan SP2
```

Informasi:

```
👤 Ahmad Fauzi
📌 Perkelahian
🆔 KS-2026-0045
📅 Dibuat : 12 Juni 2026
📅 Deadline : 19 Juni 2026
```

---

### Sebelah kanan

Badge status.

Jika:

#### Menunggu Konfirmasi

Badge biru:

```
MENUNGGU
```

#### Deadline Terlewati

Badge merah:

```
TERLAMBAT
```

#### Selesai

Badge hijau:

```
SELESAI ✓
```

#### Belum Dibuat

Badge abu-abu:

```
BELUM DIBUAT
```

Style badge mengikuti badge pada Cases dan Counseling.

---

# Tombol Aksi

Di sisi kanan card tambahkan tombol:

### Detail

Icon mata

Untuk melihat isi surat.

---

### Download

Icon download

Untuk mengunduh PDF surat.

---

### Konfirmasi

Icon checklist

Hanya muncul apabila status masih Menunggu.

Setelah dikonfirmasi, tombol berubah menjadi:

```text
✓ Terkonfirmasi
```

dan menjadi disabled.

---

### Cetak Ulang

Hanya muncul apabila status:

* Deadline Terlewati

Tombol:

```text
↻ Cetak Ulang
```

Riwayat cetak ulang harus tetap tersimpan.

---

# Filter Status

Di atas daftar surat tambahkan filter:

```text
Semua Status
Belum Dibuat
Menunggu Konfirmasi
Deadline Terlewati
Selesai
```

dan filter:

```text
Semua Jenis Surat
SP1
SP2
SP3
Panggilan Orang Tua
```

Gunakan style dropdown yang sama seperti halaman Dashboard.

---

# Empty State

Jika data kosong, tampilkan card kosong yang modern:

Icon dokumen besar berwarna abu-abu.

Tulisan:

```text
Tidak ada surat yang sesuai dengan pencarian.
```

dan

```text
Belum ada surat yang tersedia untuk ditampilkan.
```

---

# Notifikasi Jumlah Surat di Sidebar

Pada menu baru "Manajemen Surat", tambahkan badge kecil di sebelah kanan.

Contoh:

```text
📄 Manajemen Surat     5
```

Badge berwarna merah apabila terdapat surat yang:

* Menunggu konfirmasi.
* Melewati deadline.

Sehingga Guru BK dapat langsung mengetahui bahwa masih ada surat yang perlu ditindaklanjuti.

Tujuannya adalah menjadikan halaman surat sebagai "pusat monitoring surat" dengan pengalaman visual yang sama seperti halaman Dashboard, Cases, dan Counseling sehingga pengguna tidak merasa berpindah ke modul yang berbeda.
