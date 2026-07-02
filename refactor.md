# Refactor Sistem Role & Kelas Menjadi Dynamic Database Driven

## Tujuan

Lakukan refactor pada seluruh project agar **seluruh data Role, Kelas, Assignment Guru BK, dan Permission** berasal dari database.

Setelah refactor selesai:

* Tidak boleh ada hardcode role.
* Tidak boleh ada hardcode kelas.
* Tidak boleh ada hardcode assignment Guru BK.
* Semua dropdown harus mengambil data dari database.
* Semua proses filtering menggunakan data dari database.

Prinsip utama adalah **Single Source of Truth**. Seluruh konfigurasi sistem berada di database, bukan di source code.

---

# 1. Collection Roles

Buat collection:

```json
roles
```

Contoh:

```json
[
    {
        "name": "admin",
        "display_name": "Administrator"
    },
    {
        "name": "kepala_sekolah",
        "display_name": "Kepala Sekolah"
    },
    {
        "name": "guru_bk",
        "display_name": "Guru BK"
    }
]
```

Semua dropdown Role mengambil data dari collection ini.

Tidak boleh lagi ada:

```python
roles = [
    "admin",
    "guru_bk",
    "kepala_sekolah"
]
```

---

# 2. Collection Grades

Buat collection:

```json
grades
```

Contoh:

```json
[
    {
        "name": "7"
    },
    {
        "name": "8"
    },
    {
        "name": "9"
    }
]
```

Collection ini hanya menyimpan tingkat.

---

# 3. Collection Classes

Buat collection:

```json
classes
```

Contoh:

```json
[
    {
        "grade": "7",
        "section": "A",
        "name": "7A"
    },
    {
        "grade": "7",
        "section": "B",
        "name": "7B"
    },
    {
        "grade": "7",
        "section": "C",
        "name": "7C"
    },
    {
        "grade": "8",
        "section": "A",
        "name": "8A"
    }
]
```

Field:

* grade
* section
* name

name adalah gabungan grade + section.

Misal

grade

```
7
```

section

```
A
```

otomatis

```
7A
```

Kalau

grade

```
8
```

section

```
Tahfidz
```

maka

```
8 Tahfidz
```

Jangan membatasi section hanya A, B, C.

Section harus berupa text bebas.

---

# 4. Halaman Master Kelas

Tambahkan menu baru:

Master Kelas

Admin dapat:

* melihat daftar kelas
* menambah kelas
* edit kelas
* hapus kelas

Form:

Grade

```
[7 ▼]
```

Section

```
[A________]
```

Saat disimpan

otomatis menghasilkan

```
7A
```

atau

```
7 Tahfidz
```

Kolom name dibuat otomatis oleh backend.

Admin tidak menginput field name secara manual.

---

# 5. User

Collection user tetap.

Contoh:

```json
{
    "username":"gurubk7",
    "password":"...",
    "role":"guru_bk",
    "assignments":[
        "7A",
        "7B",
        "7C"
    ]
}
```

assignments berisi daftar nama kelas.

Tidak ada lagi mapping hardcode.

---

# 6. Form Tambah User

Role

Dropdown mengambil data dari collection Roles.

Ketika Role berubah menjadi:

Guru BK

munculkan panel:

Assign Kelas

Checkbox:

☑ 7A

☑ 7B

☑ 7C

☑ 8A

☑ 8B

☑ 9A

Seluruh daftar berasal dari collection Classes.

Kalau role selain Guru BK

panel assignment disembunyikan.

---

# 7. Form Edit User

Saat edit user:

Role otomatis terpilih.

Assignment otomatis tercentang sesuai isi database.

Contoh

assignments

```json
[
    "7A",
    "7B"
]
```

maka

☑ 7A

☑ 7B

☐ 7C

☐ 8A

dst.

---

# 8. Form Tambah Siswa

Dropdown Kelas

mengambil data dari collection Classes.

Tidak boleh ada:

```python
kelas = [
    "7A",
    "7B",
    "8A"
]
```

---

# 9. Form Edit Siswa

Sama.

Dropdown berasal dari collection Classes.

---

# 10. Filtering Guru BK

Saat Guru BK login

Ambil data user.

Contoh

```json
{
    "assignments":[
        "7A",
        "7B"
    ]
}
```

Maka seluruh query siswa menggunakan:

```
kelas IN assignments
```

Contoh:

```
SELECT *

WHERE kelas IN ('7A','7B')
```

atau MongoDB

```javascript
{
    kelas:{
        $in:[
            "7A",
            "7B"
        ]
    }
}
```

Tidak boleh lagi ada

```python
if username=="gurubk7"
```

atau

```python
if role=="guru_bk":
    kelas=["7A","7B"]
```

---

# 11. Dashboard

Semua statistik Guru BK menggunakan assignments.

Contoh

Guru BK hanya memegang

7A

7B

maka Dashboard hanya menghitung siswa kelas tersebut.

---

# 12. Case

Semua query kasus mengikuti assignment Guru BK.

Guru BK tidak boleh melihat kasus kelas lain.

---

# 13. ML Detection

Jika proses ML hanya untuk Guru BK

maka data yang diproses hanya berasal dari assignments milik Guru BK.

Admin tetap bisa melihat seluruh data.

---

# 14. Sidebar

Jangan lagi menggunakan:

```
if role=="admin"
```

atau

```
if role=="guru_bk"
```

Seluruh menu menggunakan sistem permission yang berasal dari database.

---

# 15. Permission (Opsional tetapi Disarankan)

Buat collection:

permissions

Contoh

```json
[
    {
        "role":"admin",
        "menus":[
            "dashboard",
            "students",
            "users",
            "cases",
            "classes",
            "settings"
        ]
    },
    {
        "role":"guru_bk",
        "menus":[
            "dashboard",
            "students",
            "cases"
        ]
    }
]
```

Sidebar membaca collection ini.

Sehingga jika nanti ada role baru

Wali Kelas

Operator

Guru

Waka Kesiswaan

tidak perlu mengubah HTML.

---

# 16. Prinsip Refactor

Lakukan audit terhadap seluruh project.

Cari seluruh kode yang masih mengandung:

* hardcode role
* hardcode kelas
* hardcode assignment
* hardcode permission

dan ubah seluruhnya menjadi pembacaan data dari database.

Target akhir adalah:

* Role sepenuhnya database-driven.
* Kelas sepenuhnya database-driven.
* Assignment Guru BK sepenuhnya database-driven.
* Permission sepenuhnya database-driven.
* Dropdown sepenuhnya database-driven.
* Filtering sepenuhnya database-driven.

Tidak boleh ada lagi nilai seperti:

```
admin
guru_bk
kepala_sekolah

7A
7B
7C
8A
8B
9A
```

yang ditulis langsung di dalam source code (hardcode), kecuali sebagai data seed/migration awal.
