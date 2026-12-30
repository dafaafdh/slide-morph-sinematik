# Menulis teks slide yang tidak terasa buatan AI

Baca ini sebelum menulis satu kalimat pun. Desain yang bagus tidak menolong teks yang kosong, dan teks adalah hal pertama yang dikenali penonton sebagai "buatan AI".

Isi: [Sebabnya](#sebabnya) · [Langkah 1: kumpulkan fakta](#langkah-1-kumpulkan-fakta) · [Langkah 2: tulis naskah](#langkah-2-tulis-naskah) · [Pola tiap elemen](#pola-tiap-elemen) · [Ciri tulisan AI](#ciri-tulisan-ai) · [Sebelum dan sesudah](#sebelum-dan-sesudah) · [Catatan pembicara](#catatan-pembicara) · [Langkah 3: sunting](#langkah-3-sunting) · [Bahasa dan nada](#bahasa-dan-nada)

## Sebabnya

Teks menjadi generik karena penulisnya tidak punya fakta, lalu mengisi ruang dengan kata sifat. "Program ini memberikan dampak yang signifikan" ditulis ketika tidak ada yang tahu dampaknya berapa. Karena itu obatnya bukan mengganti kata, melainkan mencari fakta. Bila faktanya tidak ada, hapus kalimatnya, kurangi slidenya, atau tanyakan kepada pengguna.

**Uji utama:** kalau kalimat itu bisa dipindah ke presentasi orang lain tanpa diubah, kalimat itu tidak layak ada di slide.

## Langkah 1: kumpulkan fakta

Baca seluruh bahan pengguna, lalu tulis `fakta.md` sebelum membuat kerangka:

```
| Fakta | Angka atau nama persis | Sumber | Dipakai di slide |
|---|---|---|---|
| Tutupan karang awal | 18% pada 24 titik, 2022 | laporan hlm. 12 | Kondisi Awal |
| Hal yang di luar dugaan | zona dangkal pulih lebih lambat | laporan hlm. 19 | Hasil |
```

Cari khusus empat hal ini, karena inilah yang membuat presentasi terasa ditulis orang yang mengerjakannya:

1. **Angka dengan pembandingnya.** Bukan hanya 41%, tetapi 41% dari sebelumnya 18%.
2. **Hal yang di luar dugaan.** Hasil yang berlawanan dengan dugaan awal, kesalahan yang ditemukan, cara yang diganti.
3. **Keputusan dan alasannya.** Mengapa cara A dipilih, bukan B.
4. **Batasan yang nyata.** Apa yang tidak diukur, tidak tersedia, atau belum diuji.

Bila pengguna hanya memberi topik, jangan langsung menulis. Ajukan paling banyak lima pertanyaan yang jawabannya fakta, misalnya:

- Apa yang kamu kerjakan sendiri, dan berapa lama?
- Berapa angka terpenting, dan dibandingkan dengan apa?
- Apa yang hasilnya tidak sesuai dugaan?
- Mengapa memilih cara itu?
- Satu hal apa yang harus diingat penonton setelah selesai?

Pertanyaan yang belum terjawab ditandai `[isi: jumlah responden]` di naskah. Jangan mengarang angka, nama, kutipan, atau pengalaman untuk menutup lubang. Lima slide berisi fakta lebih baik daripada dua puluh slide berisi basa-basi.

## Langkah 2: tulis naskah

Tulis `naskah.md` lebih dulu (format lengkapnya di `naskah.md` pada folder ini), lalu periksa dan perlihatkan kepada pengguna. Membetulkan teks di sini jauh lebih murah daripada setelah slide jadi.

```
## Kondisi Awal Teluk
bagian: Latar Belakang
detik: 40
sumber: Laporan survei 2022, hlm. 12
sub: Kerusakan karang langsung mengancam mata pencaharian warga
- 18% | tutupan karang hidup
- 24 | titik penyelaman
- 1.200 | keluarga bergantung pada ikan karang
catatan: Kami menyelam di 24 titik sebelum program dimulai. Karang hidupnya tinggal 18 persen. Di teluk ini ada 1.200 keluarga yang hidup dari ikan karang, jadi kerusakan ini langsung terasa di dapur mereka.
```

`bagian` cukup ditulis pada slide pertama tiap bagian. `detik` dijumlahkan oleh pemeriksa. Panjang catatan sekitar 1 sampai 2 kata per detik, karena sebagian waktu dipakai untuk berhenti dan menunjuk layar.

Baca hanya judul dan `sub` secara berurutan. Keduanya harus sudah bercerita: ada keadaan, ada tindakan, ada hasil. Kalau urutannya bisa diacak tanpa terasa aneh, ceritanya belum ada.

## Pola tiap elemen

| Elemen | Pola | Contoh |
|---|---|---|
| Judul | Topik, frasa benda 2 sampai 5 kata, tanpa titik, tanpa slogan | Tutupan Karang Hidup |
| Keterangan judul | Temuan slide itu, satu kalimat, paling banyak 12 kata | Zona pemulihan naik dari 18% menjadi 41% |
| Kartu angka | Angka, lalu apa yang dihitung beserta penyebutnya | **24** titik penyelaman |
| Kepala papan | Benda atau hal, 1 sampai 3 kata | Suhu Laut |
| Isi papan | Siapa atau apa, melakukan apa, faktanya. Satu kalimat, paling banyak 18 kata | Gelombang panas 2016 memutihkan karang di 9 dari 24 titik. |
| Diagram alir | Kata benda kerja, 1 sampai 3 kata, boleh ditambah jumlah | Penyaringan, 688 data |
| Tujuan | Kata kerja yang bisa diperiksa hasilnya | Mengukur perubahan tutupan karang selama tiga tahun |
| Simpulan | Menjawab tujuan dengan urutan yang sama, memakai angka | Tutupan karang naik 23 poin pada zona pemulihan. |
| Keterbatasan | Apa yang tidak diketahui, bukan permintaan maaf | Suhu air hanya dicatat dua kali setahun. |
| Saran | Tindakan dan objeknya, untuk siapa | Pemasangan pencatat suhu harian di tiga zona |

Aturan pendampingnya:

- Angka yang sudah menjadi kartu tidak diulang di keterangan dan papan pada slide yang sama. Keterangan boleh memuat angka bila angka itu tidak punya kartu, atau berupa selisih dari angka di kartu.
- Sebut nama yang sebenarnya: alat, tempat, metode, tahun. "Random Forest" lebih baik daripada "model canggih".
- Jumlah butir mengikuti isinya. Dua butir yang kuat tidak perlu ditambah butir ketiga supaya simetris.
- Kepala papan yang sejajar memakai bentuk kata yang sejajar, tetapi isi papannya tidak perlu sama panjang.
- Klaim tidak lebih luas daripada datanya. Bila yang disurvei 80 dari 412 rumah, tulis "51 dari 80 rumah membakar sampah", bukan "lebih dari separuh warga membakar sampah".
- `sub` tetap berisi temuan pada slide saran dan penutup. "Saran kami untuk desa" hanya mengulang judul, sedangkan "Pembeli saset dan pengurus tetap paling mendesak" memberi tahu sesuatu.
- Kekuatan klaim mengikuti bukti. Data pengamatan dibaca "berkaitan dengan", bukan "menyebabkan".
- Satu istilah untuk satu hal dari awal sampai akhir. Jangan berganti "responden", "partisipan", dan "peserta" untuk orang yang sama.

## Ciri tulisan AI

`periksa_teks.py` menandai sebagian besar ciri ini. Kalau tertanda, tulis ulang gagasannya dengan fakta. Mengganti kata dengan sinonim hanya memindahkan masalah.

**Kata kosong.** signifikan (tanpa uji statistik), komprehensif, holistik, inovatif, optimal, krusial, esensial, transformatif, sinergi, solusi cerdas, berdampak nyata, era digital, tidak dapat dipungkiri, memainkan peran penting, membuka wawasan, landasan yang kokoh, lebih dari sekadar. Dalam bahasa Inggris: delve, leverage, seamless, robust, pivotal, crucial, unlock, empower, game-changing, landscape, journey, in today's world.

**Bentuk kalimat.**
- Kontras palsu: "Bukan hanya X, tetapi juga Y." Langsung tulis Y.
- Tiga serangkai yang berulang: "cepat, akurat, dan andal". Sisakan yang bisa dibuktikan.
- Buntut yang menafsirkan: "..., sehingga menunjukkan pentingnya kolaborasi". Hentikan kalimat setelah faktanya.
- Pertanyaan pancingan: "Lalu, apa solusinya?" Tulis solusinya. Pertanyaan penelitian yang asli tetap boleh.
- Slogan sebagai judul: "Merajut Masa Depan Laut". Pakai topiknya.
- Titik dua dramatis: "Hasilnya: luar biasa".
- Menyambung gagasan dengan titik koma atau tanda pisah panjang. Pecah menjadi dua kalimat, atau pakai koma dan "dan".

**Susunan deck.** Setiap slide berisi tepat tiga butir, setiap butir sama panjang, setiap butir berpola "Kata Benda: penjelasan". Ada slide "Mengapa Ini Penting", "Dampak", atau "Masa Depan" tanpa isi baru. Penutup mengulang semuanya dengan kata yang lebih besar.

**Hiasan.** Emoji, tanda seru, huruf tebal di tengah kalimat, dan kutipan motivasi.

## Sebelum dan sesudah

Angka pada kolom kanan harus berasal dari bahan pengguna. Contoh ini memakai data karangan.

| Terasa buatan AI | Ditulis dari fakta |
|---|---|
| **Inovasi Berkelanjutan untuk Masa Depan Laut Kita** | **Pemulihan Terumbu Karang** |
| Terumbu karang memainkan peran krusial dalam menjaga keseimbangan ekosistem laut. | Sebanyak 1.200 keluarga di teluk ini hidup dari ikan karang. |
| Program ini memberikan dampak yang signifikan dan berkelanjutan. | Tutupan karang naik dari 18% menjadi 41% dalam tiga tahun. |
| Pendekatan holistik yang mengintegrasikan teknologi dan kearifan lokal | Warga memasang 410 rangka besi dan memotretnya setiap tiga bulan. |
| Tantangan: keterbatasan sumber daya | Hanya dua penyelam yang memiliki sertifikat. |
| Kolaborasi yang solid menjadi kunci keberhasilan tim. | Jadwal selam dibagi pada hari Minggu, jadi tidak ada titik yang terlewat. |
| Ke depannya, diharapkan program ini dapat terus dikembangkan secara optimal. | Teluk Utara menjadi lokasi berikutnya, dengan 150 rangka pada tahun pertama. |
| Leveraging data to unlock actionable insights | Nine of 24 sites bleached in 2016. We started there. |

Perhatikan bahwa versi kanan sering lebih pendek, tidak memuji diri sendiri, dan tidak menjelaskan mengapa pembaca harus terkesan.

## Catatan pembicara

Catatan adalah kalimat yang benar-benar diucapkan, jadi tulis seperti orang bicara kepada penonton itu.

- Mulai dari isinya. Hindari "Pada slide ini saya akan menjelaskan".
- Jangan membacakan ulang slide, termasuk menyebut lagi semua angka di grafik satu per satu. Tambahkan hal yang tidak tertulis: cara membaca grafik, alasan, kejadian di baliknya.
- Jelaskan istilah teknis dengan kata sehari-hari satu kali saja, di tempat istilah itu pertama muncul.
- Kalimat pendek, 8 sampai 18 kata, dengan panjang yang bervariasi.
- Tutup dengan jembatan hanya bila slide berikutnya memang menjawab sesuatu dari slide ini.

Contoh yang baik: "Yang di luar dugaan ada di zona dangkal. Rangkanya paling banyak, tetapi karangnya tumbuh paling lambat. Setelah dicek, airnya lebih keruh karena dekat muara."

Pengalaman, perasaan, dan penilaian pembicara hanya boleh ditulis bila pengguna menceritakannya. Tafsiran yang kamu tambahkan sendiri, misalnya dugaan penyebab, ditandai `[cek: ...]` supaya pengguna memutuskan. Pengguna yang akan mengucapkannya di depan orang, jadi ia harus setuju dengan setiap kalimat.

## Langkah 3: sunting

1. `python scripts/periksa_teks.py naskah.md`, lalu tulis ulang yang ditandai.
2. Untuk setiap kalimat, tanyakan: angka, nama, atau kejadian apa yang ada di dalamnya? Kalau tidak ada, isi atau hapus.
3. Coret kata sifat dan keterangan satu per satu. Kalau maknanya tidak berubah, biarkan tercoret.
4. Baca judul dan keterangan saja, dari awal sampai akhir. Ceritanya harus utuh.
5. Bacakan catatan pembicara dengan suara. Bagian yang membuat lidah tersandung ditulis ulang.
6. Cocokkan semua angka dengan `fakta.md`. Pemeriksa menandai angka yang tidak ada di sana, tetapi angka kecil yang kebetulan muncul pada fakta lain bisa lolos, jadi tetap cocokkan sendiri. Angka hasil hitungan, misalnya selisih, dicatat di `fakta.md` beserta caranya.
7. Perlihatkan naskah kepada pengguna sebelum merakit slide, dan sebutkan bagian yang masih `[isi: ...]` dan `[cek: ...]`. Keduanya tidak boleh tersisa di slide akhir.

Pemeriksa hanya mengenali pola. Teks bisa lolos semuanya dan tetap hambar, jadi langkah 2 dan 4 tidak boleh dilewati.

## Bahasa dan nada

- **Ikuti bahasa penonton.** Sidang dan seminar memakai bahasa baku dan bentuk "Pengumpulan Data", "Hasil Pengujian". Pitch dan komunitas boleh menyapa langsung, tetapi tetap berisi fakta.
- **Judul bagian tetap formal** untuk acara akademik: Latar Belakang, Tujuan, Metode, bukan "Kenapa Kami Peduli".
- **Bila ada tulisan pengguna** (laporan, unggahan, pesan), tiru pilihan kata dan panjang kalimatnya. Istilah yang ia pakai lebih tepat daripada istilah umum.
- **Ejaan bahasa Indonesia:** desimal dengan koma (0,82), ribuan dengan titik (1.200), rentang dengan tanda pisah pendek (2020–2024), "di" terpisah untuk tempat dan serangkai untuk kata kerja, istilah asing miring.
- **Kata yang mubazir:** pilih satu dari "agar supaya", "adalah merupakan", "demi untuk". Tulis "disebabkan oleh", bukan "disebabkan karena".
