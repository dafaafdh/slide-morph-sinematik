---
name: slide-morph-sinematik
description: Membuat presentasi PowerPoint (.pptx) sinematik dengan transisi Morph seperti gerakan kamera, foto realistis, kartu berpaku payung, benang gantung, benda yang melintas di depan layar, maskot bergerak, animasi otomatis, daftar isi interaktif, section, rumus LaTeX, dan teks slide berbasis fakta yang tidak terasa buatan AI. Gunakan skill ini setiap kali pengguna meminta PPT, slide, deck, atau presentasi yang keren, hidup, beranimasi, tidak kaku, "kayak di TikTok", memakai Morph, atau untuk sidang, seminar, laporan akhir, magang, studi independen, proposal, dan pitch, meskipun kata Morph tidak disebut. Also use for cinematic, animated, photo-realistic PowerPoint decks with Morph transitions in any language. Saat pertama dipakai, skill ini memberi tahu pengguna bahan apa saja yang perlu disiapkan. Bukan untuk sekadar membaca atau mengedit kecil file .pptx yang sudah ada.
---

# Slide Morph Sinematik

Hasilnya satu file .pptx yang seluruh isinya bisa disunting di PowerPoint. Presentasi diperlakukan sebagai satu dunia dan setiap transisi sebagai gerakan kamera: isi slide sebelum dan sesudahnya sudah menunggu di luar layar, lalu Morph menggeser semuanya bersama-sama. Itulah sebabnya hasilnya terasa seperti film, bukan seperti halaman yang berganti. Desain sudah ditangani mesin, sedangkan teks tidak. Kegagalan yang paling sering terjadi adalah slide yang indah dengan kalimat kosong. Baca `references/penulisan.md` sebelum menulis satu kalimat pun, termasuk untuk deck pendek.

**Jalur yang dipakai:** kamu menulis `naskah.md`, lalu `rakit.py` membuat PPT-nya. Kamu tidak perlu menulis kode atau menghitung letak. Kerjakan bagian 3 dari langkah 1 sampai 9 secara berurutan, dan jangan pindah langkah sebelum syarat "Selesai bila" terpenuhi. Setiap skrip mencetak apa yang salah dan apa langkah berikutnya, jadi baca keluarannya sampai baris terakhir.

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

## 2. Perintah yang dipakai

Ganti `SKILL` dengan alamat folder skill ini. Jalankan dari folder kerja. Bila `python` tidak dikenali, coba `python3` atau `py`.

```
python SKILL/scripts/siapkan.py proyek                          # langkah 1
python -X utf8 SKILL/scripts/periksa_teks.py naskah.md          # langkah 5
python -X utf8 SKILL/scripts/rakit.py naskah.md hasil.pptx      # langkah 7
python -X utf8 SKILL/scripts/render.py hasil.pptx render        # langkah 8
```

## 3. Langkah kerja

### Langkah 1. Siapkan folder

Jalankan `python SKILL/scripts/siapkan.py proyek`, lalu pindah ke folder `proyek`. Skrip membuat folder aset, `fakta.md`, dan contoh `naskah.md`, serta menyebut pustaka atau huruf yang belum ada beserta cara memasangnya. Jangan membuat folder kerja di dalam folder skill.

**Selesai bila** pustaka wajib tertulis OK.

### Langkah 2. Kumpulkan fakta

Baca seluruh bahan pengguna sampai habis, bukan hanya halaman awal. Isi `fakta.md`, satu baris per fakta: angka beserta pembandingnya, nama orang, tempat, dan alat, hal di luar dugaan, alasan setiap keputusan, dan batasan. Salin angka persis seperti di bahan, sertakan halamannya. Hasil hitunganmu sendiri, misalnya selisih, ditulis beserta caranya.

**Selesai bila** ada paling sedikit satu fakta untuk setiap slide yang direncanakan, dan setidaknya ada satu hal di luar dugaan, satu alasan keputusan, dan satu batasan. Bila tidak ada di bahan, tanyakan kepada pengguna. Jangan mengarang.

### Langkah 3. Susun kerangka

1. Hitung jumlah slide: menit × 60 ÷ 42. Contoh: 8 menit menjadi paling banyak 11 slide.
2. Pilih nama bagian dari `references/isi.md`, 3 sampai 8 bagian.
3. Tulis satu baris per slide: judul, lalu fakta mana yang menjadi isinya.
4. Cocokkan tujuan dengan hasil. Setiap tujuan harus dijawab paling sedikit satu slide hasil dan satu butir di slide Simpulan, dengan urutan yang sama. Bila hasilnya tidak ada di bahan, tulis apa adanya sebagai batasan.
5. Periksa lagi `fakta.md`: apakah ada fakta penting yang belum masuk slide mana pun?
6. Hapus slide yang tidak punya fakta. Jumlah slide boleh kurang dari hitungan nomor 1.

