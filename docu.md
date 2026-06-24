http://127.0.0.1:5000/students/detail/6a2e99603b7bca15f98753be#documents

Kalau melihat UI yang Anda tampilkan, konsep **generate surat berdasarkan kasus pelanggaran** sebenarnya sudah bagus. Namun menurut saya bisa dibuat lebih "smart" sehingga Guru BK tidak perlu memilih secara manual dari daftar yang panjang. Berikut prompt implementasi yang lebih detail untuk AI atau Antigravity:

---

# Implementasi Smart Generate Surat Berdasarkan Prioritas Pelanggaran

Pada modul **Dokumen → Buat Surat Panggilan / Peringatan**, pertahankan konsep bahwa surat dibuat berdasarkan **kasus pelanggaran tertentu (ID Kasus)**. Namun, sistem perlu membantu Guru BK dengan memberikan rekomendasi kasus yang paling layak untuk ditindaklanjuti terlebih dahulu.

## 1. Ubah Dropdown Menjadi Daftar Prioritas

Saat tombol **Buat Surat** ditekan, sistem tidak hanya menampilkan daftar kasus secara acak atau berdasarkan tanggal, tetapi mengurutkan kasus berdasarkan prioritas:

1. Kasus dengan poin pelanggaran tertinggi.
2. Risk Level "Risiko Tinggi".
3. Kasus yang belum pernah dibuatkan surat.
4. Kasus yang surat sebelumnya melewati deadline konfirmasi.
5. Kasus terbaru.

Contoh:

```
🔴 Perkelahian (+35 poin) - 12 Juni 2026
🟠 Membolos (+20 poin) - 10 Juni 2026
🟡 Merokok (+15 poin) - 8 Juni 2026
🟢 Terlambat (+5 poin) - 5 Juni 2026
```

Sehingga Guru BK langsung mengetahui kasus mana yang paling penting.

---

## 2. Tambahkan Badge Informasi Pada Setiap Opsi

Setiap item pada dropdown atau daftar pencarian menampilkan:

* Nama pelanggaran
* Tanggal kejadian
* Jumlah poin
* Risk Level
* Status surat

Contoh:

```
🔴 Perkelahian
+35 poin
Risiko Tinggi
Belum ada surat

🟡 Membolos
+20 poin
Perhatian
Menunggu konfirmasi

🟢 Terlambat
+5 poin
Aman
Sudah selesai
```

---

## 3. Tambahkan Card "Rekomendasi Surat Prioritas"

Di bagian atas modal sebelum dropdown, tampilkan card:

### Prioritas Surat

---

#### 🔴 Direkomendasikan

Perkelahian Siswa Dummy

* +35 poin
* Risiko Tinggi
* Belum ada surat

Button:

```
Generate SP3
```

---

#### 🟠 Prioritas Sedang

Membolos

* +20 poin
* Menunggu konfirmasi

Button:

```
Generate SP2
```

---

## 4. Tambahkan Searchable Dropdown

Karena jumlah kasus dapat banyak, dropdown biasa sebaiknya diganti menjadi searchable select.

Placeholder:

```
Cari nama pelanggaran, tanggal, atau ID kasus...
```

Contoh:

Jika mengetik:

```
perkel
```

Maka langsung muncul:

```
🔴 Perkelahian (+35 poin)
12 Juni 2026
ID : KS-2026-0042
```

---

## 5. Tambahkan Status Surat Pada Kasus

Setiap kasus memiliki status:

### Belum Ada Surat

Badge abu-abu

```
Belum dibuat surat
```

---

### Menunggu Konfirmasi

Badge biru

```
Menunggu konfirmasi orang tua
```

---

### Melewati Deadline

Badge merah

```
Deadline terlewati
```

---

### Terkonfirmasi

Badge hijau

```
Selesai ✓
```

---

## 6. Larangan Generate Ulang

Jika surat sudah:

* Terkonfirmasi
* Selesai

maka tombol generate dinonaktifkan.

Contoh:

```
✓ Surat sudah ditindaklanjuti

Generate Surat (Disabled)
```

---

## 7. Jika Deadline Terlewati

Maka surat yang sama masih boleh dicetak ulang.

Di modal akan muncul:

```
⚠ Surat sebelumnya telah melewati batas konfirmasi.

Tanggal dibuat : 10 Juni 2026
Deadline : 15 Juni 2026

Belum ada konfirmasi kedatangan orang tua.

[Cetak Ulang Surat]
```

---

## 8. Tambahkan Ringkasan di Atas Modal

Di atas "Pilih Kasus Pelanggaran", tampilkan statistik:

| Belum Ada Surat | Menunggu Konfirmasi | Deadline Terlewati | Selesai |
| --------------- | ------------------- | ------------------ | ------- |
| 3               | 2                   | 1                  | 10      |

Dengan card kecil berwarna:

* Abu-abu → Belum ada surat.
* Biru → Menunggu konfirmasi.
* Merah → Melewati deadline.
* Hijau → Selesai.

---

## 9. Tombol Generate Otomatis Berdasarkan Tingkat Pelanggaran

Sistem otomatis menentukan jenis surat:

| Total Poin Pelanggaran | Jenis Surat                                |
| ---------------------- | ------------------------------------------ |
| 0–10                   | Surat Pembinaan                            |
| 11–20                  | Surat Peringatan SP1                       |
| 21–30                  | Surat Peringatan SP2                       |
| >30                    | Surat Peringatan SP3 / Panggilan Orang Tua |

Guru BK tidak perlu memilih jenis surat secara manual.

---

## 10. Riwayat Surat

Di bawah timeline surat, tampilkan:

```
SP1
10 Juni 2026
Status : Terkonfirmasi ✓

SP2
20 Juni 2026
Status : Deadline Terlewati

SP2 (Cetak Ulang)
25 Juni 2026
Status : Menunggu Konfirmasi
```

Sehingga seluruh proses surat menyurat memiliki jejak audit yang jelas dan memudahkan Guru BK dalam menentukan prioritas penanganan siswa.
