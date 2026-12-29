"""Galeri komponen: rumus, grafik, alur, laptop, QR, garis waktu, dan benda bersama. Semua angka hanya contoh.

  python contoh/galeri.py          (dijalankan dari folder utama repo)
"""
import sys
from pathlib import Path
SINI = Path(__file__).resolve().parent
sys.path.insert(0, str(SINI.parent/"slide-morph-sinematik"/"scripts"))
from mesin import *
from grafik import gaya, simpan
import matplotlib.pyplot as plt

ASET, tema = SINI/"aset", Tema()
c = gaya(tema); f, ax = plt.subplots(figsize=(6.4, 3.8)); T = ["2021", "2022", "2023", "2024"]
ax.bar(T, [21, 28, 35, 41], color=c["pembanding"], width=.55); ax.plot(T, [24, 36, 52, 78], color=c["sorot"], lw=3.5, marker="o"); ax.set_ylabel("Pengguna (ribu)"); simpan(f, ASET, "pengguna")
d = Deck("Galeri Komponen", aset=ASET, tema=tema, maskot=["burung"], istilah_asing=["recall", "slide", "Morph"])


@d.slide("pembuka", latar="dalam", detik=15, catatan="Pembuka galeri tanpa foto latar.")
def _(k):
    k.judul("GALERI\nKOMPONEN", x=.8, y=1.5, uk=84)
    k.kotak(.8, 4.8, 3.4, 1.1, "sorot", [("92,5%", 40, "gelap", True)], bersama="angka")


@d.slide("rumus", "Rumus", "Dirender dari LaTeX", catatan="Rumus ditulis sebagai kode LaTeX.")
def _(k):
    k.judul("Rumus", "Ditulis dengan LaTeX, tampil tajam di layar besar")
    k.rumus(r"F_1=\frac{2PR}{P+R}", .7, 2.1, 5.8, 3.0, "Skor F1", "P presisi, R recall"); k.rumus(r"\hat{p}=\frac{\sum_i w_i y_i}{\sum_i w_i}", 6.8, 2.1, 5.8, 3.0, "Proporsi berbobot", "w bobot, y nilai pengamatan")
    k.kotak(.7, 5.55, 2.0, .8, "sorot", [("92,5%", 28, "gelap", True)], bersama="angka"); k.teks(2.95, 5.6, 8, .7, "Angka ini berpindah dari slide sebelumnya sebagai benda bersama", 18)


@d.slide("grafik", "Grafik", "Matplotlib bertema", latar="hangat", catatan="Grafik tersingkap dari kiri.")
def _(k):
    k.judul("Grafik", "Warna dan hurufnya mengikuti tema")
    k.grafik("pengguna", .8, 2.0, 7.1, "Grafik pengguna per tahun"); k.deret_kartu(8.5, 2.2, 4.0, 4.1, [("78 ribu", "pengguna 2024"), ("3,3 kali", "dibanding 2021")], sela=.45, tegak=True, pin=True)


@d.slide("alur", "Diagram Alir", "Bentuk baku", catatan="Bentuk simpul mengikuti kebiasaan diagram alir.")
def _(k):
    k.judul("Diagram Alir", "Simpul, percabangan, dan panah siku")
    k.simpul(.8, 2.6, 2.2, 1, "Mulai", "ujung"); k.simpul(3.9, 2.2, 3.0, 1.8, "Data\nlengkap?", "putusan"); k.simpul(7.8, 2.6, 2.2, 1, "Olah data"); k.simpul(10.9, 2.6, 1.8, 1, "Selesai", "ujung"); k.simpul(4.2, 5.1, 2.4, 1, "Lengkapi\ndata", "data")
    k.panah((3.0, 3.1), (3.85, 3.1)); k.panah((6.9, 3.1), (7.75, 3.1)); k.panah((10.0, 3.1), (10.85, 3.1)); k.panah((5.4, 4.0), (5.4, 5.05)); k.panah((4.3, 5.6), (1.9, 5.6), (1.9, 3.65)); k.teks(7.0, 2.65, .7, .35, "Ya", 16); k.teks(5.55, 4.3, 1, .35, "Tidak", 16)


@d.slide("aplikasi", "Aplikasi", "Laptop dan QR", latar="hangat", catatan="Tombol membuka tautan saat presentasi.")
def _(k):
    k.judul("Tampilan Aplikasi", "Tangkapan layar, kode QR, dan tombol tautan")
    k.laptop("layar", .9, 2.0, 7.2, "Contoh tangkapan layar"); k.qr("https://github.com/dafaafdh/slide-morph-sinematik", 9.4, 2.3, 2.5); k.tombol("Buka Repositori", 9.15, 5.3, 3.0, url="https://github.com/dafaafdh/slide-morph-sinematik")


@d.slide("jadwal", "Garis Waktu", "Batang jadwal", catatan="Batang tumbuh saat slide tiba.")
def _(k):
    k.judul("Garis Waktu", "Batang tumbuh saat slide tiba")
    k.garis_waktu(2.3, ["Januari", "Februari", "Maret"], [("Persiapan", "dua minggu", 0, .6, "sorot"), ("Pelaksanaan", "tujuh minggu", .6, 2.4, "utama"), ("Laporan", "tiga minggu", 2.2, 3, "kedua")])


d.simpan(SINI/"galeri.pptx")