**Selesai bila** setiap slide punya fakta, dan urutannya bercerita: keadaan awal, tindakan, hasil, batasan.

### Langkah 4. Tulis naskah

Baca `references/naskah.md` (format) dan `references/penulisan.md` (cara menulis). Ganti seluruh isi `naskah.md`. Untuk setiap slide, tulis dengan urutan ini:

1. `## Judul`: topik, 2 sampai 5 kata. Bukan slogan, bukan pertanyaan.
2. `sub:` temuan slide itu dalam satu kalimat, paling banyak 12 kata.
3. `detik:` 35 sampai 50 untuk slide isi, 10 sampai 25 untuk pembuka dan penutup.
4. `susunan:` pilih dari tabel di `naskah.md`, atau kosongkan supaya dipilihkan.
5. Butir `- `. Angka ditulis `- angka | apa yang dihitung`. Kalimat ditulis `- kepala | satu kalimat`.
6. `catatan:` kalimat yang diucapkan, 1 sampai 2 kata per detik, berisi hal yang tidak tertulis di slide.

Yang belum diketahui ditulis `[isi: nama pembimbing]`. Dugaanmu sendiri ditulis `[cek: ...]`.

**Selesai bila** tidak ada lagi kalimat dari contoh terumbu karang, dan setiap slide berisi angka, nama, atau kejadian dari `fakta.md`.

### Langkah 5. Periksa teks

Jalankan `periksa_teks.py naskah.md`. Untuk setiap baris `TEKS`, tulis ulang kalimatnya dengan fakta. Mengganti kata dengan sinonim tidak menyelesaikan masalah. Ulangi sampai bersih. Sesudah itu baca sendiri dan jawab tiga pertanyaan ini untuk setiap kalimat:

- Bisakah kalimat ini dipindah ke presentasi orang lain tanpa diubah? Kalau bisa, tulis ulang.
- Apakah angkanya sama dengan di `fakta.md`?
- Apakah penyaji sendiri pernah mengatakan atau menulis ini? Kalau tidak, tandai `[cek: ...]`.

**Selesai bila** keluarannya `0 catatan teks`, dan judul beserta `sub` yang dibaca berurutan sudah menjadi cerita yang utuh.

### Langkah 6. Tunjukkan naskah, lalu siapkan foto

Perlihatkan kepada pengguna daftar judul dan `sub`, serta semua `[isi: ...]` dan `[cek: ...]`. Dalam pesan yang sama, minta izin mengunduh foto. Tunggu jawabannya, lalu:

1. Pilih satu suasana dan 3 sampai 6 foto pemandangan yang berkaitan dengan topik. Foto orang berjabat tangan, bola lampu, dan roda gigi terlihat murahan.
2. `python SKILL/scripts/cari_foto.py cari hasil_cari "gudang=warehouse interior" "rak=warehouse shelves"`. Kata kuncinya bahasa Inggris, dua atau tiga kata.
3. Buka gambar `hasil_cari/*.jpg`, pilih nomor yang lebar, tajam, dan tanpa tulisan.
4. `python SKILL/scripts/cari_foto.py ambil hasil_cari aset/latar gudang=3 rak=0`
5. Tulis namanya di baris `foto:` bagian atas naskah.

Bila tidak bisa mengunduh, minta pengguna menaruh foto di `aset/latar`. Tanpa foto pun PPT tetap jadi, tetapi katakan bahwa tampilannya akan lebih polos. Syarat foto, lisensi, benda lintas, dan maskot ada di `references/aset.md`.

**Selesai bila** foto ada di `aset/latar`, namanya tertulis di naskah, dan jawaban pengguna sudah masuk ke naskah.

### Langkah 7. Rakit

Jalankan `rakit.py naskah.md hasil.pptx`. Bila tertulis `BELUM DIRAKIT`, betulkan setiap baris `SALAH` di naskah lalu jalankan lagi. Jangan menyunting `rakit.py` atau `mesin.py`. Skrip ini sudah menjalankan `periksa.py`, jadi tidak perlu dijalankan terpisah. Arti setiap pesan ada di akhir `references/naskah.md`. Untuk melihat bentuknya sebelum semua data lengkap, tambahkan `--draf`.

**Selesai bila** tertulis `tata letak: tidak ada masalah`, atau setiap `PERHATIAN` yang tersisa sudah kamu pahami dan akan kamu sampaikan.

### Langkah 8. Lihat hasilnya

Jalankan `render.py hasil.pptx render`, lalu buka setiap `render/lembar-*.jpg`. Periksa satu per satu setiap slide:

