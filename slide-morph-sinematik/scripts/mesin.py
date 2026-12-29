"""Mesin slide Morph sinematik.

Gagasan utama: seluruh presentasi adalah satu dunia, dan tiap transisi adalah gerakan kamera. Slide k memuat isinya sendiri
di layar, ditambah isi slide k-1 dan k+1 di luar layar pada arah kamera. PowerPoint Morph memasangkan bentuk bernama sama
('!!...') di dua slide, sehingga semua benda benar-benar bergeser, bukan sekadar berganti.

Pemakaian ringkas:

    from mesin import *
    d = Deck("Judul", aset="aset", tema=Tema(utama="0E6E83"), maskot=["burung"], lintas=["mobil"])

    @d.slide("pembuka", catatan="...", detik=30, latar="dalam", foto=bawah("kota", y=1.6))
    def _(k):
        k.judul("Judul Besar", x=.75, y=1.4, uk=74)

    d.daftar_isi()
    d.simpan("hasil.pptx")

Satuan letak dan ukuran: inci, pada kanvas 13,333 x 7,5. Lihat references/mesin.md untuk semua fungsi.
"""
import math, os, re, uuid
from dataclasses import dataclass, field
from pathlib import Path
from xml.sax.saxutils import quoteattr
from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.enum.dml import MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_SHAPE as BENTUK
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches as I, Pt
from animasi import Animasi
from bahan import Bahan

W, H = 13.333, 7.5
A_NS = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
KIRI, TENGAH, KANAN = PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.RIGHT
# nama warna yang dipakai di seluruh mesin -> warna tema PowerPoint
WARNA = dict(putih=T.BACKGROUND_1, gelap=T.TEXT_2, terang=T.BACKGROUND_2, utama=T.ACCENT_1, sorot=T.ACCENT_2, kedua=T.ACCENT_3, penanda=T.ACCENT_4)
ARAH = dict(kanan=(1, 0), kiri=(-1, 0), bawah=(0, 1), atas=(0, -1))


@dataclass
class Tema:
    """Enam warna (hex tanpa #) dan dua huruf. Semua bentuk memakai warna tema, jadi bisa diganti lagi dari PowerPoint."""
    gelap: str = "0B2A63"    # papan, tulisan di latar terang
    terang: str = "FBF6E9"   # ujung bawah gradien latar
    utama: str = "123C8C"    # kartu
    sorot: str = "F5B301"    # angka dan kepala kartu, tombol
    kedua: str = "4E9A3B"    # warna pembeda
    penanda: str = "D7263D"  # benang, paku payung, panah
    huruf_judul: str = "Barlow Condensed ExtraBold"
    huruf_isi: str = "Plus Jakarta Sans"


# ---------------------------------------------------------------- foto latar
def bawah(nama, y=2.6, potong=(0, 1), pudar=.35):
    """Foto selebar layar di bagian bawah; tepi atas memudar ke latar."""
    return dict(jenis="bawah", nama=nama, y=y, potong=potong, pudar=pudar)
def samping(nama, x=7.9, y=-.1, w=7.6):
    """Foto di sisi kanan; tepi kiri memudar."""
    return dict(jenis="samping", nama=nama, x=x, y=y, w=w)
def kuas(nama, x=7.7, y=.9, w=6.4, benih=2):
    """Foto berbentuk sapuan kuas."""
    return dict(jenis="kuas", nama=nama, x=x, y=y, w=w, benih=benih)
def penuh(nama, gelap=.35, balik=False, zoom=1.0, fokus=(.5, .5)):
    """Foto satu layar penuh yang digelapkan; tulisan otomatis putih. 
    Untuk menjauhkan objek utama dari judul: balik mencerminkan foto, zoom > 1 memperbesar, fokus (0-1, 0-1) memilih bagian yang diambil."""
    return dict(jenis="penuh", nama=nama, gelap=gelap, balik=balik, zoom=zoom, fokus=fokus)


# ---------------------------------------------------------------- mengukur tulisan
class Ukur:
    """Mengukur lebar tulisan dengan berkas huruf asli, supaya kata tidak terpotong dan teks tidak meluap."""
    def __init__(self, tema): self.f = {True: self._cari(tema.huruf_judul), False: self._cari(tema.huruf_isi)}; self.c = {}
    @staticmethod
    def _cari(nama):
        n = re.sub(r"\W", "", nama).lower(); awal = re.sub(r"\W", "", nama.split()[0]).lower(); calon = None
        D = [Path(os.environ.get("LOCALAPPDATA", "~")).expanduser()/"Microsoft/Windows/Fonts", Path(os.environ.get("WINDIR", "C:/Windows"))/"Fonts",
             Path("~/Library/Fonts").expanduser(), Path("/Library/Fonts"), Path("~/.fonts").expanduser(), Path("~/.local/share/fonts").expanduser(), Path("/usr/share/fonts")]
        for d in D:
            if not d.exists(): continue
            for f in d.rglob("*.[tToO][tT][fF]"):
                if not re.sub(r"\W", "", f.stem).lower().startswith(awal[:6]): continue
                try: kel, gaya = ImageFont.truetype(str(f), 20).getname()
                except Exception: continue
                k = re.sub(r"\W", "", kel).lower(); kg = k+re.sub(r"\W", "", gaya or "").lower()
                if n == kg or (n == k and (gaya or "").lower() in ("regular", "book", "extrabold", "roman")): return str(f)
                if n == k and "italic" not in (gaya or "").lower(): calon = str(f)
        return calon
    def lebar(self, t, uk, judul=False):
        """Lebar tulisan dalam inci."""
        if not self.f[judul]: return len(t)*uk/72*(.46 if judul else .56)
        if judul not in self.c: self.c[judul] = ImageFont.truetype(self.f[judul], 100)
        return self.c[judul].getlength(t)/100*uk/72*1.02
    def tinggi(self, baris, w):
        """(tinggi inci, benar bila semua kata muat) untuk daftar (teks, ukuran, judul)."""
        h, muat = 0, True
        for t, uk, jd in baris:
            n, x = 1, 0; sp = self.lebar(" ", uk, jd)
            for kata in t.split():
                l = self.lebar(kata, uk, jd); muat &= l <= w
                if x and x+sp+l > w: n += 1; x = l
                else: x += (sp if x else 0)+l
            h += n*uk/72*(1.10 if jd else 1.27)
        return h, muat
    def pas(self, baris, w, h, minimum=12):
        """Perkecil ukuran huruf sampai muat. Mengembalikan (baris baru, muat)."""
        for k in range(100, 54, -3):
            b = [(t, max(min(uk, minimum), round(uk*k/100*2)/2), jd) for t, uk, jd in baris]; hb, m = self.tinggi(b, w)
            if m and hb <= h: return b, True
        return b, False


