# Format naskah.md

`rakit.py` membaca berkas ini dan mengatur letak, ukuran, foto, animasi, dan Morph sendiri. Contoh lengkap yang bisa langsung dirakit ada di `scripts/contoh_naskah.md`. Salin bentuknya, ganti seluruh isinya.

## Aturan dasar

1. Bagian atas berisi pengaturan deck, satu `kunci: isi` per baris.
2. Setiap slide dimulai dengan `## Judul Slide`. Judul tidak boleh sama dengan slide lain.
3. Di bawah judul ada baris `kunci: isi`, lalu butir yang diawali `- `, lalu `catatan:` paling akhir.
4. Bagian dalam satu butir dipisahkan ` | `.
5. Jangan memakai huruf tebal, `###`, emoji, atau butir bertingkat. Tidak ada artinya di sini.

## Pengaturan deck (bagian atas)

| Kunci | Isi | Wajib |
|---|---|---|
| `judul` | judul presentasi | ya |
| `penyaji` | nama penyaji | ya |
| `suasana` | pilih satu: `kota`, `laut`, `hutan`, `senja`, `lab`. Menentukan warna | ya |
| `foto` | nama foto di `aset/latar` tanpa `.jpg`, dipisah koma. Dipakai bergiliran | ya, bila ada foto |
| `maskot` | nama PNG/GIF di `aset/objek`, atau `tidak`. Bila tidak ditulis dipakai `burung` yang sudah tersedia | tidak |
| `lintas` | benda yang melintas saat transisi, nama PNG di `aset/objek` | tidak |
| `asing` | istilah asing yang dicetak miring, dipisah koma. Nama produk, singkatan (SKU), dan kata yang sudah ada di KBBI tidak termasuk | tidak |
| `warna` | hanya bila pengguna meminta warna tertentu. Enam kode hex dipisah koma, urutannya gelap, terang, utama, sorot, kedua, penanda: `0B2A63, FBF6E9, 123C8C, F5B301, 4E9A3B, D7263D`. `utama` harus tua karena tulisannya putih | tidak |
| `daftar isi` | `ya` atau `tidak`. Bawaannya muncul bila deck punya 12 slide atau lebih dan 3 bagian | tidak |

## Kunci tiap slide

| Kunci | Isi |
|---|---|
| `bagian` | `Nama Bagian` atau `Nama Bagian | keterangan pendek`. Hanya pada slide pertama tiap bagian |
| `sub` | temuan slide itu, satu kalimat, paling banyak 12 kata |
| `detik` | lama bicara, angka saja |
| `susunan` | lihat tabel di bawah. Boleh dikosongkan |
| `sumber` | asal angka di slide ini |
| `foto` | foto khusus slide ini, atau `tidak`. Tambahkan ` balik` pada pembuka dan penutup bila objek foto menabrak judul: `foto: laut balik` |
| `tombol` | `Tulisan Tombol -> Judul Slide Tujuan` atau `Tulisan Tombol -> https://...` |
| `lewati` | `Judul Slide Tujuan`. Tombol kecil untuk melompati slide demo |
| `lampiran` | `ya` untuk slide cadangan tanya jawab |
| `catatan` | kalimat yang diucapkan penyaji |

## Memilih susunan

Tanyakan: isi slide ini apa? Ambil baris pertama yang cocok.

| Isi slide | `susunan` | Bentuk butir | Paling banyak |
|---|---|---|---|
| Slide pertama | `pembuka` (otomatis) | `- Nama`, `- Lembaga` | 4 |
| Perbandingan angka sejenis | `batang` | `- nama \| 41% \| sorot` ("sorot" hanya untuk satu batang). Kartu di samping: `- kartu \| +23 poin \| keterangan` | 7 batang |
| Angka penting yang berdiri sendiri | `kartu` (otomatis) | `- 18% \| apa yang dihitung` | 6 |
| Langkah yang berurutan | `alur` | `- nama langkah \| keterangan pendek` | 5 |
| Jadwal | `waktu` (otomatis) | `kolom: Januari, Februari, Maret` lalu `- nama \| keterangan \| Januari \| Februari` | 4 |
| Tujuan, simpulan, saran | `nomor` (otomatis) | `- satu kalimat` | 5 |
| Sebab, alasan, bagian, kendala | `papan` (otomatis) | `- kepala 1-3 kata \| satu kalimat` | 6 |
| Foto kegiatan | `foto` | `- namafoto \| keterangan`. Berkasnya di `aset/foto`; yang belum ada menjadi placeholder | 4 |
| Tangkapan layar aplikasi | `layar: namafile` | butir papan di sampingnya | 3 |
| Rumus | `rumus: \frac{a}{b}` | arti tiap lambang | 3 |
| Grafik buatan sendiri | `grafik: namafile` | butir papan di sampingnya | 3 |
| Tabel | `tabel` (otomatis) | baris `\| a \| b \|` | 9 baris |
| Slide terakhir | `penutup` (otomatis bila tanpa butir) | | |

Pada naskah asli, tulis ` | ` biasa tanpa garis miring terbalik.

Dua slide berurutan sebaiknya tidak memakai susunan yang sama. Bila sebuah slide mencampur angka dan kalimat, tulis saja keduanya; perakit menaruh angka di kartu dan kalimat di papan.

## Pesan perakit dan artinya

| Pesan | Yang dilakukan |
|---|---|
| `SALAH ...` | Tidak dirakit. Betulkan baris yang disebut, jalankan lagi |
| `SARAN ...` | Tetap dirakit. Betulkan bila bisa |
| `TEKS 4: ...` | Tulis ulang teks slide 4 dengan fakta menurut `penulisan.md` |
| `BELUM DIRAKIT ... [isi:]/[cek:]` | Tanyakan isinya kepada pengguna |
| `PERHATIAN ... teks tidak muat`, `dikecilkan` | Pendekkan teks di naskah, jangan mengecilkan huruf |
| `PERHATIAN ... belum ada, dipasang placeholder` | Taruh fotonya di folder yang benar, atau sampaikan kepada pengguna |

## Mengganti satu slide dengan susunan sendiri

Hanya bila tidak ada susunan yang cocok. Buat `deck.py`; fungsi `k.*` ada di `mesin.md`:

```python
import sys; sys.path.insert(0, r"FOLDER_SKILL/scripts")
from rakit import rakit

def peta(k):
    k.judul("Peta Lokasi", "Enam titik berada di sisi barat teluk")
    k.gambar("peta", 1.0, 2.1, 7.5)
    k.papan(9.0, 2.1, 3.6, 1.6, "Sisi Barat", "Arus tenang sepanjang tahun.")

rakit("naskah.md", "hasil.pptx", ubah={"Peta Lokasi": peta})
```

Judul pada `ubah` harus sama persis dengan judul di naskah.
