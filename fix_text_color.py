import os

css_rule = """

/* === AUTO-FIX: Teks di dalam Biru Tua menjadi Putih === */
/* Mengubah teks (seperti table header) di dalam background biru tua menjadi putih */
[style*="var(--gradient-primary)"] th,
[style*="var(--gradient-primary)"] .text-secondary,
[style*="var(--gradient-primary)"] .text-dark,
[style*="#1d4ed8"] th,
[style*="#1d4ed8"] .text-secondary,
[style*="#1d4ed8"] .text-dark,
.bg-gradient-primary th,
.bg-gradient-primary .text-secondary,
.bg-gradient-primary .text-dark {
    color: #ffffff !important;
    opacity: 1 !important;
}

/* Mengembalikan warna tombol agar tidak terpengaruh (termasuk icon di dalamnya) */
[style*="var(--gradient-primary)"] .btn,
[style*="#1d4ed8"] .btn,
.bg-gradient-primary .btn,
[style*="var(--gradient-primary)"] button,
[style*="#1d4ed8"] button,
.bg-gradient-primary button {
    /* Biarkan tombol menggunakan warna aslinya */
}
"""

css_file_path = r"d:\Hendardinata\Basement\Project\bk-monitoring\app\static\design\premium.css"

try:
    with open(css_file_path, "a", encoding="utf-8") as f:
        f.write(css_rule)
    print(f"Berhasil menambahkan CSS fix ke {css_file_path}")
except Exception as e:
    print(f"Error: {e}")