# ---------------------------------------------------------------- bentuk dasar
def _bayang(q, blur, jarak, alfa, gelap):
    sp = q._element.spPr
    for e in sp.findall(qn("a:effectLst")): sp.remove(e)
    sp.append(etree.fromstring(f'<a:effectLst {A_NS}><a:outerShdw blurRad="{int(blur*12700)}" dist="{int(jarak*12700)}" dir="5400000" algn="ctr" rotWithShape="0"><a:srgbClr val="{gelap}"><a:alpha val="{alfa}000"/></a:srgbClr></a:outerShdw></a:effectLst>'))
def _tanpa_bayang(q): q._element.spPr.append(etree.fromstring(f'<a:effectLst {A_NS}/>'))
def _campur(h, k): return "".join(f"{int(int(h[i:i+2], 16)*k):02X}" for i in (0, 2, 4))


class Kanvas:
    """Tempat fungsi slide menaruh isi. Fungsi yang sama dijalankan tiga kali: saat slide tampil, akan datang, dan sudah lewat."""
    def __init__(self, deck, s, sp, sisi=0, arah=(0, 0)):
        self.d, self.s, self.sp, self.sisi = deck, s, sp, sisi
        self.a, self.b = arah[0]*W*sisi, arah[1]*H*sisi; self.arah = arah
        self.tampil = sisi == 0      # slide ini sedang di layar
        self.tiba = sisi != 1        # False saat benda masih menunggu di luar layar
        self.hitung, self.benda, self.anim, self.taut = {}, [], [], []
        self.gelap_latar = sp.tulisan == "putih"

    # ---- pembantu
    def _nama(self, jenis, bersama=None):
        if bersama: return f"!!~{bersama}"
        self.hitung[jenis] = self.hitung.get(jenis, 0)+1; return f"!!{self.sp.kunci}/{jenis} {self.hitung[jenis]}"
    def _peringatan(self, t):
        if self.tampil: self.d.peringatan.append(f"[{self.sp.kunci}] {t}")
    def _catat(self, q, grup, cara="biasa"): self.benda.append((q, grup, cara)); return q
    def _efek(self, efek, bentuk, urut=0):
        """Daftarkan animasi untuk sekumpulan bentuk. muncul/sapu: bentuk tidak ikut Morph, baru tampil setelah tiba."""
        if not efek or not self.sisi == 0:
            return
        for q in bentuk: self.anim.append((efek, q, urut))
    def _isi(self, tf, baris, rata, warna_bayang=False):
        """baris: (teks, ukuran, warna, judul)."""
        tf.word_wrap = True; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; asing = self.d.asing
        for i, (t, uk, warna, jd) in enumerate(baris):
            g = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); g.alignment = rata
            if jd: g.line_spacing = .9
            t = self.d.rapi(t)
            for v in ([q for q in asing.split(t) if q] if asing else [t]) or [""]:
                r = g.add_run(); r.text = v; r.font.size = Pt(uk); r.font.color.theme_color = WARNA[warna]
                if jd: r.font.name = "+mj-lt"
                if asing and asing.fullmatch(v): r.font.italic = True
        if warna_bayang:
            for r in tf._txBody.iter(qn("a:rPr")):
                e = etree.fromstring(f'<a:effectLst {A_NS}><a:outerShdw blurRad="101600" dist="19050" dir="5400000" algn="t" rotWithShape="0"><a:srgbClr val="{self.d.bayang}"><a:alpha val="55000"/></a:srgbClr></a:outerShdw></a:effectLst>')
                r.find(qn("a:solidFill")).addnext(e)
    def _pas(self, baris, w, h, ket, minimum=12):
        b, ok = self.d.ukur.pas([(t, uk, jd) for t, uk, _, jd in baris], w, h, minimum)
        if not ok: self._peringatan(f"tulisan tidak muat di {ket}: '{baris[0][0][:40]}'. Ringkas atau perbesar kotaknya.")
        return [(t, uk, c, jd) for (t, uk, jd), (_, _, c, _) in zip(b, baris)]
    def _pict(self, f, x, y, w, nama, rot=0, bayang=None, alt=""):
        q = self.s.shapes.add_picture(str(f), I(self.a+x), I(self.b+y), I(w)); q.name = nama; q.rotation = rot; q._element.nvPicPr.cNvPr.set("descr", alt)
        if bayang: _bayang(q, *bayang, self.d.bayang)
        return q
    def _pin(self, x, y, w, nama, grup): return self._catat(self._pict(self.d.bahan.pin(), x, y, w, nama, 0, (3, 2, 40), "Paku payung"), grup, "gantung")

    # ---- tulisan
    def judul(self, teks, sub=None, x=.7, y=.5, w=9.0, uk=46, rata=KIRI):
        """Judul slide. teks boleh memuat \\n. sub: satu kalimat keterangan di bawahnya."""
        br = teks.split("\n"); warna = "putih" if self.gelap_latar else "gelap"
        while uk > 28 and (max(self.d.ukur.lebar(t, uk, True) for t in br) > w): uk -= 2
        h = len(br)*uk/72*1.12+.1; nama = f"!!{self.sp.kunci}/judul"
        if self.tampil:
            q = self.s.shapes.title; q.left, q.top, q.width, q.height = I(x), I(y), I(w), I(h); q.text_frame.vertical_anchor = MSO_ANCHOR.TOP
            self.s.shapes._spTree.remove(q._element); self.s.shapes._spTree.append(q._element)
        else: q = self.s.shapes.add_textbox(I(self.a+x), I(self.b+y), I(w), I(h))
        q.name = nama; self._isi(q.text_frame, [(t, uk, warna, True) for t in br], rata, self.gelap_latar); self._catat(q, "judul", "judul")
        if sub: self._catat(self.teks(x+.03, y+h+.02, w, .5, sub, 20, rata=rata, _periksa=False), "judul", "judul")
        self.bawah_judul = y+h+(.55 if sub else .1); return q
    def teks(self, x, y, w, h, teks, uk=18, warna=None, judul=False, rata=KIRI, bersama=None, efek=None, _periksa=True):
        """Tulisan langsung di atas latar. Hanya untuk bagian latar yang polos, bukan di atas foto."""
        warna = warna or ("putih" if self.gelap_latar else "gelap"); br = teks if isinstance(teks, list) else [teks]
        if _periksa and self.tampil and not self.gelap_latar:
            for f in self.sp.foto:
                if f["jenis"] == "bawah" and y+h > f["y"]+1.0: self._peringatan("ada tulisan langsung di atas foto bawah; taruh di papan atau turunkan fotonya")
        if efek in ("muncul", "sapu") and self.sisi == 1: self._nama("teks", bersama); return None
        q = self.s.shapes.add_textbox(I(self.a+x), I(self.b+y), I(w), I(h)); q.name = self._nama("teks", bersama)
        self._isi(q.text_frame, self._pas([(t, uk, warna, judul) for t in br], w, h+.06, "teks"), rata, warna == "putih" and self.gelap_latar); self._efek(efek, [q]); return q

    # ---- kotak, papan, kartu
    def kotak(self, x, y, w, h, warna="gelap", baris=(), rata=TENGAH, alfa=None, sudut=.05, bentuk=None, bayang=True, rot=0, efek=None, bersama=None, nama="kotak", tepi=.12, ruang=None):
        """Bentuk dasar. baris: daftar (teks, ukuran, warna, judul)."""
        nm = self._nama(nama, bersama)
        if efek in ("muncul", "sapu") and self.sisi == 1: return None
        bentuk = bentuk or BENTUK.ROUNDED_RECTANGLE; q = self.s.shapes.add_shape(bentuk, I(self.a+x), I(self.b+y), I(w), I(h)); q.name = nm; q.line.fill.background(); q.rotation = rot
        q.fill.solid(); q.fill.fore_color.theme_color = WARNA[warna]
        if bentuk == BENTUK.ROUNDED_RECTANGLE: q.adjustments[0] = sudut
        if alfa: etree.SubElement(q._element.spPr.find(qn("a:solidFill"))[0], qn("a:alpha")).set("val", str(alfa*1000))
        if bayang: _bayang(q, 14, 5, 40, self.d.bayang)
        else: _tanpa_bayang(q)
        br = self._pas(list(baris), ruang or w-2*tepi, h-.04, nama, 11) if baris else [("", 12, "putih", False)]
        self._isi(q.text_frame, br, rata); q.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE; q.text_frame.margin_left = q.text_frame.margin_right = I(tepi)
        self._efek(efek, [q]); return q
    def papan(self, x, y, w, h, kepala=None, isi=(), uk=18, uk_kepala=24, warna="gelap", alfa=90, efek=None):
        """Papan gelap agak tembus pandang, rata kiri: tempat kalimat, terutama di atas foto."""
        isi = [isi] if isinstance(isi, str) else list(isi)
        return self.kotak(x, y, w, h, warna, ([(kepala, uk_kepala, "sorot", True)] if kepala else [])+[(t, uk, "putih", False) for t in isi], KIRI, alfa, min(.12, .1/min(w, h)), efek=efek, nama="papan", tepi=.26)
    def kartu(self, x, y, w, h, kepala, isi="", rot=None, pin=False, warna="utama", uk=None, uk_isi=18, warna_kepala="sorot", efek="denyut", nama="kartu"):
        """Kartu miring berlapis dua dengan paku payung: tempat angka atau satu gagasan pendek."""
        n = self.hitung.get(nama, 0); nm = self._nama(nama); isi = [isi] if isinstance(isi, str) else list(isi); isi = [t for t in isi if t]
        if efek == "muncul" and self.sisi == 1: return None
        rot = (-1.5, 1.2, -1.2, 1.5)[n % 4] if rot is None else rot; angka = bool(re.search(r"\d", kepala)) and len(kepala) <= 9
        uk = uk or (46 if angka and h >= 1.6 else 38 if angka else 28)
        e = self.s.shapes.add_shape(BENTUK.ROUNDED_RECTANGLE, I(self.a+x+.07), I(self.b+y+.08), I(w), I(h)); e.name = nm+" alas"; e.fill.solid(); e.fill.fore_color.theme_color = WARNA[warna]; e.fill.fore_color.brightness = .6; e.rotation = rot+(2.2 if rot >= 0 else -2.2)
        c = self.s.shapes.add_shape(BENTUK.ROUNDED_RECTANGLE, I(self.a+x), I(self.b+y), I(w), I(h)); c.name = nm; c.fill.solid(); c.fill.fore_color.theme_color = WARNA[warna]; c.rotation = rot
        for q, b in ((e, (10, 5, 30)), (c, (16, 7, 45))): q.line.fill.background(); q.adjustments[0] = .05; _bayang(q, *b, self.d.bayang); self._catat(q, nm, "miring")
        br = self._pas([(kepala, uk, warna_kepala, True)]+[(t, uk_isi, "putih", False) for t in isi], w-.36, h-(.38 if pin else .22), "kartu")
        self._isi(c.text_frame, br, TENGAH); c.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE; c.text_frame.margin_left = c.text_frame.margin_right = I(.18); c.text_frame.margin_top = I(.22 if pin else .04)
        L = [e, c]+([self._pin(x+w/2-.12, y-.36, .48, nm+" pin", nm)] if pin else []); self._efek(efek, L if efek == "muncul" else [c], n); return c
    def daftar_nomor(self, x, y, w, isi, h=.9, sela=.17, uk=18, efek=None):
        """Papan bernomor berjajar ke bawah: tujuan, simpulan, saran."""
        for i, t in enumerate(isi):
            q = self.papan(x, y+i*(h+sela), w, h, None, "", efek=efek)
            if q is None: continue
            self._isi(q.text_frame, self._pas([(t, uk, "putih", False)], w-1.2, h-.06, "daftar nomor"), KIRI); q.text_frame.margin_left = I(1.0); q.text_frame.margin_right = I(.18)
            b = min(.62, h-.2); self.kotak(x+.2, y+i*(h+sela)+(h-b)/2, b, b, "sorot", [(str(i+1), 22, "gelap", True)], bentuk=BENTUK.OVAL, bayang=False, tepi=0, nama="nomor", ruang=b, efek=efek)
    def deret_kartu(self, x, y, w, h, isi, sela=.3, tegak=False, **kw):
        """Beberapa kartu berjajar. isi: daftar (kepala, keterangan)."""
        n = len(isi); u = ((h if tegak else w)-sela*(n-1))/n
        for i, (a, b) in enumerate(isi): self.kartu(x if tegak else x+i*(u+sela), y+i*(u+sela) if tegak else y, w if tegak else u, u if tegak else h, a, b, **kw)

    # ---- foto dan benda
    def polaroid(self, foto, x, y, w, ket="", rot=-3, rasio=16/9, pin=True, uk=15, tengah=(.5, .5), efek=None):
        """Foto berbingkai kertas. foto=None atau berkas yang belum ada menghasilkan placeholder."""
        nm = self._nama("polaroid"); f = self.d.bahan.cari("foto", foto) if foto else None
        if foto and not f: self._peringatan(f"foto '{foto}' belum ada, dipasang placeholder")
        g, r = self.d.bahan.polaroid(f, rasio, tengah); h = w*r; k = w/720; o = math.radians(rot)
        if efek == "muncul" and self.sisi == 1: return None
        q = self._catat(self._pict(g, x, y, w, nm, rot, (10, 5, 40), ket or "Foto"), nm, "gantung"); L = [q]
        if ket:
            dy = h/2-60*k; t = self.s.shapes.add_textbox(I(self.a+x+.1-dy*math.sin(o)), I(self.b+y+h/2+dy*math.cos(o)-.24), I(w-.2), I(.48)); t.name = nm+" teks"; t.rotation = rot
            self._isi(t.text_frame, self._pas([(ket, uk, "gelap", False)], w-.2, .5, "keterangan foto", 10), TENGAH); t.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE; L.append(self._catat(t, nm, "gantung"))
        if pin: p = .14*w; p = max(.32, min(.46, p)); L.append(self._pin(x+w/2-p*.2+h/2*math.sin(o), y-p*.72, p, nm+" pin", nm))
        i = self.hitung["polaroid"]
        if efek: self._efek(efek, L, i-1)
        elif self.tampil: [self.anim.append(("ayun", b, i)) for b in L]
        return q
    def benang(self, y, n=1):
        """Benang selebar layar; dipakai menggantung foto atau kartu. n = 1 atau 2 (bentuk gelombang)."""
        return self._pict(self.d.bahan.benang(n), 0, y, W, self._nama("benang"), 0, (4, 5, 35), "Benang")
    def jemuran(self, y, isi, w=None, n=1, x0=.75, x1=12.6, **kw):
        """Foto tergantung pada benang. isi: daftar (foto, keterangan)."""
        self.benang(y, n); m = len(isi); w = w or min(3.3, (x1-x0-.35*(m-1))/m); jarak = (x1-x0-w*m)/max(1, m-1)
        for i, (f, ket) in enumerate(isi): x = x0+i*(w+jarak) if m > 1 else (W-w)/2; self.polaroid(f, x, y+self.d.bahan.tinggi_benang(n, x+w/2)+.06, w, ket, (-3, 2, -2, 3)[i % 4], **kw)
    def gambar(self, foto, x, y, w, alt="", rot=0, efek=None, bayang=None, bersama=None, sub="foto"):
        """Gambar apa adanya: logo, tangkapan layar, peta, grafik dari luar."""
        f = self.d.bahan.cari(sub, foto); nm = self._nama("gambar", bersama)
        if not f: self._peringatan(f"gambar '{foto}' tidak ditemukan"); return None
        if efek in ("muncul", "sapu") and self.sisi == 1: return None
        q = self._pict(f, x, y, w, nm, rot, bayang, alt or str(foto)); self._efek(efek, [q]); return q
    def objek(self, nama, x, y, w, rot=0, efek="melayang", kabur=0, alt=""):
        """Guntingan foto transparan dari aset/objek."""
        f = self.d.bahan.cari("objek", nama); nm = self._nama("objek")
        if not f: self._peringatan(f"objek '{nama}' tidak ditemukan"); return None
        q = self._catat(self._pict(self.d.bahan.objek(f, 1100, kabur), x, y, w, nm, rot, None if kabur else (12, 6, 35), alt or nama), nm, "gantung"); self._efek(efek, [q]); return q
    def laptop(self, tangkapan, x, y, w, alt="", efek=None):
        f = self.d.bahan.cari("foto", tangkapan); nm = self._nama("laptop")
        if not f: self._peringatan(f"tangkapan layar '{tangkapan}' tidak ditemukan"); return None
        g, r = self.d.bahan.laptop(f); q = self._pict(g, x, y, w, nm, 0, (16, 8, 40), alt or "Tangkapan layar"); self._efek(efek, [q]); return q
    def grafik(self, berkas, x, y, w, alt="", papan=True, efek="sapu"):
        """PNG grafik berlatar transparan di atas papan gelap (buat dengan grafik.py)."""
        f = self.d.bahan.cari("grafik", berkas)
        if not f: self._peringatan(f"grafik '{berkas}' tidak ditemukan"); return None
        a, b = Image.open(f).size; h = w*b/a
        if papan: self.kotak(x-.15, y-.12, w+.3, h+.24, "gelap", alfa=92, sudut=.03, nama="papan")
        return self.gambar(berkas, x, y, w, alt, efek=efek, sub="grafik")

    # ---- data
    def batang(self, x, y, w, data, maks=None, dy=.62, tb=.42, uk=16, lebar_nama=2.4, papan=True):
        """Grafik batang mendatar dari bentuk PowerPoint; batang tumbuh saat slide tiba. data: (nama, nilai, label, warna)."""
        maks = maks or max(abs(r[1]) for r in data); ruang = max(self.d.ukur.lebar(r[2], uk+2, True) for r in data)+.25; pj = w-lebar_nama-ruang
        if papan: self.kotak(x-.25, y-.22, w+.5, len(data)*dy+.26, "gelap", alfa=92, sudut=.04, nama="papan")
        for n, v, l, c in data:
            for tx, xx, lb, u, jd in ((n, x, lebar_nama-.12, uk, False), (l, x+lebar_nama+max(abs(v)/maks*pj if self.tiba else .06, .06)+.1, ruang, uk+2, True)):
                q = self.s.shapes.add_textbox(I(self.a+xx), I(self.b+y), I(lb), I(tb)); q.name = self._nama("label batang"); self._isi(q.text_frame, self._pas([(tx, u, "putih", jd)], lb, tb+.1, "label batang", 11), KIRI); q.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            self.kotak(x+lebar_nama, y, max(abs(v)/maks*pj if self.tiba else .06, .06), tb, c, sudut=.12, bayang=False, nama="batang"); y += dy
    def garis_waktu(self, y, kolom, isi, x=.9, w=11.5, dy=1.1):
        """kolom: nama periode. isi: (nama, keterangan, mulai, akhir, warna), mulai dan akhir dalam satuan kolom (0 = awal kolom pertama)."""
        u = w/len(kolom); tl = len(isi)*dy+.38; self.kotak(x, y+.45, w, .06, "penanda", bayang=False, bentuk=BENTUK.RECTANGLE, nama="garis waktu")
        for i, n in enumerate(kolom):
            self.kotak(x+i*u-.01, y+.47, .025, tl, "gelap", alfa=25, bayang=False, bentuk=BENTUK.RECTANGLE, nama="sekat"); self._pin(x+i*u-.05, y+.1, .4, self._nama("pin waktu"), f"waktu {i}"); self.teks(x+i*u+.38, y, u-.4, .4, n, 18)
        for i, (n, ket, m, e, c) in enumerate(isi):
            l = (e-m)*u; self.kotak(x+m*u, y+.95+i*dy, l if self.tiba else .4, dy-.2, c, [(n, 22, "gelap" if c == "sorot" else "putih", True)]+([(ket, 14, "gelap" if c == "sorot" else "putih", False)] if ket else []) if self.tiba else (), sudut=.12, nama="waktu")
    def simpul(self, x, y, w, h, teks, jenis="proses", uk=16):
        """Simpul diagram alir: ujung, proses, data, putusan."""
        r, c, tl = {"proses": (BENTUK.ROUNDED_RECTANGLE, "utama", "putih"), "data": (BENTUK.PARALLELOGRAM, "kedua", "putih"), "putusan": (BENTUK.DIAMOND, "sorot", "gelap"), "ujung": (BENTUK.ROUNDED_RECTANGLE, "gelap", "putih")}[jenis]
        q = self.kotak(x, y, w, h, c, [(t, uk, tl, False) for t in teks.split("\n")], sudut=.5 if jenis == "ujung" else .1, bentuk=r, nama="simpul", tepi=.02 if jenis in ("putusan", "data") else .12, ruang={"putusan": w*.5, "data": w*.72}.get(jenis))
        if jenis == "data": q.adjustments[0] = .14
        return q
    def panah(self, *titik, warna="penanda", kepala=True):
        """Garis berpanah melewati beberapa titik (x, y)."""
        nm = self._nama("panah")
        if self.sisi == 1: return
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(titik, titik[1:])):
            q = self.s.shapes.add_connector(1, I(self.a+x0), I(self.b+y0), I(self.a+x1), I(self.b+y1)); q.name = f"{nm}.{i}"; q.line.width = Pt(3); q.line.color.theme_color = WARNA[warna]
            if kepala and i == len(titik)-2: q.line._get_or_add_ln().append(etree.fromstring(f'<a:tailEnd {A_NS} type="triangle" w="med" len="med"/>'))
            arah = ("left" if x1 >= x0 else "right") if abs(x1-x0) >= abs(y1-y0) else ("up" if y1 >= y0 else "down")
            if self.tampil: self.anim.append(("sapu-"+arah, q, self.hitung["panah"]-1))
    def alur(self, x, y, w, h, isi, sela=.45, uk=16):
        """Alur mendatar sederhana. isi: daftar teks atau (teks, jenis)."""
        n = len(isi); u = (w-sela*(n-1))/n
        for i, v in enumerate(isi):
            t, j = v if isinstance(v, tuple) else (v, "proses"); self.simpul(x+i*(u+sela), y, u, h, t, j, uk)
            if i: self.panah((x+i*(u+sela)-sela+.04, y+h/2), (x+i*(u+sela)-.05, y+h/2))
    def rumus(self, tex, x, y, w, h, kepala="", ket="", skala=2.4):
        """Kartu putih berisi rumus LaTeX."""
        f, lw, lh = self.d.bahan.rumus(tex); self.kotak(x, y, w, h, "putih", sudut=.05, nama="kertas")
        def tl(yy, t, u, c, jd, rata): q = self.s.shapes.add_textbox(I(self.a+x+.25), I(self.b+yy), I(w-.5), I(.4)); q.name = self._nama("teks kertas"); self._isi(q.text_frame, self._pas([(t, u, c, jd)], w-.5, .45, "kartu rumus"), rata)
        if kepala: tl(y+.15, kepala, 20, "utama", True, KIRI)
        if ket: tl(y+h-.5, ket, 14, "gelap", False, TENGAH)
        z = min(skala, (w-.5)/lw, (h-(.55 if kepala else .2)-(.55 if ket else .2))/lh); ym = y+(.55 if kepala else .2); yb = y+h-(.55 if ket else .2)
        return self._pict(f, x+(w-lw*z)/2, (ym+yb-lh*z)/2, lw*z, self._nama("rumus"), alt="LaTeX: "+tex)
    def tabel(self, x, y, lebar, data, uk=16, tb=.5):
        """Tabel asli PowerPoint. Baris pertama = kepala."""
        g = self.s.shapes.add_table(len(data), len(lebar), I(self.a+x), I(self.b+y), I(sum(lebar)), I(tb*len(data))); g.name = self._nama("tabel")
        g._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
        for i, v in enumerate(lebar): g.table.columns[i].width = I(v)
        for r, br in enumerate(data):
            g.table.rows[r].height = I(tb)
            for c, v in enumerate(br):
                e = g.table.cell(r, c); e.fill.solid(); e.fill.fore_color.theme_color = WARNA["utama" if r == 0 else "putih"]
                self._isi(e.text_frame, self._pas([(str(v), uk, "putih" if r == 0 else "gelap", False)], lebar[c]-.24, tb, "tabel"), KIRI if c == 0 else TENGAH); e.vertical_anchor = MSO_ANCHOR.MIDDLE; e.margin_left = e.margin_right = I(.12)
        return g

    # ---- navigasi
    def tombol(self, teks, x, y, w, ke=None, url=None, h=.55, warna="sorot", uk=20):
        """Tombol menuju slide lain (ke = kunci slide) atau alamat web (url)."""
        q = self.kotak(x, y, w, h, warna, [(teks, uk, "gelap" if warna in ("sorot", "putih") else "putih", True)], sudut=.5, nama="tombol")
        if self.tampil: self.taut.append((q, ke, url, teks))
        return q
    def tombol_lewati(self, teks, ke): return self.tombol(teks+"  \u25b6", 7.3, 6.98, 2.0, ke=ke, h=.34, uk=13)
    def sumber(self, teks):
        """Sumber data di kiri bawah, satu baris."""
        l = lambda u: self.d.ukur.lebar(teks, u)+.4
        uk = next((u for u in (12, 11, 10) if l(u) <= 8.5), 10)
        if l(uk) > 8.5: self._peringatan("sumber terlalu panjang untuk satu baris")
        return self.kotak(.7, 6.98, min(8.5, l(uk)), .34, "gelap", [(teks, uk, "putih", False)], KIRI, sudut=.2, bayang=False, nama="sumber", tepi=.15)
    def qr(self, url, x, y, w): self.kotak(x-.12, y-.12, w+.24, w+.24, "putih", nama="papan qr"); return self._pict(self.d.bahan.qr(url), x, y, w, self._nama("qr"), alt="Kode QR "+url)


