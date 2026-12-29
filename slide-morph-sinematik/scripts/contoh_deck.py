"""Contoh lengkap semua komponen, topik terumbu karang. Semua angka di sini karangan untuk contoh.

  python contoh_deck.py <folder aset> <hasil.pptx>

Salin berkas ini sebagai titik awal, lalu ganti isinya. Tanpa aset pun tetap jalan: foto yang belum ada diganti placeholder atau dilewati.
"""
import sys
from mesin import *

aset, hasil = (sys.argv+["aset", "contoh.pptx"])[1:3] if len(sys.argv) > 2 else ("aset", "contoh.pptx")
tema = Tema(gelap="06344A", terang="F1F7EE", utama="0B6E82", sorot="FFC145", kedua="2F8F6B", penanda="E4572E")
d = Deck("Pemulihan Terumbu Karang", aset=aset, tema=tema, penulis="Nama Penyaji", maskot=["ikan", "penyu"], lintas=["penyu", "ikan"], istilah_asing=["bleaching", "reef star"])


@d.slide("pembuka", latar="dalam", foto=penuh("laut", gelap=.25, balik=True, zoom=1.4, fokus=(0, .5)), detik=30, catatan="Salam pembuka dan perkenalan singkat.", maskot=[(0, 9.0, 5.6, 1.4, 4, 1)])
def _(k):
    k.judul("PEMULIHAN\nTERUMBU KARANG", x=.75, y=1.35, w=8, uk=76)
    k.papan(.7, 4.75, 6.6, 1.35, None, ["Laporan program tiga tahun di Teluk Contoh", "Nama Penyaji, Lembaga Contoh"], 20, alfa=70)


d.daftar_isi(maskot=False)


@d.slide("latar-belakang", "Latar Belakang", "Kondisi awal terumbu", foto=kuas("karang"), detik=45, catatan="Tiga alasan program ini dimulai. Jelaskan bleaching dengan bahasa sehari-hari.")
def _(k):
    k.judul("Latar Belakang", "Tutupan karang hidup turun dalam sepuluh tahun terakhir")
    for i, (a, b) in enumerate((("Suhu Laut Naik", "Gelombang panas laut memicu bleaching pada karang."), ("Penangkapan Merusak", "Jaring dasar mematahkan koloni karang yang tumbuh lambat."), ("Mata Pencaharian", "Sebagian besar keluarga di pesisir bergantung pada ikan karang."))):
        k.papan(.7, 2.1+i*1.55, 6.7, 1.35, a, b)


@d.slide("fakta", foto=bawah("laguna", y=3.0), detik=40, catatan="Sebut tiga angka ini perlahan, beri jeda pada angka pertama.")
def _(k):
    k.judul("Kondisi Awal Teluk", "Hasil survei 24 titik penyelaman sebelum program dimulai")
    k.deret_kartu(.9, 2.7, 11.5, 2.3, [("18%", "tutupan karang hidup"), ("24", "titik penyelaman"), ("1.200", "keluarga nelayan")], sela=.5, pin=True)
    k.sumber("Sumber: data contoh, bukan data sebenarnya")


@d.slide("metode", "Metode", "Tahapan pemulihan", detik=50, catatan="Ikuti alur dari kiri ke kanan. Tekankan pemantauan yang berulang.")
def _(k):
    k.judul("Tahapan Pemulihan", "Fragmen dipasang pada reef star, lalu dipantau setiap tiga bulan")
    k.alur(.7, 2.3, 11.9, 1.05, [("Survei awal", "ujung"), ("Pemilihan\nlokasi", "data"), "Pemasangan\nfragmen", "Pemantauan", ("Evaluasi", "ujung")], uk=17)
    k.garis_waktu(3.8, ["2022", "2023", "2024", "2025"], [("Pemasangan fragmen", "tiga musim tanam", .4, 2.6, "utama"), ("Pemantauan", "setiap tiga bulan", 1.0, 4.0, "kedua")])


@d.slide("lapangan", detik=35, catatan="Ceritakan satu pengalaman singkat dari lapangan.")
def _(k):
    k.judul("Kegiatan Lapangan")
    k.jemuran(1.35, [("karang", "Survei awal"), ("belum-ada", "Foto menyusul"), ("laguna", "Lokasi pemulihan")], w=2.9, rasio=3/2)
    k.deret_kartu(1.6, 5.45, 10.1, 1.25, [("36", "kali pemantauan"), ("410", "rangka terpasang"), ("52", "relawan lokal")], sela=.5, uk=34, uk_isi=16)


@d.slide("hasil", "Hasil", "Perubahan tutupan karang", detik=55, foto=samping("karang", x=8.6, w=6.4), catatan="Bandingkan zona pemulihan dengan zona kontrol, bukan hanya sebelum dan sesudah.")
def _(k):
    k.judul("Tutupan Karang Hidup", "Zona pemulihan naik, zona kontrol hampir tetap", w=8)
    k.batang(.95, 2.4, 6.9, [("Pemulihan 2022", 18, "18%", "utama"), ("Pemulihan 2025", 41, "41%", "sorot"), ("Kontrol 2022", 19, "19%", "utama"), ("Kontrol 2025", 21, "21%", "utama")], dy=.82, tb=.55, uk=17)
    k.kartu(8.7, 2.5, 3.6, 2.2, "+23 poin", "kenaikan di zona pemulihan", pin=True, efek="muncul")
    k.sumber("Sumber: data contoh, bukan data sebenarnya")


@d.slide("simpulan", "Penutup", "Simpulan dan saran", foto=bawah("karang", y=4.3), detik=40, catatan="Tutup dengan ajakan yang jelas.")
def _(k):
    k.judul("Simpulan dan Saran")
    k.daftar_nomor(.7, 1.6, 8.8, ["Pemasangan rangka meningkatkan tutupan karang pada zona pemulihan.", "Pemantauan rutin oleh warga menjaga rangka tetap utuh.", "Program perlu diperluas ke dua teluk berikutnya."])
    k.tombol("Lihat Rincian Data", 9.8, 1.75, 2.8, ke="lampiran-data")


@d.slide("terima-kasih", latar="dalam", foto=penuh("laut", gelap=.35, balik=True, zoom=1.4, fokus=(0, .5)), detik=10, catatan="Buka sesi tanya jawab dan sampaikan terima kasih.", maskot=[(0, 9.0, 5.7, 1.2, -4, 0)])
def _(k): k.judul("Terima Kasih", x=.75, y=2.7, uk=84)


@d.lampiran("lampiran-data", catatan="Dipakai bila ada pertanyaan tentang angka per zona.")
def _(k):
    k.judul("Lampiran: Tutupan Karang per Zona", w=11.5, uk=40)
    k.tabel(.7, 1.6, [4.2, 2.4, 2.4, 2.4], [["Zona", "2022", "2025", "Perubahan"], ["Pemulihan", "18%", "41%", "+23 poin"], ["Kontrol", "19%", "21%", "+2 poin"]], 18, .56)
    k.papan(.7, 3.7, 11.4, .9, None, "Semua angka pada berkas contoh ini hanya ilustrasi.")


d.simpan(hasil)
