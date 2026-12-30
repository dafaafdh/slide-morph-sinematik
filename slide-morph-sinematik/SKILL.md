---
name: slide-morph-sinematik
description: Membuat presentasi PowerPoint (.pptx) sinematik dengan transisi Morph seperti gerakan kamera, foto realistis, kartu berpaku payung, benang gantung, benda yang melintas di depan layar, maskot bergerak, animasi otomatis, daftar isi interaktif, section, rumus LaTeX, dan teks slide berbasis fakta yang tidak terasa buatan AI. Gunakan skill ini setiap kali pengguna meminta PPT, slide, deck, atau presentasi yang keren, hidup, beranimasi, tidak kaku, "kayak di TikTok", memakai Morph, atau untuk sidang, seminar, laporan akhir, magang, studi independen, proposal, dan pitch, meskipun kata Morph tidak disebut. Also use for cinematic, animated, photo-realistic PowerPoint decks with Morph transitions in any language. Saat pertama dipakai, skill ini memberi tahu pengguna bahan apa saja yang perlu disiapkan. Bukan untuk sekadar membaca atau mengedit kecil file .pptx yang sudah ada.
---

# Slide Morph Sinematik

Hasilnya satu file .pptx yang seluruh isinya bisa disunting di PowerPoint. Presentasi diperlakukan sebagai satu dunia dan setiap transisi sebagai gerakan kamera: isi slide sebelum dan sesudahnya sudah menunggu di luar layar, lalu Morph menggeser semuanya bersama-sama. Itulah sebabnya hasilnya terasa seperti film, bukan seperti halaman yang berganti. Mesinnya sudah tersedia di `scripts/`, jadi waktu kerja dipakai untuk isi, foto, dan pemeriksaan.

Desain sudah ditangani mesin, sedangkan teks tidak. Kegagalan yang paling sering terjadi adalah slide yang indah dengan kalimat kosong. Baca `references/penulisan.md` sebelum menulis satu kalimat pun, termasuk untuk deck pendek.

## 1. Saat pertama dipakai: beri tahu pengguna apa yang perlu disiapkan

Bila pengguna baru memasang skill, bertanya cara memakainya, atau meminta PPT tanpa memberi bahan, tampilkan pesan ini lebih dulu (sesuaikan bahasanya dengan pengguna). Kualitas akhir paling ditentukan oleh bahan ini, dan pengguna tidak bisa menebaknya sendiri.

> **Supaya PPT-nya bagus, siapkan bahan berikut.**
>
> **Wajib**
> 1. **Topik, tujuan, dan penonton.** Contoh: sidang laporan magang di depan dosen penguji.
> 2. **Bahan isi.** Laporan, makalah, catatan, atau data yang boleh dibaca. Ini yang paling menentukan mutu teksnya. Kalau hanya topik yang diberikan, tulisannya akan terdengar umum.
> 3. **Lama presentasi.** Ini menentukan jumlah slide, sekitar 40 sampai 45 detik per slide.
>
> **Sangat membantu**
>
> 4. **Cerita di balik angkanya.** Hasil yang di luar dugaan, alasan memilih suatu cara, kendala nyata, dan satu hal yang harus diingat penonton.
> 5. **Contoh tulisanmu sendiri**, supaya gaya bahasanya mengikuti kamu.
> 6. **Suasana foto.** Tempat atau benda yang mewakili topik, misalnya laut, kota, sawah, atau laboratorium, dan satu benda bergerak sebagai maskot, misalnya burung, ikan, atau drone.
> 7. **Foto sendiri dan tangkapan layar.** Kegiatan, produk, aplikasi. Yang belum ada akan diberi placeholder.
> 8. **Izin mencari dan mengunduh foto berlisensi bebas** dari internet bila tidak punya foto sendiri.
> 9. **Warna, logo, dan contoh gaya** yang disukai (tautan, gambar, atau video).
> 10. **Susunan bagian** yang diwajibkan kampus atau kantor, dan gaya bahasanya.
> 11. **Demo langsung?** Bila ada, beri tautannya supaya dibuatkan tombol buka dan tombol lewati.
>
> **Perangkat**
> - PowerPoint 2019, 2021, atau Microsoft 365. Versi lebih lama hanya menampilkan transisi pudar.
> - Huruf gratis **Barlow Condensed** dan **Plus Jakarta Sans** dari Google Fonts, dipasang sebelum PPT dibuka.
> - Python 3.10 ke atas di komputer atau lingkungan tempat AI bekerja.
>
> Bahan nomor 1 sampai 3 sudah cukup untuk mulai. Sisanya boleh menyusul.

