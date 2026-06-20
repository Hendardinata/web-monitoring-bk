### Fitur Deadline dan Konfirmasi Kedatangan Orang Tua pada Generate Surat Peringatan

Setelah pengguna melakukan proses **Generate Surat Peringatan** untuk siswa berdasarkan **ID Kasus**, sistem harus secara otomatis membuat dan menyimpan **batas waktu (deadline)** tindak lanjut surat tersebut.

#### Alur Proses

1. **Generate Surat**

   * Ketika surat peringatan berhasil dibuat, sistem mencatat:

     * ID Kasus
     * Siswa terkait
     * Tanggal pembuatan surat
     * Tanggal deadline tindak lanjut
     * Status konfirmasi kedatangan orang tua (default: *Belum Dikonfirmasi*)

2. **Konfirmasi Kedatangan Orang Tua**

   * Sistem menyediakan fitur untuk melakukan konfirmasi bahwa orang tua/wali telah menerima surat dan hadir sesuai undangan.
   * Setelah konfirmasi dilakukan, status surat berubah menjadi:

     * **Terkonfirmasi**
     * Surat dianggap telah ditindaklanjuti.

3. **Monitoring Deadline**

   * Sistem harus melakukan pengecekan terhadap seluruh surat yang masih berstatus **Belum Dikonfirmasi**.
   * Jika tanggal saat ini telah melewati deadline yang ditentukan dan belum ada konfirmasi kedatangan orang tua, maka sistem menampilkan:

     * Notifikasi pada dashboard.
     * Peringatan pada halaman kasus siswa.
     * Indikator status "Melewati Deadline" atau "Terlambat Ditindaklanjuti".

4. **Notifikasi Keterlambatan**

   * Notifikasi yang ditampilkan dapat berupa:

     > "Surat peringatan untuk siswa [Nama Siswa] dengan ID Kasus [ID Kasus] telah melewati batas waktu konfirmasi. Mohon lakukan tindak lanjut atau cetak ulang surat jika diperlukan."

#### Aturan Generate Ulang Surat

##### Jika Sudah Terkonfirmasi

* Apabila orang tua/wali telah dikonfirmasi hadir:

  * Surat diberi tanda **✓ Selesai / Terkonfirmasi**.
  * Tombol **Generate Surat** dinonaktifkan (*disabled*).
  * Surat tidak dapat dicetak atau dibuat ulang menggunakan ID Kasus yang sama.
  * Sistem menampilkan informasi:

    > "Surat telah ditindaklanjuti dan tidak dapat digenerate kembali."

##### Jika Belum Terkonfirmasi

* Apabila sampai batas waktu yang ditentukan belum terdapat konfirmasi kedatangan orang tua:

  * Status surat berubah menjadi **Belum Ditindaklanjuti** atau **Melewati Deadline**.
  * Tombol **Generate Surat** tetap aktif.
  * Pengguna diperbolehkan mencetak atau membuat ulang surat peringatan dengan ID Kasus yang sama.
  * Riwayat pencetakan ulang surat harus tetap tercatat pada sistem untuk keperluan audit dan pelacakan.

#### Status Surat yang Disarankan

| Status              | Keterangan                                                 |
| ------------------- | ---------------------------------------------------------- |
| Draft               | Surat belum dicetak                                        |
| Terkirim            | Surat telah digenerate dan dicetak                         |
| Menunggu Konfirmasi | Menunggu kedatangan orang tua/wali                         |
| Melewati Deadline   | Belum ada konfirmasi hingga batas waktu berakhir           |
| Terkonfirmasi       | Orang tua/wali telah hadir dan surat telah ditindaklanjuti |
| Selesai             | Kasus telah diproses dan ditutup                           |

#### Ketentuan Tambahan

* Setiap ID Kasus hanya boleh memiliki satu surat aktif pada satu waktu.
* Surat yang berstatus **Terkonfirmasi** atau **Selesai** tidak dapat digenerate ulang.
* Surat yang berstatus **Menunggu Konfirmasi** atau **Melewati Deadline** masih dapat dicetak ulang apabila diperlukan.
* Seluruh aktivitas generate, cetak ulang, konfirmasi, dan perubahan status harus tercatat pada log aktivitas sistem.
