# Mencari dan menyiapkan aset

## Yang perlu dicari

| Jenis | Jumlah | Syarat |
|---|---|---|
| Foto latar | 4 sampai 8 | lebar minimal 1800 piksel, mendatar, satu suasana dan pencahayaan, tanpa tulisan atau merek menonjol |
| Foto satu layar | 1 sampai 2 | ada ruang kosong untuk judul |
| Benda lintas | 2 sampai 4 | tampak samping, seluruh badan masuk bingkai, latar polos |
| Maskot | 1 sampai 2 | sama seperti benda lintas, menghadap kanan |
| Foto kegiatan, tangkapan layar, logo | sesuai isi | dari pengguna |

Foto dari udara dan foto dengan cakrawala paling serbaguna untuk `bawah`. Utamakan tempat yang benar-benar terkait dengan topik.

## Mencari

```
python cari_foto.py cari hasil_cari "pantai=tropical beach aerial" "kapal=fishing boat side view"
```

Buka lembar kontak `hasil_cari/pantai.jpg`, pilih nomor, lalu setelah pengguna mengizinkan unduhan:

```
python cari_foto.py ambil hasil_cari aset/latar pantai=3 dermaga=pantai:7
```

Pakai kata kunci bahasa Inggris, dua atau tiga kata, dan jenis sudut pandang (`aerial`, `side view`, `isolated`). Sumbernya Wikimedia Commons, dengan Openverse sebagai cadangan (tanpa akun dibatasi 10 pencarian per hari).

Sumber lain yang fotonya sering lebih rapi: Pexels, Unsplash, Pixabay. Bila AI punya peramban, cari di sana dan catat halaman sumbernya; bila tidak, minta pengguna mengunduh sendiri dan menaruhnya di `aset/latar`. Jangan mengambil dari hasil Google Images tanpa lisensi yang jelas. Jangan memasukkan nama pengguna atau isi proyek rahasia ke kata kunci pencarian.

## Lisensi

`cari_foto.py` menulis `aset/KREDIT.md` otomatis; tambahkan sendiri untuk sumber lain. CC0, domain publik, Pexels, Unsplash, dan Pixabay tidak mewajibkan kredit, tetapi periksa ketentuan terbarunya. CC BY dan CC BY-SA wajib dikreditkan: tulis di `k.sumber(...)` pada slide yang memakainya atau di lampiran kredit. Hindari lisensi NC untuk pemakaian komersial dan ND karena foto akan dipotong dan diolah.

## Menghapus latar

```
python gunting.py aset/objek mentah/mobil.jpg
python gunting.py --model birefnet-general aset/objek mentah/burung.jpg
```

Model diunduh sekali dari internet dan berjalan di komputer sendiri. Buka `-cek.jpg` (latar magenta) untuk melihat sisa latar, lubang, atau tepi terpotong. Bila hasilnya kotor, ganti foto; itu hampir selalu lebih cepat daripada memperbaikinya. Hapus berkas `-cek.jpg` setelah selesai.

## Maskot yang bergerak

Urutan dari yang paling mudah:

1. **`"burung"` bawaan**: GIF burung putih buatan 3D yang mengepak, cocok untuk alam, kota, perjalanan.
2. **Guntingan foto**: ikan, drone, balon, perahu, daun. Diberi gerakan melayang; cukup meyakinkan untuk benda yang memang tidak mengubah bentuk.
3. **GIF transparan sendiri** untuk benda yang tubuhnya bergerak. Rakit dari render 3D bersendi atau potongan video: 24 sampai 48 bingkai untuk satu putaran penuh, 20 milidetik per bingkai, bingkai terakhir menyambung ke bingkai pertama, satu palet untuk semua bingkai, `disposal=2`, lebar 500 sampai 1100 piksel. Simpan di `aset/objek/nama.gif` dan `nama-balik.gif`.

Yang tidak berhasil: satu foto makhluk hidup yang diregangkan naik turun. Penonton langsung melihatnya sebagai gambar yang ditarik.

## Foto kegiatan dan data pribadi

Minta izin sebelum menampilkan wajah orang, nama peserta, atau tampilan rapat daring. Tutup kotak kamera dan nama orang lain. Sampai pengguna setuju, pakai placeholder. Periksa tangkapan layar dari alamat email, kunci akses, dan notifikasi.