| Yang terlihat | Perbaikan di naskah |
|---|---|
| Kata terpotong atau huruf mengecil sendiri | Pendekkan teksnya |
| Objek foto menabrak judul pembuka atau penutup | `foto: nama balik`, atau foto lain |
| Foto terlalu gelap, buram, atau tidak nyambung | Ganti dengan `foto: nama-lain` di slide itu |
| Tiga slide berurutan bentuknya sama | Ganti `susunan` salah satunya |
| Slide terasa kosong | Gabungkan dengan slide sebelahnya, jangan menambah kalimat |
| Slide terasa penuh | Pecah menjadi dua, atau pindahkan rincian ke `catatan` |

Rakit dan render ulang setelah membetulkan. Bila kamu tidak bisa melihat gambar, katakan terus terang dan minta pengguna memeriksanya. Jangan menulis "sudah diperiksa" bila belum.

**Selesai bila** kamu sudah melihat semua slide dari versi terakhir dan tidak ada masalah di tabel.

### Langkah 9. Serahkan

Kirim `.pptx` beserta: jumlah slide dan menit, foto yang masih placeholder, foto yang wajib dikreditkan (`aset/KREDIT.md`), huruf yang harus dipasang, dan apa yang belum diperiksa. Morph hanya terlihat di mode presentasi, jadi minta pengguna menekan F5 di komputer yang akan dipakai.

**Untuk hasil khusus** yang tidak tersedia di `naskah.md`, misalnya peta atau diagram bercabang, ganti satu slide saja dengan kode. Caranya ada di akhir `references/naskah.md` dan semua fungsinya di `references/mesin.md`. AI yang mahir boleh menulis seluruh deck lewat `scripts/contoh_deck.py`.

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
| "Terlalu panjang" | Buat versi ringkas ke berkas baru dari `naskah.md` yang disalin; pindahkan rincian ke lampiran. Jangan menimpa versi lama. |
| "Aku mau demo langsung" | `tombol: Buka Aplikasi -> https://...` dan `lewati: Judul Slide Berikutnya` di slide simulasi. |
| "Fotoku jangan ditampilkan dulu" | Pada `susunan: foto`, hapus berkasnya dari `aset/foto`; tempatnya menjadi placeholder. |
| "Teksnya kayak AI", "terlalu umum" | Jangan mengganti kata. Kembali ke `fakta.md`, tanyakan fakta yang kurang, lalu tulis ulang slide itu dari awal menurut `references/penulisan.md`. |
| "Gerakan maskot kaku" | Pakai GIF minimal 25 bingkai per detik dengan bagian tubuh yang benar-benar bergerak, bukan foto yang ditarik-ulur. |
| "Tampilkan rumus" | `rumus: \frac{a}{b}` di naskah, dirender dari LaTeX. |
| "Balik ke versi kemarin" | Simpan `hasil-v1.pptx`, `hasil-v2.pptx`, dan salinan `naskah.md` tiap kali disetujui. |

## 6. Bila dipakai AI lain

Isi skill ini teks dan Python biasa, jadi AI lain yang bisa membaca berkas dan menjalankan Python dapat mengikutinya: berikan seluruh folder ini dan minta AI membaca `SKILL.md` lebih dulu. AI yang tidak bisa menjalankan kode tetap dapat membantu menyusun `fakta.md` dan `naskah.md`, lalu pengguna menjalankan `rakit.py` sendiri. Katakan batas itu dengan jelas, jangan mengaku sudah membuat file.

## Isi folder

- `references/naskah.md`: format naskah, pilihan susunan, dan arti pesan perakit
- `references/mesin.md`: semua fungsi, parameter, dan pola susunan slide
- `references/desain.md`: warna, huruf, tata letak, Morph, animasi, dan cara membuat gerakan terasa halus
- `references/aset.md`: mencari foto, lisensi, menghapus latar, maskot
- `references/penulisan.md`: cara mengumpulkan fakta, pola teks tiap elemen, ciri tulisan AI, contoh sebelum dan sesudah
- `references/isi.md`: kerangka per jenis acara dan perhitungan waktu
- `references/pemeriksaan.md`: daftar periksa dan perbaikan masalah yang sering muncul
- `scripts/`: `siapkan.py`, `rakit.py`, `contoh_naskah.md`, `mesin.py`, `bahan.py`, `animasi.py`, `grafik.py`, `cari_foto.py`, `gunting.py`, `periksa_teks.py`, `periksa.py`, `lembar.py`, `render.py`, `contoh_deck.py`
- `assets/burung/`: maskot burung terbang siap pakai, dipanggil dengan nama `"burung"`
