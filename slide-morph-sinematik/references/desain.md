# Desain, Morph, dan animasi

## Warna

Satu warna utama untuk kartu, satu warna gelap sekeluarga untuk papan dan tulisan, satu warna sorot terang untuk angka, satu pembeda, satu penanda untuk benang dan panah. Ambil warna utama dari foto (air, langit, daun, bata), dan warna sorot dari sisi berlawanan di roda warna. Latar terang selalu gradien lembut, bukan putih rata.

| Suasana | gelap | terang | utama | sorot | kedua | penanda |
|---|---|---|---|---|---|---|
| Langit dan kota (bawaan) | 0B2A63 | FBF6E9 | 123C8C | F5B301 | 4E9A3B | D7263D |
| Laut | 06344A | F1F7EE | 0B6E82 | FFC145 | 2F8F6B | E4572E |
| Hutan dan pertanian | 173A26 | F7F5E6 | 2C6B3F | F2B233 | 8A6A2F | C8432B |
| Senja, budaya, kuliner | 3B1C32 | FFF4E6 | 8C2F4B | FFB547 | 3F7D6E | E0533D |
| Laboratorium dan kesehatan | 0E3440 | F3F9F9 | 14707C | FFB84D | 5B7FBD | D9485F |

Tulisan putih di atas `utama`, `gelap`, dan `kedua` harus terbaca: pilih warna yang cukup tua. Semua bentuk memakai warna tema, sehingga pengguna masih bisa mengganti palet lewat Design > Variants > Colors.

## Huruf

Judul memakai huruf sempit dan sangat tebal (Barlow Condensed ExtraBold) supaya bisa besar tanpa memakan lebar. Isi memakai sans modern (Plus Jakarta Sans). Keduanya gratis di Google Fonts. Bila huruf tidak terpasang, PowerPoint menggantinya dan susunan berubah. Pilihannya: pasang di komputer presentasi, simpan dengan File > Options > Save > Embed fonts in the file, atau pakai pasangan bawaan Windows `huruf_judul="Bahnschrift Condensed"`, `huruf_isi="Segoe UI"`.

Ukuran: pembuka 74 sampai 84, judul 46, keterangan judul 20, angka kartu 38 sampai 46, kepala kartu 24 sampai 30, isi 16 sampai 20, keterangan foto 14 sampai 15, sumber 11 sampai 12.

## Bahasa bentuk

Kartu miring 1 sampai 4 derajat dengan selembar alas lebih muda di belakangnya dan paku payung. Papan tegak lurus, agak tembus pandang, untuk kalimat. Foto polaroid digantung pada benang yang melintang selebar layar. Bayangan lembut di mana-mana dengan warna gelap dari tema, bukan hitam. Campuran benda miring (cerita) dan tegak (data) membuat slide hidup tanpa berantakan.

## Cara Morph bekerja di sini

1. PowerPoint memasangkan bentuk yang namanya sama dan diawali `!!`. Dua bentuk senama dalam satu slide membuat pasangannya salah, jadi nama harus unik.
2. Slide k memuat isi slide k−1, k, dan k+1. Tetangganya digeser satu layar penuh menurut arah kamera. Saat pindah, isi lama keluar dan isi baru masuk serentak seperti kamera bergeser.
3. Benda yang menunggu di luar layar diberi jarak berbeda (0,5 sampai 4 kali layar) dan putaran tambahan 9 derajat. Karena semuanya bergerak dalam waktu yang sama, yang lebih jauh tampak lebih cepat dan tiba seolah bergantian.
4. Batang grafik menunggu dengan panjang hampir nol, lalu tumbuh sambil tiba.
5. Maskot datang dari dekat kamera (besar dan kabur), berhenti di pojok, lalu pergi mengecil.
6. Benda kabur melintas dari satu sisi ke sisi lain di lapisan terdepan. Tidak pernah terlihat saat slide diam.
7. Arah kamera digilir kanan, bawah, kanan, atas, kiri, bawah. Berbalik arah langsung membuat isi sebelum dan sesudah menumpuk di tempat yang sama.
8. Transisi 1,5 detik, dengan transisi pudar sebagai cadangan untuk versi PowerPoint lama. Lampiran memakai pudar karena dibuka tidak berurutan.

## Animasi setelah tiba

Semua `With Previous` mulai saat slide tampil, jadi tidak menambah klik.

| Gerakan | Untuk | Nilai yang terasa pas |
|---|---|---|
| melayang | maskot, guntingan | 0,1 sampai 0,16 inci, 1,9 sampai 2,6 detik, bolak-balik |
| ayun | polaroid gantung | 0,045 inci, 1,5 sampai 2 detik, waktu mulai berbeda |
| denyut | kartu angka | 106%, 0,26 detik, sekali, berurutan tiap 0,13 detik |
| muncul | jawaban, angka kejutan | 60% ke 105% ke 100%, 0,42 detik |
| sapu | grafik, panah alur | 0,26 sampai 0,6 detik |
| goyang | tangkai, daun di pojok | 2,2 derajat, 2,3 detik |

Gerakan terasa halus karena tiga hal: percepatan dan perlambatan 50% pada gerakan bolak-balik, waktu yang sedikit berbeda antarbenda supaya tidak serempak, dan jarak kecil. Gerakan terasa murahan bila jaraknya besar, kecepatannya tetap, atau semua benda bergerak bersamaan.

## Menghindari monoton

Dalam lima slide berurutan sebaiknya ada paling sedikit: tiga foto latar berbeda atau tanpa foto, dua jenis komponen utama, dan satu slide yang sangat lapang. Ganti `latar="hangat"` untuk satu bagian besar supaya penonton merasakan pergantian topik.
