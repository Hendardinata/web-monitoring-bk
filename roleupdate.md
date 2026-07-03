Fitur Auto Generate Account Saat Menambah Siswa + Perubahan Sistem Login
Tujuan

Lakukan refactor pada sistem manajemen akun agar setiap siswa yang didaftarkan otomatis memiliki akun login, dan orang tua juga tetap otomatis memiliki akun login.

Selain itu, ubah mekanisme login agar pengguna memilih role terlebih dahulu sebelum melakukan autentikasi (kecuali Admin).

Tujuan utama perubahan ini adalah:

Tidak perlu membuat akun siswa secara manual.
Tidak perlu membuat akun orang tua secara manual.

dan password untuk siswa dan orang tua adalah password DEFAULT (akan di samakan yang di ambil dari tempat, tanggal lahir anak)


Username dan password awal sudah otomatis dibuat oleh sistem.
Mempermudah onboarding pengguna baru.
Mengurangi kemungkinan kesalahan input akun.
tambahkan field tempat, tanggal lahir, dan alamat pada halaman tambah siswa
