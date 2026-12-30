# Pemeriksaan dan perbaikan masalah

## Daftar periksa

1. `simpan` dan `periksa.py` tanpa PERHATIAN yang belum dijelaskan.
2. Setiap slide dilihat dari hasil render, bukan dibayangkan dari kode. Cari: kata terpotong, tulisan di atas foto ramai, objek foto menabrak judul, benda bertumpuk, ruang kosong yang timpang, foto yang tepinya terpotong lurus.
3. Slide bersebelahan tidak memakai foto dan susunan yang sama.
4. Angka dicocokkan ulang dengan `fakta.md`, dan `periksa_teks.py` tidak menandai apa pun yang belum dibaca ulang.
5. Semua tombol menuju slide yang benar, termasuk tombol lewati.
6. Jumlah menit sesuai waktu yang tersedia.
7. Tidak ada data pribadi yang belum disetujui: `python periksa.py hasil.pptx "kata yang dilarang"`.
8. Transisi dilihat lewat `render.py ... video` atau mode presentasi (F5).

`periksa.py` tidak melihat isi foto dan tidak menilai keindahan. Butir 2 tetap harus dilakukan dengan mata.

## Render

`python -X utf8 render.py hasil.pptx render` memilih sendiri alatnya. `render.py hasil.pptx render 3,7` hanya untuk slide itu, dan `render.py hasil.pptx render video` untuk melihat transisi.

- **Windows dengan PowerPoint:** butuh `pip install pywin32`. Hasilnya persis seperti yang dilihat penonton. Tutup berkas yang sama di PowerPoint sebelum merakit ulang, karena berkas yang terbuka tidak bisa ditimpa.
- **Mac atau Linux:** memakai LibreOffice dan `pip install pymupdf`. Susunan bisa diperiksa, tetapi huruf harus terpasang dan Morph tidak terlihat. Sampaikan bahwa transisi belum diuji.
- Render hanya slide yang berubah. Merender seluruh deck setiap kali membuang waktu.

## Masalah yang sering muncul

| Gejala | Sebab dan perbaikan |
|---|---|
| Transisi hanya memudar | PowerPoint lebih lama dari 2019, atau dibuka di aplikasi lain. Buka di PowerPoint 2019, 2021, atau 365. |
| Benda meloncat atau tertukar saat transisi | Nama bentuk ganda atau berubah antarslide. Lihat laporan nama ganda; jangan memakai nilai acak di fungsi slide. |
| Kata terpotong di tengah | Huruf tidak terpasang saat merakit, sehingga ukurannya hanya perkiraan. Pasang huruf, rakit ulang, atau perlebar kotak. |
| Judul menabrak objek di foto | `penuh(..., balik=True, zoom=1.4, fokus=(0, .5))`, atau ganti foto. |
| Tulisan tidak terbaca di atas foto | Pindahkan ke `papan`, naikkan `gelap`, atau turunkan foto (`y` lebih besar). |
| Maskot menutupi judul | Kecilkan `w` judul, atau `maskot=False` pada slide itu. |
| Transisi tersendat | Berkas terlalu berat. Kurangi GIF besar, sambungkan laptop ke listrik, uji di komputer presentasi. Usahakan di bawah 60 MB. |
| Huruf berubah di komputer lain | Pasang hurufnya di sana, atau simpan dengan huruf tertanam. |
| `gunting.py` galat path terlalu panjang | Atur `NUMBA_CACHE_DIR` ke folder pendek, misalnya `C:\nb`. |
| Simbol ▶ membuat Python galat di Windows | Jalankan dengan `python -X utf8`. |
| `PermissionError` saat merakit | Berkas .pptx sedang terbuka di PowerPoint. Tutup dulu, atau simpan dengan nama lain. |
| Rumus gagal | `pdflatex` belum ada. Pasang TinyTeX atau MiKTeX, atau pakai `matplotlib` mathtext sebagai gambar. |

## Versi

Simpan hasil yang sudah disetujui dengan nama baru dan jangan pernah menimpanya. Permintaan "yang kemarin lebih bagus" sering datang.
