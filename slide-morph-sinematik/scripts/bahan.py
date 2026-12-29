"""Pengolah gambar untuk mesin slide. Semua hasil disimpan di <aset>/olah dan dipakai ulang bila sudah ada.

Dipanggil otomatis oleh mesin.py; jarang perlu dipakai langsung.
Butuh: numpy, Pillow. Opsional: pymupdf + pdflatex (rumus), segno (QR).
"""
import hashlib, math, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

L = Image.LANCZOS
Image.MAX_IMAGE_PIXELS = 200_000_000


def rgb(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def _lebar(im, w): return im.resize((round(w), max(1, round(w*im.height/im.width))), L)
def _halus(v): v = np.clip(v, 0, 1); return v*v*(3-2*v)
def _derau(r, b, t, sk):
    """Derau halus 0-1 berukuran b x t dengan butir selebar sk piksel."""
    kecil = Image.fromarray(r.random((t//sk+3, b//sk+3)).astype(np.float32))
    return np.asarray(kecil.resize((b, t), Image.BICUBIC))


class Bahan:
    def __init__(self, aset, tema):
        self.aset, self.tema = Path(aset), tema
        self.o = self.aset/"olah"; self.o.mkdir(parents=True, exist_ok=True)

    def _simpan(self, nama, buat, *kunci, ext="png"):
        """Buat berkas sekali saja. Kunci ikut menentukan nama, jadi mengganti foto/parameter membuat ulang."""
        k = [str(x) for x in kunci]
        for x in kunci:
            if isinstance(x, Path) and x.exists(): k.append(str(x.stat().st_mtime_ns))
        f = self.o/f"{nama}-{hashlib.md5('|'.join(k).encode()).hexdigest()[:8]}.{ext}"
        if not f.exists():
            im = buat()
            if ext == "jpg": im.convert("RGB").save(f, quality=90)
            else:
                q = np.asarray(im.convert("RGBA")).copy(); q[q[..., 3] < 3] = 0  # piksel tak terlihat dikosongkan: berkas jauh lebih kecil
                Image.fromarray(q, "RGBA").save(f, optimize=True)
        return f

    def cari(self, sub, nama):
        """Cari <aset>/<sub>/<nama>.(jpg|png|...). None bila tidak ada."""
        p = Path(nama)
        if p.suffix and p.exists(): return p
        for ext in ("", ".png", ".jpg", ".jpeg", ".webp", ".gif"):
            for d in (self.aset/sub, self.aset, self.aset/"foto", self.aset/"latar", self.aset/"objek"):
                if (d/f"{nama}{ext}").is_file(): return d/f"{nama}{ext}"
        return None

    # ---------- latar dasar
    def dasar(self, jenis="terang"):
        """Gradien halus berawan samar. terang/hangat untuk isi, dalam untuk pembuka dan pembatas."""
        t = self.tema; W, H = 1920, 1080
        putih = (255, 255, 255); camp = lambda a, b, k: tuple(a[i]*(1-k)+b[i]*k for i in range(3))
        u, k = rgb(t.utama), rgb(t.terang)
        c0, c1 = {"terang": (camp(u, putih, .86), k), "hangat": (camp(rgb(t.kedua), putih, .86), camp(rgb(t.kedua), k, .80)),
                  "dalam": (rgb(t.gelap), camp(u, rgb(t.gelap), .25))}[jenis]
        def buat():
            y = np.linspace(0, 1, H)[:, None, None]**.75; d = np.array(c0)*(1-y)+np.array(c1)*y
            r = np.random.default_rng(3); n = sum(b*_derau(r, W, H, s) for s, b in ((520, .5), (240, .3), (110, .2)))[..., None]
            d = d+(255-d)*np.clip(n-.5, 0, .4)*(.25 if jenis == "dalam" else 1.1)
            d += r.normal(0, .8, d.shape)  # butir halus mencegah gradien bergaris di proyektor
            return Image.fromarray(np.clip(d, 0, 255).astype(np.uint8))
        return self._simpan(f"dasar-{jenis}", buat, c0, c1, ext="jpg")

    # ---------- foto latar
    def pita(self, f, potong=(0, 1), pudar=.35):
        """Foto selebar layar yang tepi atasnya memudar tidak rata, untuk bagian bawah slide."""
        def buat():
            im = _lebar(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), 1800); im = im.crop((0, int(potong[0]*im.height), im.width, int(potong[1]*im.height)))
            b, t = im.size; r = np.random.default_rng(4); g = _derau(r, b, t, 220)*.6+_derau(r, b, t, 70)*.4-.5; n = max(1, pudar*t)
            j = np.arange(t)[:, None]; a = _halus((j+g*n*.7*np.clip(j/n*3, 0, 1))/n); im.putalpha(Image.fromarray((a*255).astype(np.uint8))); return im
        return self._simpan(f"pita-{f.stem}", buat, f, potong, pudar)

    def sisi(self, f, pudar=.45):
        """Foto untuk sisi kanan; tepi kirinya memudar."""
        def buat():
            im = _lebar(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), 1400); im = ImageOps.fit(im, (1100, 1100), L)
            b, t = im.size; r = np.random.default_rng(6); g = _derau(r, b, t, 200)-.5; n = pudar*b
            i = np.arange(b)[None, :]; a = _halus((i+g*n*.7*np.clip(i/n*3, 0, 1))/n); im.putalpha(Image.fromarray((a*255).astype(np.uint8))); return im
        return self._simpan(f"sisi-{f.stem}", buat, f, pudar)

    def penuh(self, f, gelap=0.0, balik=False, zoom=1.0, fokus=(.5, .5)):
        """Foto satu layar penuh 16:9. gelap 0-1 menambah lapisan warna gelap supaya tulisan putih terbaca."""
        def buat():
            im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            if balik: im = ImageOps.mirror(im)
            b, t = im.width/zoom, im.height/zoom; x, y = (im.width-b)*fokus[0], (im.height-t)*fokus[1]
            im = ImageOps.fit(im.crop((round(x), round(y), round(x+b), round(y+t))), (1920, 1080), L, centering=fokus)
            if gelap: im = Image.blend(im, Image.new("RGB", im.size, rgb(self.tema.gelap)), gelap)
            return im
        return self._simpan(f"penuh-{f.stem}", buat, f, gelap, balik, zoom, fokus, self.tema.gelap, ext="jpg")

    def kuas(self, f, benih=2, sudut=-14):
        """Foto di dalam bentuk sapuan kuas kering."""
        def buat():
            im = ImageOps.fit(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), (1200, 920), L); b, t = im.size; r = np.random.default_rng(benih)
            S = int(math.hypot(b, t)*1.05); m = np.zeros((S, S), np.float32); ns = 9; tb = S*.74/ns; v0 = S*.13; x = np.arange(S)
            for k in range(ns):
                c = v0+(k+.5)*tb+r.normal(0, tb*.08); u = abs(k-(ns-1)/2)/(ns/2)
                a0 = S*(.10+.13*u**2+r.uniform(0, .10)); a1 = S*(.90-.13*u**2-r.uniform(0, .10)); h = int(tb*r.uniform(.68, .82))
                ys = np.arange(max(0, int(c-h)), min(S, int(c+h))); z = (ys-c)/h
                hl = np.convolve(r.normal(0, 1, len(ys)+8), np.ones(5)/5, "same")[4:4+len(ys)]; ks = np.interp(ys, np.linspace(ys[0], ys[-1], 7), r.normal(0, 1, 7))
                s0 = a0+S*.028*hl+S*.03*ks+S*.05*z**2; s1 = a1-S*.05*np.abs(hl)-S*.03*ks-S*.06*z**2
                d = np.minimum(x[None]-s0[:, None], s1[:, None]-x[None]); tinta = np.clip(d/(S*.012), 0, 1)
                kering = np.clip((s1[:, None]-x[None])/(S*.20), 0, 1); bulu = np.convolve(r.random(len(ys)), [.25, .5, .25], "same")[:, None]
                tinta = tinta*np.clip((kering*1.3-bulu*.75)*7, 0, 1)*np.clip((1-np.abs(z))[:, None]*9-bulu*1.2, 0, 1); m[ys] = np.maximum(m[ys], tinta)
            M = Image.fromarray((m*255).astype(np.uint8)).rotate(-sudut, Image.BICUBIC).crop((round(S*.03), round(S*.03), round(S*.97), round(S*.97))).resize((b, t), L)
            d = ImageDraw.Draw(M)
            for _ in range(38):  # percikan cat
                q, R, s = r.uniform(0, 2*math.pi), r.uniform(.38, .46), r.uniform(1.5, 7); cx, cy = b/2+R*b*math.cos(q), t/2+R*t*math.sin(q)*.9
                d.ellipse((cx-s, cy-s*.8, cx+s, cy+s*.8), fill=235)
            im.putalpha(M.filter(ImageFilter.GaussianBlur(.7))); return _lebar(im, 1000)
        return self._simpan(f"kuas-{f.stem}", buat, f, benih, sudut)

    # ---------- benda
    def objek(self, f, w=900, kabur=0, balik=False):
        """Guntingan transparan: dikecilkan, dipotong rapat, boleh dikaburkan (benda dekat kamera) atau dibalik."""
        def buat():
            im = Image.open(f).convert("RGBA"); im = im.crop(im.getchannel("A").getbbox() or (0, 0, *im.size)); im = _lebar(im, min(w, im.width))
            if balik: im = ImageOps.mirror(im)
            if kabur:
                n = kabur*4; z = Image.new("RGBA", (im.width+2*n, im.height+2*n)); z.paste(im, (n, n)); q = np.asarray(z).astype(np.float32); a = q[..., 3:]/255
                q = np.dstack([q[..., :3]*a, q[..., 3:]])  # kaburkan warna yang sudah dikali alfa supaya tepinya tidak gelap
                q = np.asarray(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(kabur))).astype(np.float32)
                im = Image.fromarray(np.clip(np.dstack([q[..., :3]/np.maximum(q[..., 3:]/255, .004), q[..., 3:]]), 0, 255).astype(np.uint8), "RGBA")
            return im
        return self._simpan(f"objek-{f.stem}", buat, f, w, kabur, balik)

    def awan(self, n=1):
        """Gumpalan awan/kabut buatan, melintas saat transisi bila tidak ada benda lain."""
        def buat():
            r = np.random.default_rng(20+n); b, t = 1000, 560; a = sum(k*_derau(r, b, t, s) for s, k in ((260, .5), (120, .27), (50, .15), (22, .08)))
            i, j = np.meshgrid(np.linspace(-1, 1, b), np.linspace(-1, 1, t)); a = np.clip((a-.30)/.40, 0, 1)*_halus((1-np.sqrt(i**2+j**2))/.6)
            v = 232+23*np.clip(_derau(r, b, t, 90)*1.3, 0, 1); im = Image.fromarray(np.dstack([v-4, v, np.minimum(v+4, 255)]).astype(np.uint8))
            im.putalpha(Image.fromarray((a*235).astype(np.uint8))); return im.filter(ImageFilter.GaussianBlur(5))
        return self._simpan(f"awan-{n}", buat)

    def pin(self):
        """Paku payung bulat dengan kilau dan jarum."""
        c = rgb(self.tema.penanda)
        def buat():
            s = 480; j, i = np.mgrid[0:s, 0:s].astype(np.float32); cx, cy, R = s*.46, s*.36, s*.25; x, y = (i-cx)/R, (j-cy)/R; d2 = x*x+y*y
            z = np.sqrt(np.clip(1-d2, 0, 1)); l = np.array([-.45, -.62, .64]); dif = np.clip(x*l[0]+y*l[1]+z*l[2], 0, 1); kilau = np.clip(2*dif*z-l[2], 0, 1)**38
            tepi = np.clip((1-d2)*R*.5, 0, 1); w = np.array(c)*(.36+.74*dif)[..., None]+255*(kilau*.85+.10*(1-z)**2*(y > 0))[..., None]
            im = Image.new("RGBA", (s, s)); g = ImageDraw.Draw(im); g.line((cx+8, cy+R*.8, s*.60, s*.93), fill=(150, 156, 166, 255), width=11); g.line((cx+5, cy+R*.8, s*.597, s*.93), fill=(232, 236, 242, 255), width=4)
            k = Image.fromarray(np.clip(np.dstack([w, tepi*255]), 0, 255).astype(np.uint8), "RGBA"); im.alpha_composite(k); return im.resize((240, 240), L)
        return self._simpan("pin", buat, c, 2)

    BENANG = {1: lambda x: 150+62*math.sin(x*2*math.pi*1.15+.5)+26*math.sin(x*4*math.pi*1.15),
              2: lambda x: 160-56*math.sin(x*2*math.pi*1.25+.2)+24*math.sin(x*4*math.pi*1.3+1)}
    def benang(self, n=1):
        """Benang bergelombang selebar layar. tinggi_benang() memberi letaknya di titik x."""
        c = rgb(self.tema.penanda)
        def buat():
            w, h, s = 2600, 330, 2; im = Image.new("RGBA", (w*s, h*s)); d = ImageDraw.Draw(im); f = lambda x: Bahan.BENANG[n](x/w)
            for x in range(0, w*s, 2): y = f(x/s)*s; d.ellipse((x-6, y-6, x+6, y+6), fill=tuple(int(v*.88) for v in c)+(255,))
            for x in range(0, w*s, 14): y = f(x/s)*s; d.line((x-4, y+5, x+4, y-5), fill=tuple(int(v+(255-v)*.42) for v in c)+(255,), width=4)
            return im.resize((w, h), L)
        return self._simpan(f"benang-{n}", buat, c)
    @staticmethod
    def tinggi_benang(n, x): return Bahan.BENANG[n](x/13.333)*13.333/2600

    # ---------- foto isi
    def polaroid(self, f, rasio=16/9, tengah=(.5, .5)):
        """Bingkai kertas putih. f=None menghasilkan placeholder siluet orang."""
        t = round(640/rasio)
        def buat():
            im = ImageOps.fit(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), (640, t), L, centering=tengah) if f else self._kosong(640, t)
            k = np.full((t+150, 720, 3), 250, np.float32)+np.random.default_rng(1).normal(0, 1.6, (t+150, 720, 1)); k = Image.fromarray(np.clip(k, 0, 255).astype(np.uint8)); k.paste(im, (40, 40)); return k
        return self._simpan(f"polaroid-{f.stem if f else 'kosong'}", buat, f, t, tengah), (t+150)/720
    def _kosong(self, w, h):
        s = 3; im = Image.new("RGB", (w*s, h*s), (214, 222, 233)); d = ImageDraw.Draw(im); c = (164, 178, 198); u = min(w, h)*s; x, y = w*s/2, h*s*.40; r = u*.15
        d.ellipse((x-r, y-r, x+r, y+r), fill=c); d.rounded_rectangle((x-u*.27, y+u*.20, x+u*.27, y+u*1.1), radius=u*.24, fill=c); return im.resize((w, h), L)

    def laptop(self, f):
        """Tangkapan layar di dalam laptop sederhana."""
        def buat():
            W, m, lw, lh = 1700, 26, 1360, 850; im = Image.new("RGBA", (W, lh+m*2+80)); d = ImageDraw.Draw(im); x0 = (W-lw)//2
            d.rounded_rectangle((x0-m, 0, x0+lw+m, lh+m*2), 30, fill=(24, 27, 33, 255)); s = _lebar(Image.open(f).convert("RGB"), lw)
            if s.height < lh: s = ImageOps.fit(s, (lw, lh), L)
            im.paste(s.crop((0, 0, lw, lh)), (x0, m)); y = lh+m*2
            for i in range(44): v = 214-int(i*1.9); d.line((60-min(i, 8), y+i, W-60+min(i, 8), y+i), fill=(v, v+3, v+8, 255))
            d.rounded_rectangle((52, y+30, W-52, y+56), 13, fill=(118, 124, 134, 255)); d.rounded_rectangle((W/2-130, y, W/2+130, y+14), 7, fill=(150, 156, 166, 255)); return im
        return self._simpan(f"laptop-{f.stem}", buat, f), 982/1700

    # ---------- rumus dan QR
    def rumus(self, tex):
        """LaTeX menjadi PNG transparan. Mengembalikan (berkas, lebar inci, tinggi inci) pada ukuran huruf 10 pt."""
        def buat():
            import pymupdf
            doc = (r"\documentclass{article}\usepackage{amsmath,amssymb,xcolor}\definecolor{t}{HTML}{%s}\pagestyle{empty}\begin{document}\noindent\color{t}$\displaystyle %s$\end{document}" % (self.tema.gelap, tex))
            with tempfile.TemporaryDirectory() as d:
                (Path(d)/"r.tex").write_text(doc, encoding="utf-8")
                q = subprocess.run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "r.tex"], cwd=d, capture_output=True, text=True, timeout=90)
                if q.returncode: raise RuntimeError("LaTeX gagal: "+q.stdout[-800:])
                o = pymupdf.open(Path(d)/"r.pdf"); x = o[0].get_pixmap(dpi=1000, alpha=True); im = Image.frombytes("RGBa", (x.width, x.height), x.samples).convert("RGBA"); o.close()
            return im.crop(im.getchannel("A").getbbox())
        f = self._simpan("rumus", buat, tex, self.tema.gelap); w, h = Image.open(f).size; return f, w/1000, h/1000

    def qr(self, url):
        def buat():
            import io, segno
            b = io.BytesIO(); segno.make(url, error="m").save(b, kind="png", scale=16, border=2, dark="#"+self.tema.gelap); b.seek(0); return Image.open(b).convert("RGB")
        return self._simpan("qr", buat, url, self.tema.gelap)