Sesudah itu tanyakan hanya yang wajib dan belum ada. Bila bahan isinya hanya topik atau beberapa kalimat, ajukan paling banyak lima pertanyaan fakta dari `references/penulisan.md` dan tunggu jawabannya. Jangan menutup kekurangan bahan dengan kalimat umum. Untuk yang lain pakai bawaan ini dan sebutkan pilihannya dalam satu dua kalimat: foto dicari di sumber bebas setelah diizinkan, warna diturunkan dari suasana foto, bahasa formal, susunan bagian menurut jenis acara, tanpa logo. Bila pengguna sudah memberi bahan lengkap di pesan pertamanya, jangan tampilkan daftar ini; langsung bekerja.

Hal yang perlu izin jelas dari pengguna: mengunduh berkas, memakai foto orang, dan menampilkan data internal. Foto pribadi yang belum disetujui dipasang sebagai placeholder, dan mudah diganti nanti.

## 2. Siapkan lingkungan

```
pip install python-pptx pillow numpy lxml
pip install matplotlib segno pymupdf     # opsional: grafik, QR, rumus (rumus juga butuh pdflatex)
pip install "rembg[cpu]"                 # opsional: menghapus latar foto
```

Buat folder kerja di luar folder skill:

```
proyek/
  deck.py            salinan scripts/contoh_deck.py yang diganti isinya
  aset/latar/        foto pemandangan lebar, minimal 1800 piksel
  aset/objek/        guntingan transparan PNG, atau GIF maskot
  aset/foto/         foto kegiatan, tangkapan layar, logo
  aset/grafik/       PNG dari grafik.py
```

Di awal `deck.py`, tambahkan folder `scripts` skill ini ke `sys.path` supaya `from mesin import *` dikenali.

## 3. Alur kerja

**a. Kumpulkan fakta, lalu susun kerangka.** Baca semua bahan dan tulis `fakta.md`: angka beserta pembandingnya, nama, hal di luar dugaan, alasan keputusan, dan batasan, masing-masing dengan sumbernya. Baru sesudah itu susun slide, satu slide satu pesan. Jumlah slide mengikuti fakta yang ada; slide tanpa fakta dihapus. Tentukan bagian formal (paling banyak delapan), judul tiap slide, dan detiknya. Jumlahkan detik per slide; jangan menaksir dari jumlah kata, karena hasilnya meleset jauh. Contoh susunan per jenis acara ada di `references/isi.md`.

**b. Tulis naskah dan periksa.** Tulis `naskah.md` berisi judul, keterangan, butir, dan catatan setiap slide menurut `references/penulisan.md`, lalu jalankan `python scripts/periksa_teks.py naskah.md`. Tulis ulang yang ditandai dengan fakta, bukan sinonim. Setelah bersih, baca judul dan keterangannya saja secara berurutan: ceritanya harus sudah utuh. Perlihatkan naskah kepada pengguna sebelum merakit slide.

**c. Pilih dunia visual.** Tentukan 4 sampai 8 foto latar dari satu suasana, 2 sampai 4 benda yang bisa melintas, dan satu atau dua maskot. Warna `Tema` diambil dari foto itu supaya kartu dan foto terasa menyatu. Lihat `references/desain.md`.

**d. Siapkan aset.** Cari dengan `cari_foto.py`, lihat lembar kontaknya, unduh yang dipilih, lalu hapus latar dengan `gunting.py`. Lihat `references/aset.md` untuk syarat foto yang baik, sumber lain, dan lisensi.

**e. Buat contoh 3 sampai 4 slide dulu** (pembuka, satu isi, satu angka) dan perlihatkan kepada pengguna. Selera soal warna, foto, dan gerakan jauh lebih murah dibetulkan di sini daripada setelah 40 slide jadi.

**f. Rakit seluruh slide dari naskah.** Semua fungsi dan parameternya ada di `references/mesin.md`; baca itu sebelum menulis. Contoh pendek:

```python
@d.slide("fakta", "Hasil", "Temuan utama", foto=bawah("kota", y=3.0), detik=40, catatan="Sebut angka pertama, lalu beri jeda.")
def _(k):
    k.judul("Hasil Survei", "Tiga temuan dari 24 titik pengamatan")
    k.deret_kartu(.9, 2.7, 11.5, 2.3, [("18%", "tutupan awal"), ("24", "titik"), ("1.200", "keluarga")], pin=True)
    k.sumber("Sumber: laporan survei 2025, hlm. 12")
```

**g. Render dan lihat setiap slide.** Jangan mengandalkan kode saja.

```
python deck.py
python scripts/periksa.py hasil.pptx        # tata letak dan teks sekaligus
powershell -File scripts/render.ps1 -Pptx hasil.pptx -Keluar render
python scripts/lembar.py render
```