@dataclass
class _Spek:
    kunci: str; isi: object; bagian: str = None; ket_bagian: str = ""; foto: list = field(default_factory=list); arah: str = None; catatan: str = ""; detik: int = 0
    latar: str = "terang"; tulisan: str = "gelap"; maskot: object = True; lintas: object = True; hiasan: list = field(default_factory=list); navigasi: bool = True; lampiran: bool = False; judul: str = ""


class Deck:
    # letak maskot bergiliran: (urutan maskot, x, y, lebar, kemiringan, hadap kiri)
    KAWANAN = [[(0, 10.9, .05, 1.9, -5, 0)], [(1, 11.0, .1, 1.8, 5, 1), (0, 10.2, .75, .75, 5, 1)], [(1, 11.1, .1, 1.8, -5, 0)], [(0, 11.0, .05, 1.8, 5, 1), (1, 10.1, .6, .75, 5, 1)], [(1, 11.1, .05, 1.8, -5, 0), (0, 10.2, .7, .7, -5, 0)], [(0, 11.0, .1, 1.9, 5, 1)]]
    # lintasan benda di depan kamera saat transisi: (lebar, awal, akhir, putaran awal, putaran akhir)
    LINTASAN = [(7, (-8.5, 5), (14, -5), -4, -14), (8.5, (-10, 3.6), (14.5, 3.6), 0, 0), (6.4, (14, 5), (-8, -4), 4, 12), (13, (14, 6.6), (-14, -8), 0, 0), (6.5, (-8, 4), (14, -4), -4, -12), (8, (14.5, 1.2), (-9.5, 1.8), 0, 0)]
    KAMERA = ["kanan", "bawah", "kanan", "atas", "kiri", "bawah"]  # tidak pernah berbalik arah langsung

    def __init__(self, judul, aset="aset", tema=None, penulis="", maskot=(), lintas=(), istilah_asing=(), durasi=1500, bahasa="id"):
        """maskot: nama GIF/PNG di aset/objek yang bergerak di pojok kanan atas ('burung' = bawaan). lintas: benda yang melintas saat transisi."""
        self.judul, self.penulis, self.tema, self.durasi, self.bahasa = judul, penulis, tema or Tema(), durasi, bahasa
        self.bahan, self.ukur, self.bayang = Bahan(aset, self.tema), Ukur(self.tema), _campur(self.tema.gelap, .6)
        self.maskot, self.lintas, self.sl, self.lamp, self.peringatan = list(maskot), list(lintas), [], [], []
        self.asing = re.compile("("+"|".join(map(re.escape, sorted(istilah_asing, key=len, reverse=True)))+")") if istilah_asing else None
        for j, n in ((True, self.tema.huruf_judul), (False, self.tema.huruf_isi)):
            if not self.ukur.f[j]: self.peringatan.append(f"huruf '{n}' belum terpasang; ukuran tulisan hanya perkiraan dan tampilan akan berbeda")
        self._presentasi()

    def _presentasi(self):
        p = self.p = Presentation(); p.slide_width, p.slide_height = I(W), I(H); self.lay = p.slide_layouts[5]
        for sh in list(self.lay.placeholders):
            if sh.placeholder_format.type != 1: sh._element.getparent().remove(sh._element)
        tm = next(r.target_part for r in p.slide_master.part.rels.values() if r.reltype.endswith("/theme")); x = tm.blob.decode("utf8"); t = self.tema
        for k, v in dict(dk2=t.gelap, lt2=t.terang, accent1=t.utama, accent2=t.sorot, accent3=t.kedua, accent4=t.penanda).items(): x = re.sub(rf"<a:{k}>.*?</a:{k}>", f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>', x, flags=re.S)
        for k, v in (("majorFont", t.huruf_judul), ("minorFont", t.huruf_isi)): x = re.sub(rf'(<a:{k}>\s*<a:latin typeface=")[^"]*', lambda m: m[1]+v, x)
        tm._blob = x.encode("utf8"); c = p.core_properties; c.title, c.author, c.last_modified_by, c.subject, c.keywords, c.comments = self.judul, self.penulis, self.penulis, "", "", ""

    def rapi(self, t):
        """Tanda pisah (en dash) untuk rentang angka."""
        return re.sub(r"(?<=\d)-(?=\d)", "\u2013", re.sub(r"(?<=[A-Za-z0-9]) - (?=\d)", "\u2013", t))

    # ---- mendaftarkan slide
    def slide(self, kunci, bagian=None, ket_bagian="", foto=None, arah=None, catatan="", detik=40, latar="terang", tulisan=None, maskot=True, lintas=True, hiasan=(), navigasi=True):
        """Dekorator. kunci: nama unik. bagian: diisi pada slide pertama tiap bagian. arah: kamera dari slide ini ke slide berikutnya."""
        foto = [foto] if isinstance(foto, dict) else list(foto or []); gelap = latar == "dalam" or any(f["jenis"] == "penuh" for f in foto)
        def pasang(fn):
            if any(s.kunci == kunci for s in self.sl+self.lamp): raise ValueError(f"kunci slide '{kunci}' dipakai dua kali")
            self.sl.append(_Spek(kunci, fn, bagian, ket_bagian, foto, arah, catatan, detik, latar, tulisan or ("putih" if gelap else "gelap"), maskot, lintas, list(hiasan), navigasi)); return fn
        return pasang
    def lampiran(self, kunci, catatan=""):
        """Slide cadangan untuk tanya jawab: tanpa gerakan kamera, transisi pudar."""
        def pasang(fn): self.lamp.append(_Spek(kunci, fn, catatan=catatan, lampiran=True)); return fn
        return pasang
    def daftar_isi(self, judul="Daftar Isi", catatan="", detik=20, **kw):
        """Daftar isi interaktif: tiap bagian menjadi kartu tergantung yang bisa diklik."""
        def isi(k):
            k.judul(judul, uk=52, y=.42, w=6); B = [s for s in self.sl if s.bagian]; n = len(B)
            if n > 8: k._peringatan("lebih dari 8 bagian: gabungkan sebagian supaya kartu tetap terbaca")
            per = n if n <= 4 else math.ceil(n/2); tk = 1 if n <= 4 else 2; w = 2.9 if n <= 4 else 2.72
            for r in range(tk):
                y = (2.1 if tk == 1 else (.72, 3.72)[r]); k.benang(y, r+1); grup = B[r*per:(r+1)*per]; x0 = (W-(len(grup)*w+(len(grup)-1)*.28))/2
                for i, s in enumerate(grup):
                    x = x0+i*(w+.28); yy = y+Bahan.tinggi_benang(r+1, x+w/2)+.36
                    q = k.kartu(x, yy, w, 2.35 if tk == 1 else 1.66, f"{r*per+i+1}. {s.bagian}", s.ket_bagian, (-2, 1.5, -1.5, 2)[i % 4]*(1 if r == 0 else -1), True, uk=30 if tk == 1 else 25, uk_isi=17 if tk == 1 else 14, warna_kepala="putih", nama="bagian")
                    if k.tampil: k.taut.append((q, s.kunci, None, "Buka bagian "+s.bagian))
        self._isi_kunci = "daftar-isi"; self.slide("daftar-isi", catatan=catatan or "Setiap kartu dapat diklik untuk langsung membuka bagiannya.", detik=detik, **kw)(isi)

    # ---- merakit
    def _slide(self, sp):
        s = self.p.slides.add_slide(self.lay); d = f" (sekitar {sp.detik} detik)" if sp.detik and not sp.lampiran else ""; s.notes_slide.notes_text_frame.text = (sp.catatan or "").strip()+d
        if sp.lampiran: x = '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>'
        else: x = f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159"><p:transition spd="slow" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="{self.durasi}"><p159:morph option="byObject"/></p:transition></mc:Choice><mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'
        s._element.find(qn("p:clrMapOvr")).addnext(etree.fromstring(x)); return s
    def _pict(self, s, f, x, y, w, nama, rot=0, alt=""):
        q = s.shapes.add_picture(str(f), I(x), I(y), I(w)); q.name = nama; q.rotation = rot; q._element.nvPicPr.cNvPr.set("descr", alt); return q
    def _latar(self, s, sp):
        for f in sp.foto:
            if f["jenis"] == "penuh":
                g = self.bahan.cari("latar", f["nama"])
                if g: return self._pict(s, self.bahan.penuh(g, f["gelap"], f["balik"], f["zoom"], f["fokus"]), -.03, -.03, W+.06, "!!dasar", alt="Foto latar")
                self.peringatan.append(f"[{sp.kunci}] foto latar '{f['nama']}' belum ada")
        if sp.latar not in ("terang", "hangat", "dalam"): raise ValueError("latar harus terang, hangat, atau dalam")
        self._pict(s, self.bahan.dasar(sp.latar), -.03, -.03, W+.06, "!!dasar", alt="Latar")
    def _lapis(self, s, i, arah, sisi):
        sp = self.sl[i]
        for n, f in enumerate(sp.foto):
            if f["jenis"] == "penuh": continue
            g = self.bahan.cari("latar", f["nama"])
            if not g:
                if sisi == 0: self.peringatan.append(f"[{sp.kunci}] foto latar '{f['nama']}' belum ada")
                continue
            nm = f"!!{sp.kunci}/foto latar {n}"
            if f["jenis"] == "bawah":
                h = self.bahan.pita(g, f["potong"], f["pudar"]); a, b = Image.open(h).size; t = W*b/a; y = max(f["y"], H-t); self._pict(s, h, 0, y if sisi == 0 else 8.3, W, nm, alt="Foto latar")
            else:
                h = self.bahan.kuas(g, f["benih"]) if f["jenis"] == "kuas" else self.bahan.sisi(g); lb = f["w"] if f["jenis"] == "kuas" else max(f["w"], H-f["y"]+.05); self._pict(s, h, f["x"] if sisi == 0 else W+1, f["y"]+(0 if sisi == 0 else .8), lb, nm, 6*sisi, "Foto latar")
        k = Kanvas(self, s, sp, sisi, arah); sp.isi(k)
        if sisi: self._jauhkan(k)
        for n, (nama, x, y, w, r, (dx, dy)) in enumerate(sp.hiasan):  # benda diam di pojok depan: (objek, x, y, lebar, putaran, arah datang)
            g = self.bahan.cari("objek", nama)
            if g: q = self._pict(s, self.bahan.objek(g, 1000), x+(dx if sisi else 0), y+(dy if sisi else 0), w, f"!!{sp.kunci}/hiasan {n}", r+(20 if sisi else 0), nama); k._efek("goyang", [q])
        return k
    @staticmethod
    def _jauhkan(k):
        """Benda di luar layar diberi jarak berbeda supaya tiba bergantian, dan kartu berputar sedikit saat datang."""
        urut = []; dx, dy = k.arah
        for q, grup, cara in k.benda:
            if cara == "judul": j = .9
            else:
                if grup not in urut: urut.append(grup)
                n = urut.index(grup); j = .5+.75*min(n, 5)
                if cara == "miring": q.rotation += 9*(-1)**n
            q.left += I(k.sisi*dx*j); q.top += I(k.sisi*dy*j)
    # maskot
    def _maskot(self, i, balik):
        n = self.maskot[i % len(self.maskot)]
        if n == "burung": return Path(__file__).resolve().parent.parent/"assets/burung"/f"burung-{i % 2+1}{'-balik' if balik else ''}.gif"
        f = self.bahan.cari("objek", n)
        if not f: self.peringatan.append(f"maskot '{n}' tidak ditemukan di aset/objek"); return None
        if f.suffix.lower() == ".gif": g = f.with_name(f.stem+"-balik.gif"); return g if balik and g.exists() else f
        return self.bahan.objek(f, 700, 0, balik)
    def _kawanan(self, s, i, sisi):
        sp = self.sl[i]
        if not self.maskot or not sp.maskot: return []
        o = []
        for n, (m, x, y, w, r, kiri) in enumerate(sp.maskot if isinstance(sp.maskot, list) else self.KAWANAN[i % len(self.KAWANAN)]):
            f = self._maskot(m, kiri)
            if not f: continue
            h = -1 if kiri else 1
            if sisi:  # datang dari dekat kamera (besar, kabur), pergi menjauh (mengecil)
                z = 2.1 if sisi == 1 else .6; maju = -h if sisi == 1 else h; w *= z; x = (-w-.6-n*1.2) if maju < 0 else W+.6+n*1.2; y += 2.4 if sisi == 1 else -1.6; r *= 2.4
                if sisi == 1: f = self.bahan.objek(f, 700, 7)
            o.append(self._pict(s, f, x, y, w, f"!!{sp.kunci}/maskot {n}", r, "Hiasan bergerak"))
        return o
    def _lintas(self, i):
        """Benda besar yang melintas di depan kamera antara slide i dan i+1."""
        sp = self.sl[i]
        if i >= len(self.sl)-1 or not sp.lintas: return []
        if isinstance(sp.lintas, list): return sp.lintas
        L = list(self.lintas)+["awan-1", "awan-2"]+(["~maskot"] if self.maskot else []); return [(L[i % len(L)], *self.LINTASAN[i % len(self.LINTASAN)])]
    def _benda_lintas(self, n, i, kiri):
        if n.startswith("awan-"): return self.bahan.awan(int(n[-1]))
        if n == "~maskot": f = self._maskot(i, kiri); return self.bahan.objek(f, 700, 7) if f else None
        f = self.bahan.cari("objek", n)
        if not f: self.peringatan.append(f"benda lintas '{n}' tidak ditemukan"); return None
        return self.bahan.objek(f, 1100, 4, kiri)

    def _bangun(self, i, arah):
        sp = self.sl[i]; s = self._slide(sp); self._latar(s, sp); N = len(self.sl)
        if i: self._lapis(s, i-1, arah[i-1], -1)
        if i < N-1: self._lapis(s, i+1, arah[i], 1)
        k = self._lapis(s, i, (0, 0), 0)
        if i: self._kawanan(s, i-1, -1)
        if i < N-1: self._kawanan(s, i+1, 1)
        mk = self._kawanan(s, i, 0)
        for j, ke in ((i-1, 1), (i, 0)):
            if j < 0: continue
            for n, (nama, w, p0, p1, r0, r1) in enumerate(self._lintas(j)):
                f = self._benda_lintas(nama, j, p1[0] < p0[0])
                if f: self._pict(s, f, *((p0, p1)[ke]), w, f"!!{self.sl[j].kunci}/lintas {n}", (r0, r1)[ke], "Benda melintas")
        # benda 'bersama' cukup sekali: yang di layar menang
        ada = {}
        for q in list(s.shapes):
            if q.name.startswith("!!~"):
                if q.name in ada: ada[q.name]._element.getparent().remove(ada[q.name]._element)
                ada[q.name] = q
        if s.shapes.title is not None and not s.shapes.title.text_frame.text:  # slide tanpa judul: isi di luar layar untuk pembaca layar
            t = s.shapes.title; t.left, t.top, t.width, t.height = I(0), I(-2), I(4), I(1); t.name = "Judul"; t.text_frame.text = sp.kunci
        self._animasi(s, k, mk); return s, k
    def _animasi(self, s, k, mk):
        A = Animasi(s)
        for i, q in enumerate(mk): A.gerak(q, (.16, -.12, .10)[i % 3], (-.12, .10, -.08)[i % 3], 1900+i*350)
        for e, q, n in k.anim:
            if e == "ayun": A.gerak(q, 0, .045, 1500+n % 5*130, n % 5*180)
            elif e == "melayang": A.gerak(q, .04, -.09, 1700+n*150, n*120)
            elif e == "denyut": A.denyut(q, 106, 100+n*130)
            elif e == "muncul": A.muncul(q, 120+n*220)
            elif e == "goyang": A.goyang(q)
            elif e.startswith("sapu"): A.sapu(q, e[5:] or "left", 60*n if e[5:] else n*150, 260 if e[5:] else 600)
            else: raise ValueError(f"efek '{e}' tidak dikenal")
        A.pasang()

    def simpan(self, keluar, versi_boleh_timpa=True):
        keluar = Path(keluar); N = len(self.sl)
        if keluar.exists() and not versi_boleh_timpa: raise FileExistsError(keluar)
        arah = [ARAH[s.arah or self.KAMERA[i % len(self.KAMERA)]] for i, s in enumerate(self.sl[:-1])]
        for i in range(1, len(arah)):
            if arah[i] == (-arah[i-1][0], -arah[i-1][1]):  # berbalik arah membuat isi slide sebelum dan sesudah bertumpuk di tempat yang sama
                if self.sl[i].arah: self.peringatan.append(f"[{self.sl[i].kunci}] arah kamera berbalik langsung; pilih arah lain")
                else: arah[i] = (0, 1) if arah[i][0] else (1, 0)
        hasil = [self._bangun(i, arah) for i in range(N)]; S = {sp.kunci: s for sp, (s, _) in zip(self.sl, hasil)}; kan = [k for _, k in hasil]
        for sp in self.lamp:
            s = self._slide(sp); self._pict(s, self.bahan.dasar("terang"), -.03, -.03, W+.06, "Latar", alt="Latar"); k = Kanvas(self, s, sp); sp.isi(k); S[sp.kunci] = s; kan.append(k)
            if any(e.startswith("sapu") or e == "muncul" for e, _, _ in k.anim): self._animasi(s, k, [])
        self._navigasi(S)
        for k in kan:
            for q, ke, url, t in k.taut:
                if url: q.click_action.hyperlink.address = url
                elif ke in S: q.click_action.target_slide = S[ke]
                else: raise KeyError(f"tombol '{t}' menuju slide '{ke}' yang tidak ada")
                q._element.xpath(".//p:cNvPr/a:hlinkClick")[0].set("tooltip", t)
        self._bagian(); keluar.parent.mkdir(parents=True, exist_ok=True); self.p.save(keluar)
        d = sum(s.detik for s in self.sl); print(f"{keluar.name}: {N} slide + {len(self.lamp)} lampiran, sekitar {d/60:.0f} menit, {keluar.stat().st_size/1e6:.1f} MB")
        for w in dict.fromkeys(self.peringatan): print("PERHATIAN", w)
        return keluar
    def _navigasi(self, S):
        """Penanda bagian dan tombol kembali ke daftar isi di kanan bawah."""
        no, nama = 0, None; ada_isi = "daftar-isi" in S
        for sp in self.sl:
            if sp.bagian: no += 1; nama = f"{no}. {sp.bagian}"
            if not nama or not sp.navigasi or sp.kunci == "daftar-isi": continue
            k = Kanvas(self, S[sp.kunci], sp); k.hitung = {"navigasi": 0}
            k.kotak(9.42, 6.98, 2.17, .34, "utama" if sp.tulisan == "putih" else "gelap", [(nama, 12, "putih", False)], sudut=.5, bayang=False, nama="navigasi", tepi=.08)
            if ada_isi: q = k.kotak(11.67, 6.98, 1.15, .34, "sorot", [("Daftar Isi" if self.bahasa == "id" else "Contents", 12, "gelap", False)], sudut=.5, bayang=False, nama="navigasi", tepi=.05); q.click_action.target_slide = S["daftar-isi"]; q._element.xpath(".//p:cNvPr/a:hlinkClick")[0].set("tooltip", "Daftar Isi")
    def _bagian(self):
        """Section PowerPoint, terlihat di panel kiri dan tampilan Slide Sorter."""
        ids = [e.get("id") for e in self.p.slides._sldIdLst]; t = [(0, "Pembuka" if self.bahasa == "id" else "Opening")]; no = 0
        for i, s in enumerate(self.sl):
            if s.kunci == "daftar-isi": t.append((i, "Daftar Isi" if self.bahasa == "id" else "Contents"))
            if s.bagian: no += 1; t.append((i, f"{no}. {s.bagian}"))
        if self.lamp: t.append((len(self.sl), "Lampiran" if self.bahasa == "id" else "Appendix"))
        t = sorted(dict(t).items()); x = "".join(f'<p14:section name={quoteattr(n)} id="{{{str(uuid.uuid4()).upper()}}}"><p14:sldIdLst>'+"".join(f'<p14:sldId id="{v}"/>' for v in ids[i:(t[j+1][0] if j+1 < len(t) else len(ids))])+"</p14:sldIdLst></p14:section>" for j, (i, n) in enumerate(t))
        pr = self.p.part._element; el = pr.find(qn("p:extLst"))
        if el is None: el = etree.SubElement(pr, qn("p:extLst"))
        el.append(etree.fromstring(f'<p:ext xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" uri="{{521415D9-36F7-43E2-AB2F-B90AF26B5E84}}"><p14:sectionLst>{x}</p14:sectionLst></p:ext>'))


__all__ = ["Deck", "Tema", "bawah", "samping", "kuas", "penuh", "KIRI", "TENGAH", "KANAN", "BENTUK", "W", "H"]
