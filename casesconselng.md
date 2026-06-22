Berikut prompt yang lebih detail dalam bentuk paragraf agar mudah dipahami oleh AI (Antigravity/Cursor):

---

Pada bagian **Ringkasan Dashboard**, tepat di sebelah kanan card **Total Siswa**, masih terdapat area kosong yang cukup besar. Area tersebut sebaiknya dimanfaatkan untuk menampilkan sebuah grafik tren perkembangan kasus dan aktivitas konseling agar dashboard lebih informatif dan tidak menyisakan ruang kosong yang berlebihan.

Buat sebuah **line chart (grafik garis)** yang menampilkan perbandingan antara jumlah kasus dan jumlah sesi konseling berdasarkan periode waktu tertentu (harian, mingguan, atau bulanan). Grafik ini berfungsi untuk membantu guru BK melihat apakah jumlah kasus yang terjadi mengalami peningkatan atau penurunan, serta apakah tindakan konseling yang dilakukan sudah sebanding dengan pertumbuhan kasus yang muncul.

Gunakan dua garis dengan warna yang berbeda agar mudah dibedakan secara visual:

* **Garis merah** merepresentasikan jumlah kasus atau pelanggaran siswa yang terjadi.
* **Garis hijau** merepresentasikan jumlah sesi konseling atau tindakan penanganan yang telah dilakukan.

Pada bagian bawah grafik, tampilkan sumbu waktu berupa tanggal atau nama bulan, sedangkan pada sisi kiri tampilkan jumlah kasus atau jumlah sesi konseling. Tambahkan legenda di bagian atas grafik yang menjelaskan bahwa:

* 🔴 Merah = Kasus
* 🟢 Hijau = Konseling

Grafik harus dibuat dalam bentuk yang sederhana, modern, dan mudah dibaca. Berikan area dengan background putih atau glass card yang menyatu dengan desain dashboard saat ini. Tambahkan efek shadow yang ringan dan sudut card yang membulat agar konsisten dengan komponen lain.

Selain hanya menampilkan grafik, tambahkan informasi ringkasan kecil di atas atau di samping grafik berupa:

* Total Kasus bulan ini.
* Total Sesi Konseling bulan ini.
* Persentase perubahan dibanding periode sebelumnya.
* Indikator tren naik atau turun.

Contoh:

```text
Kasus Bulan Ini
↑ +12% dibanding bulan lalu

Konseling Bulan Ini
↑ +18% dibanding bulan lalu
```

Apabila jumlah sesi konseling meningkat lebih cepat daripada jumlah kasus, tampilkan indikator positif seperti:

> "Penanganan berjalan efektif"

Sebaliknya, apabila jumlah kasus meningkat tetapi jumlah konseling tidak bertambah secara signifikan, tampilkan indikator peringatan seperti:

> "Jumlah kasus meningkat lebih cepat dibanding tindakan konseling."

Grafik ini bersifat informatif dan bukan hanya sebagai elemen visual. Data yang ditampilkan harus berasal dari riwayat kasus dan riwayat konseling yang tersimpan pada database sehingga perubahan grafik akan mengikuti data aktual yang ada di sistem.

Gunakan warna yang konsisten dengan keseluruhan sistem:

* Merah (#EF4444) untuk kasus.
* Hijau (#22C55E) untuk konseling.
* Area fill transparan dengan opacity rendah.
* Tooltip ketika kursor diarahkan ke titik grafik untuk menampilkan tanggal dan jumlah data pada titik tersebut.

Tujuan utama dari grafik ini adalah agar guru BK dapat melihat secara cepat apakah peningkatan kasus diikuti dengan peningkatan aktivitas konseling, sehingga efektivitas penanganan siswa dapat dipantau secara visual tanpa harus membuka laporan secara manual. Dengan adanya grafik ini, ruang kosong di sebelah kanan card **Total Siswa** dapat dimanfaatkan menjadi sebuah dashboard analitik yang lebih hidup, informatif, dan profesional.
