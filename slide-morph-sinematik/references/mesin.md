# Mesin slide: semua fungsi

Hanya dibaca bila menulis kode slide sendiri. Untuk pekerjaan biasa cukup `naskah.md` dan `rakit.py`.

Letak dan ukuran dalam inci pada kanvas 13,333 × 7,5. Titik (0, 0) di kiri atas.

Isi: [Deck](#deck) · [Foto latar](#foto-latar) · [Tulisan](#tulisan) · [Kotak dan kartu](#kotak-dan-kartu) · [Foto dan benda](#foto-dan-benda) · [Data dan diagram](#data-dan-diagram) · [Navigasi](#navigasi) · [Efek](#efek) · [Benda bersama](#benda-bersama) · [Pola susunan](#pola-susunan) · [Aturan penting](#aturan-penting)

## Deck

```python
d = Deck("Judul", aset="aset", tema=Tema(...), penulis="", maskot=["burung"], lintas=["mobil", "bus"],
         istilah_asing=["machine learning"], durasi=1500, bahasa="id")
```

- `maskot`: nama berkas di `aset/objek` (PNG transparan atau GIF), atau `"burung"` bawaan. Dua nama memberi variasi. Gambar sebaiknya menghadap kanan; mesin membuat versi cerminnya. Untuk GIF, sediakan `nama-balik.gif` bila ingin versi menghadap kiri.
- `lintas`: benda yang melintas di depan kamera saat transisi. Bila kosong dipakai awan buatan dan maskot yang dikaburkan.
- `istilah_asing`: dicetak miring otomatis di semua tulisan.
- `Tema(gelap, terang, utama, sorot, kedua, penanda, huruf_judul, huruf_isi)`: warna hex tanpa `#`.

```python
@d.slide(kunci, bagian=None, ket_bagian="", foto=None, arah=None, catatan="", detik=40, latar="terang",
         tulisan=None, maskot=True, lintas=True, hiasan=(), navigasi=True)
def _(k): ...
```

- `kunci`: nama unik, dipakai tombol dan daftar isi.
- `bagian`: hanya pada slide pertama tiap bagian. Menghasilkan kartu daftar isi, section PowerPoint, dan penanda di kanan bawah.
- `latar`: `terang`, `hangat` (untuk membedakan satu bagian), `dalam` (gelap, untuk pembuka dan pembatas; tulisan menjadi putih).
- `arah`: `kanan`, `bawah`, `kiri`, `atas`, yaitu arah kamera menuju slide berikutnya. Biarkan kosong supaya digilir. Jangan memakai arah yang berlawanan pada dua slide berurutan.
- `maskot`: `False`, atau daftar `(urutan maskot, x, y, lebar, putaran, hadap kiri 0/1)`. `lintas`: `False`, atau daftar `(nama, lebar, (x0, y0), (x1, y1), putaran0, putaran1)` dengan titik awal dan akhir di luar layar.
- `hiasan`: benda diam di pojok depan, `(objek, x, y, lebar, putaran, (dx, dy))`; `dx, dy` = dari mana datangnya.

`d.daftar_isi(judul="Daftar Isi", **sama_dengan_slide)`, `@d.lampiran(kunci, catatan)`, `d.simpan("hasil.pptx")`. `simpan` mencetak jumlah slide, menit, dan daftar PERHATIAN; selesaikan semuanya.

## Foto latar

Nama merujuk ke `aset/latar`. `foto` boleh satu atau daftar.

- `bawah(nama, y=2.6, potong=(0, 1), pudar=.35)`: selebar layar di bagian bawah, tepi atas memudar. `potong` mengambil sebagian tinggi foto.
- `samping(nama, x=7.9, y=-.1, w=7.6)`: sisi kanan, tepi kiri memudar.
- `kuas(nama, x=7.7, y=.9, w=6.4, benih=2)`: berbentuk sapuan kuas; ganti `benih` untuk bentuk lain.
- `penuh(nama, gelap=.35, balik=False, zoom=1.0, fokus=(.5, .5))`: satu layar penuh, tulisan putih.

## Tulisan

- `k.judul(teks, sub=None, x=.7, y=.5, w=9.0, uk=46)`: `\n` untuk dua baris. `sub` satu kalimat keterangan. Sisakan kanan atas untuk maskot.
- `k.teks(x, y, w, h, teks, uk=18, warna=None, judul=False)`: langsung di latar polos saja.

Semua tulisan diukur dengan huruf aslinya dan diperkecil otomatis bila tidak muat. Bila tetap tidak muat, muncul PERHATIAN: ringkas kalimatnya.

## Kotak dan kartu

- `k.kartu(x, y, w, h, kepala, isi="", rot=None, pin=False, warna="utama", uk=None, efek="denyut")`: angka atau gagasan pendek. Angka singkat otomatis lebih besar.
- `k.deret_kartu(x, y, w, h, [(kepala, isi), ...], sela=.3, tegak=False, **opsi_kartu)`: berjajar mendatar, atau menurun dengan `tegak=True`.
- `k.papan(x, y, w, h, kepala, isi, uk=18)`: kalimat rata kiri, aman di atas foto.
- `k.daftar_nomor(x, y, w, [kalimat, ...], h=.9)`: tujuan, simpulan, saran.
- `k.kotak(x, y, w, h, warna, [(teks, ukuran, warna, judul)], bentuk=BENTUK.OVAL, ...)`: bentuk bebas.

Nama warna: `putih gelap terang utama sorot kedua penanda`.

## Foto dan benda

- `k.polaroid(foto, x, y, w, ket, rot=-3, rasio=16/9, pin=True)`: `None` = placeholder.
- `k.jemuran(y, [(foto, ket), ...], n=1, rasio=16/9)`: foto tergantung pada benang; `n` 1 atau 2 memilih bentuk benang.
- `k.objek(nama, x, y, w, rot=0, kabur=0)`: guntingan, melayang pelan.
- `k.gambar(berkas, x, y, w, alt)`: logo, peta, gambar lain. `k.laptop(tangkapan, x, y, w)`: tangkapan layar di laptop, tinggi sekitar 0,58 × lebar.
- `k.qr(url, x, y, w)`.

## Data dan diagram

- `k.batang(x, y, w, [(nama, nilai, label, warna), ...], dy=.62, tb=.42, lebar_nama=2.4)`: batang tumbuh saat slide tiba. Beri warna `sorot` hanya pada yang dibicarakan.
- `k.grafik(nama, x, y, w)`: PNG dari `grafik.py`, tersingkap dari kiri.
- `k.garis_waktu(y, [periode], [(nama, ket, mulai, akhir, warna)])`: `mulai` dan `akhir` dalam satuan kolom, boleh pecahan.
- `k.alur(x, y, w, h, [teks atau (teks, jenis)])`: alur mendatar. Jenis: `ujung proses data putusan`.
- `k.simpul(x, y, w, h, teks, jenis)` dan `k.panah((x, y), (x, y), ...)`: diagram bercabang. Beri panah jarak 0,05 dari tepi simpul.
- `k.rumus(tex, x, y, w, h, kepala, ket)`: kartu putih berisi rumus. `k.tabel(x, y, [lebar kolom], [[baris]], uk, tb)`: paling banyak sekitar 6 baris di slide utama; tabel panjang untuk lampiran.

## Navigasi

- `k.tombol(teks, x, y, w, ke="kunci")` atau `url="https://..."`.
- `k.tombol_lewati("Lewati Simulasi", ke="kunci")`: tombol kecil di baris bawah.
- `k.sumber("Sumber: ...")`: kiri bawah, satu baris.
- Penanda bagian dan tombol Daftar Isi dipasang otomatis.

## Efek

`efek=` pada kartu, kotak, gambar, dan objek: `denyut`, `muncul` (tidak ikut Morph, tampil belakangan satu per satu; untuk jawaban atau angka kejutan), `sapu`, `goyang`, `melayang`, `None`. Pakai `muncul` paling banyak pada satu kelompok per slide.

## Benda bersama

Beri `bersama="nama"` pada `k.kotak`, `k.teks`, atau `k.gambar` di dua slide berurutan. Benda itu tidak ikut bergeser bersama kamera, tetapi berubah letak, ukuran, dan warnanya dari slide satu ke slide berikutnya. Bagus untuk satu angka kunci yang mengecil menjadi label, atau peta yang membesar.

## Pola susunan

Ganti pola pada slide yang bersebelahan.

| Pesan | Susunan |
|---|---|
| Alasan atau konsep (3 butir) | tiga `papan` di kiri x .7 w 6.7, `kuas` di kanan |
| Dua sampai empat angka | `deret_kartu` di tengah, foto `bawah` y sekitar 3 |
| Perbandingan | `batang` di kiri, satu `kartu` angka selisih di kanan |
| Grafik | `grafik` w 6 sampai 7.5 di kiri, dua `kartu` tegak di kanan |
| Dokumentasi | `jemuran` 3 foto, di bawahnya `deret_kartu` rendah |
| Proses | `alur` di atas, penjelasan `papan` atau `garis_waktu` di bawah |
| Aplikasi | `laptop` di kiri, `papan` fitur di kanan |
| Tujuan atau simpulan | `daftar_nomor`, foto `bawah` rendah y sekitar 4.5 |

Batas aman: margin .7, isi di atas y 6.85, baris bawah y 6.98 untuk sumber dan navigasi, pojok kanan atas (x > 9.8, y < 1.4) untuk maskot.

## Aturan penting

- Fungsi slide dijalankan tiga kali (tampil, akan datang, sudah lewat). Jangan memakai nilai acak atau penghitung global di dalamnya, karena nama benda harus sama pada ketiganya supaya Morph memasangkannya.
- Pakai fungsi `k.*`; menambah bentuk langsung lewat python-pptx melewatkan pergeseran kamera. Bila terpaksa, tambahkan `k.a` pada x dan `k.b` pada y, dan beri nama unik berawalan `!!`.
- Ganti isi di `deck.py`, bukan di file .pptx, selama masih ada revisi. Suntingan manual hilang saat dirakit ulang.
- Foto olahan disimpan di `aset/olah`. Folder itu aman dihapus.