Buka setiap `lembar-*.jpg`, betulkan, lalu render ulang hanya slide yang berubah dengan `-Nomor 3,7`. Tambahkan `-Video` sekali untuk melihat transisinya. Di luar Windows, lihat `references/pemeriksaan.md`.

**h. Serahkan** `.pptx` beserta keterangan: jumlah slide, perkiraan menit, foto yang masih placeholder, foto yang wajib dikreditkan, huruf yang harus dipasang, dan apa yang belum diuji. Morph hanya bisa dinilai lewat mode presentasi (F5), jadi minta pengguna mencobanya di komputer yang akan dipakai.

## 4. Prinsip yang membuat hasilnya bagus

- **Foto nyata, bukan ikon kartun.** Kesan mewah datang dari foto resolusi tinggi dengan tepi memudar, sapuan kuas, dan guntingan bersih.
- **Berlapis.** Latar, foto, isi, maskot, lalu benda kabur yang melintas paling depan. Kecepatan yang berbeda menimbulkan kesan dalam.
- **Selalu ada yang bergerak, tetapi pelan.** Kartu gantung berayun sedikit, maskot melayang, angka berdenyut sekali. Semua mulai sendiri; penyaji cukup satu klik per slide.
- **Transisi 1,5 detik.** Pada 2 detik ke atas, penonton merasa menunggu.
- **Tidak monoton.** Slide bersebelahan sebaiknya berbeda foto, maskot, arah kamera, dan susunan. Mesin menggilir sebagian besar secara otomatis; foto dan susunan tetap pilihanmu.
- **Tulisan mudah dibaca.** Di atas foto, tulisan selalu di dalam papan atau kartu. Judul sekitar 46 pt, isi 16 sampai 20 pt, sumber paling kecil 11 pt.
- **Teks berisi fakta.** Kalimat yang bisa dipindah ke presentasi orang lain tanpa diubah tidak layak ada di slide.
- **Isi jujur.** Angka hanya dari bahan pengguna. Bila data tidak ada, katakan, jangan dikarang.

## 5. Permintaan yang sering menyusul

| Permintaan | Yang dilakukan |
|---|---|
| "Terlalu panjang" | Buat versi ringkas ke berkas baru dari `deck.py` yang sama; pindahkan rincian ke lampiran. Jangan menimpa versi lama. |
| "Aku mau demo langsung" | `k.tombol("Buka Aplikasi", ..., url=...)` dan `k.tombol_lewati("Lewati Simulasi", ke=...)` di slide simulasi. |
| "Fotoku jangan ditampilkan dulu" | `k.polaroid(None, ...)` memasang placeholder. |
| "Teksnya kayak AI", "terlalu umum" | Jangan mengganti kata. Kembali ke `fakta.md`, tanyakan fakta yang kurang, lalu tulis ulang slide itu dari awal menurut `references/penulisan.md`. |
| "Gerakan maskot kaku" | Pakai GIF minimal 25 bingkai per detik dengan bagian tubuh yang benar-benar bergerak, bukan foto yang ditarik-ulur. |
| "Tampilkan rumus" | `k.rumus(r"...")`, dirender dari LaTeX. |
| "Balik ke versi kemarin" | Simpan `hasil-v1.pptx`, `hasil-v2.pptx`, dan salinan `deck.py` tiap kali disetujui. |

## 6. Bila dipakai AI lain

Isi skill ini teks dan Python biasa, jadi AI lain yang bisa membaca berkas dan menjalankan Python dapat mengikutinya: berikan seluruh folder ini dan minta AI membaca `SKILL.md` lebih dulu. AI yang tidak bisa menjalankan kode tetap dapat membantu menyusun kerangka, naskah, dan `deck.py`, lalu pengguna menjalankannya sendiri. Katakan batas itu dengan jelas, jangan mengaku sudah membuat file.

## Isi folder

- `references/mesin.md`: semua fungsi, parameter, dan pola susunan slide
- `references/desain.md`: warna, huruf, tata letak, Morph, animasi, dan cara membuat gerakan terasa halus
- `references/aset.md`: mencari foto, lisensi, menghapus latar, maskot
- `references/penulisan.md`: cara mengumpulkan fakta, pola teks tiap elemen, ciri tulisan AI, contoh sebelum dan sesudah
- `references/isi.md`: kerangka per jenis acara dan perhitungan waktu
- `references/pemeriksaan.md`: daftar periksa dan perbaikan masalah yang sering muncul
- `scripts/`: `mesin.py`, `bahan.py`, `animasi.py`, `grafik.py`, `cari_foto.py`, `gunting.py`, `periksa_teks.py`, `periksa.py`, `lembar.py`, `render.ps1`, `contoh_deck.py`
- `assets/burung/`: maskot burung terbang siap pakai, dipanggil dengan nama `"burung"`
