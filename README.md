# Slide Morph Sinematik

Skill untuk Claude dan AI lain yang membuat presentasi PowerPoint dengan transisi seperti gerakan kamera. Hasilnya file `.pptx` biasa yang bisa disunting di PowerPoint.

[![Demo: kamera bergeser antarslide, ikan melintas di depan layar, kartu dan batang bergerak](docs/media/demo.webp)](https://dafaafdh.github.io/slide-morph-sinematik/media/demo.mp4)

*Klik gambar untuk memutar video lengkap. Semua angka pada contoh hanya ilustrasi.*

[**Unduh skill**](https://github.com/dafaafdh/slide-morph-sinematik/releases/latest) · [Contoh PPT terumbu karang](contoh/terumbu-karang.pptx) · [Contoh PPT galeri komponen](contoh/galeri.pptx) · [English summary](#english-summary)

## Yang bisa dibuat

- **Transisi kamera.** Isi slide berikutnya sudah menunggu di luar layar, lalu Morph menggeser semuanya bersama-sama selama 1,5 detik.
- **Benda melintas dan maskot.** Ikan, burung, mobil, atau benda lain lewat di depan layar saat slide berpindah.
- **Animasi otomatis.** Kartu berdenyut, foto gantung berayun, dan batang grafik tumbuh tanpa klik tambahan.
- **Foto realistis.** Foto bisa memudar ke latar, berbentuk sapuan kuas, atau tampil satu layar penuh.
- **Komponen siap pakai.** Kartu berpaku, papan, polaroid, benang, diagram alir, garis waktu, tabel, rumus LaTeX, bingkai laptop, dan kode QR.
- **Navigasi.** Daftar isi yang bisa diklik, section PowerPoint, tombol ke lampiran, dan tombol lewati untuk demo langsung.
- **Mudah diikuti AI yang lebih sederhana.** Instruksinya sembilan langkah dengan syarat selesai yang jelas, dan AI tidak perlu menulis kode.
- **Teks berbasis fakta.** AI mengumpulkan angka, nama, dan temuan dari bahanmu dulu, menulis naskah, lalu memeriksanya dari ciri tulisan AI sebelum slide dirakit.
- **Catatan pembicara** lengkap dengan perkiraan detik per slide.

| | |
|---|---|
| ![Slide berisi papan teks dan foto sapuan kuas](docs/media/latar-belakang.jpg) | ![Slide berisi foto polaroid yang digantung pada benang](docs/media/kegiatan.jpg) |
| ![Slide berisi grafik batang dan kartu angka](docs/media/hasil.jpg) | ![Slide berisi diagram alir dan garis waktu](docs/media/tahapan.jpg) |

### Galeri komponen

[![Demo komponen: rumus, grafik, diagram alir, laptop, dan garis waktu](docs/media/galeri.webp)](https://dafaafdh.github.io/slide-morph-sinematik/media/galeri.mp4)

## Memasang

**Aplikasi Claude (web atau desktop)**

1. Unduh `slide-morph-sinematik.skill` dari [halaman rilis](https://github.com/dafaafdh/slide-morph-sinematik/releases/latest).
2. Buka pengaturan skill di Claude, lalu unggah file itu.

**Claude Code**

```bash
git clone https://github.com/dafaafdh/slide-morph-sinematik.git
mkdir -p ~/.claude/skills
cp -r slide-morph-sinematik/slide-morph-sinematik ~/.claude/skills/
```

**AI lain**

Berikan folder `slide-morph-sinematik/` dan minta AI membaca `SKILL.md` lebih dulu. AI itu harus bisa membaca berkas dan menjalankan Python.

Setelah terpasang, cukup minta, misalnya:

> Buatkan PPT sinematik untuk sidang laporan magangku, 15 menit.

## Yang perlu kamu siapkan

Skill akan menanyakan ini saat pertama dipakai.

| Wajib | Sangat membantu |
|---|---|
| Topik, tujuan, dan penonton | Suasana foto dan benda untuk maskot |
| Bahan isi: laporan, catatan, atau data | Foto sendiri dan tangkapan layar |
| Lama presentasi | Izin mengunduh foto berlisensi bebas |
| | Cerita di balik angka: hasil di luar dugaan, alasan, dan kendala |
| | Contoh tulisanmu, supaya gayanya mengikuti kamu |
| | Warna, logo, dan contoh gaya |
| | Susunan bagian yang diwajibkan |
| | Tautan bila ada demo langsung |

**Bahan isi paling menentukan mutu teksnya.** Dengan laporan atau data, slide berisi angka dan temuanmu. Kalau hanya memberi topik, AI akan bertanya dulu beberapa fakta. Jawab dengan angka dan kejadian nyata supaya kalimatnya tidak umum.

Perangkat yang dibutuhkan:

- PowerPoint 2019, 2021, atau Microsoft 365. Versi lebih lama hanya menampilkan transisi pudar.
- Huruf gratis [Barlow Condensed](https://fonts.google.com/specimen/Barlow+Condensed) dan [Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans), dipasang sebelum PPT dibuka.
- Python 3.10 ke atas.

## Mencoba contohnya

Cara tercepat: unduh [terumbu-karang.pptx](contoh/terumbu-karang.pptx), buka di PowerPoint, lalu tekan F5.

Untuk merakitnya sendiri:

```bash
pip install -r requirements.txt
python slide-morph-sinematik/scripts/contoh_deck.py contoh/aset hasil.pptx
python contoh/galeri.py
```

Satu slide cukup ditulis sebagai teks biasa. Letak, foto, animasi, dan Morph diatur oleh perakit:

```
## Kondisi Awal Teluk
bagian: Latar Belakang
sub: Karang rusak mengancam mata pencaharian warga
detik: 40
sumber: Laporan survei 2022, hlm. 12
- 18% | tutupan karang hidup
- 24 | titik penyelaman
- 1.200 | keluarga nelayan
catatan: Kami menyelam di 24 titik sebelum program dimulai.
```

```bash
python slide-morph-sinematik/scripts/siapkan.py proyek          # membuat folder kerja dan contoh naskah
cd proyek
python ../slide-morph-sinematik/scripts/rakit.py naskah.md hasil.pptx --draf
python ../slide-morph-sinematik/scripts/render.py hasil.pptx render
```

Tersedia 13 susunan slide, termasuk grafik batang, alur, jadwal, foto gantung, tabel, laptop, dan rumus. Perakit menolak naskah yang salah format atau berisi angka tanpa sumber, dan menyebutkan cara membetulkannya. Slide yang butuh bentuk khusus tetap bisa ditulis dengan Python.

## Memeriksa teks saja

Pemeriksa teks bisa dipakai pada PPT apa pun, tidak harus buatan skill ini.

```bash
python slide-morph-sinematik/scripts/periksa_teks.py presentasi.pptx
```

Ia menandai kata kosong, kontras palsu, kalimat terlalu panjang, slide tanpa fakta, angka yang tidak ada di catatan fakta, dan catatan yang hanya membacakan slide. Untuk PPT di luar skill ini, judul dan isi bisa tercampur dalam laporannya. Lolos pemeriksaan belum berarti teksnya bagus, jadi tetap baca sendiri.

## Isi repositori

```
slide-morph-sinematik/     folder skill
  SKILL.md                 alur kerja dan pesan untuk pengguna baru
  references/              panduan penulisan, desain, aset, kerangka, fungsi, pemeriksaan
  scripts/                 perakit naskah, mesin slide, pencari foto, penghapus latar, pemeriksa teks dan tata letak
  assets/burung/           maskot burung terbang
contoh/                    dua PPT contoh beserta kode dan fotonya
docs/media/                video dan gambar README
```

| Panduan | Isinya |
|---|---|
| [naskah.md](slide-morph-sinematik/references/naskah.md) | Format naskah dan pilihan susunan slide |
| [mesin.md](slide-morph-sinematik/references/mesin.md) | Semua fungsi, parameter, dan pola susunan slide |
| [desain.md](slide-morph-sinematik/references/desain.md) | Warna, huruf, cara kerja Morph, dan nilai animasi |
| [penulisan.md](slide-morph-sinematik/references/penulisan.md) | Mengumpulkan fakta, pola teks tiap elemen, dan ciri tulisan AI |
| [aset.md](slide-morph-sinematik/references/aset.md) | Mencari foto, lisensi, menghapus latar, maskot |
| [isi.md](slide-morph-sinematik/references/isi.md) | Susunan bagian dan perhitungan waktu |
| [pemeriksaan.md](slide-morph-sinematik/references/pemeriksaan.md) | Daftar periksa dan masalah yang sering muncul |

## Batasan

- Contoh diuji di Windows dengan PowerPoint desktop. Mac dan Linux belum diuji.
- `render.py` memakai PowerPoint di Windows. Di Mac dan Linux ia memakai LibreOffice, tetapi bagian itu belum diuji. Rinciannya ada di [pemeriksaan.md](slide-morph-sinematik/references/pemeriksaan.md).
- Transisi Morph belum diuji di Google Slides, Canva, dan LibreOffice.
- Bila hurufnya tidak terpasang, PowerPoint menggantinya dan susunan teks bisa berubah.

Menemukan masalah? Tulis di [Issues](https://github.com/dafaafdh/slide-morph-sinematik/issues) dengan versi PowerPoint, tangkapan layar, dan potongan kode slide-nya.

## Lisensi

Kode, panduan, dan maskot burung memakai [lisensi MIT](LICENSE). Foto contoh milik pembuatnya masing-masing dengan lisensi domain publik, CC BY 4.0, dan CC BY-SA 4.0. PPT contoh serta gambar dan video demo dibagikan dengan CC BY-SA 4.0. Rinciannya ada di [KREDIT.md](contoh/aset/KREDIT.md).

## English summary

An agent skill that builds cinematic PowerPoint decks. Each transition works like a camera move: the next slide's content waits off-screen and Morph slides everything in together. Decks include realistic photos, objects crossing the frame, automatic animations, a clickable table of contents, LaTeX formulas, and speaker notes with timing. The output is a normal, editable `.pptx`.

Download the `.skill` file from [Releases](https://github.com/dafaafdh/slide-morph-sinematik/releases/latest) and upload it in Claude's skill settings, or copy the `slide-morph-sinematik/` folder to `~/.claude/skills/`. You need PowerPoint 2019 or later, Python 3.10+, and the two free fonts linked above. The documentation is in Indonesian, but the skill can produce decks in other languages.
