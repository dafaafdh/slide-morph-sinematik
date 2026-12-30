"""Merakit naskah.md menjadi .pptx tanpa menulis kode. Letak, ukuran, foto, dan gerakan diatur di sini.

  python rakit.py naskah.md hasil.pptx          berhenti bila naskah belum bersih
  python rakit.py naskah.md hasil.pptx --draf   tetap merakit untuk dilihat, walau masih ada catatan teks

Format naskah ada di references/naskah.md.
"""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesin import Deck, Tema, W, bawah, kuas, penuh, samping
from periksa_teks import baca_naskah, dari_md, laporan, periksa, tambahan_md

SUASANA = dict(kota="0B2A63 FBF6E9 123C8C F5B301 4E9A3B D7263D", laut="06344A F1F7EE 0B6E82 FFC145 2F8F6B E4572E", hutan="173A26 F7F5E6 2C6B3F F2B233 8A6A2F C8432B",
               senja="3B1C32 FFF4E6 8C2F4B FFB547 3F7D6E E0533D", lab="0E3440 F3F9F9 14707C FFB84D 5B7FBD D9485F")
SUSUNAN = "pembuka kartu papan nomor batang alur waktu foto tabel layar rumus grafik penutup".split()
KEPALA = {"judul", "penyaji", "suasana", "warna", "foto", "maskot", "lintas", "asing", "waktu", "aset", "daftar isi"}
BATAS = dict(kartu=6, papan=6, nomor=5, batang=7, alur=5, waktu=4, foto=4, layar=3, rumus=3, grafik=3)
XB, LB = .7, 11.9  # tepi kiri dan lebar isi


def daftar(t): return [x.strip() for x in (t or "").split(",") if x.strip()]
def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "slide"
def angka(t):
    m = re.search(r"-?\d[\d.,]*", t)
    if not m: return None
    n = m[0].rstrip(".,"); n = re.sub(r"[.,](?=\d{3}(?:\D|$))", "", n) if not re.match(r"-?0[.,]", n) else n
    return float(n.replace(",", "."))
def dua_baris(t):
    """Judul panjang dipecah menjadi dua baris yang seimbang."""
    w = t.split()
    if len(t) <= 16 or len(w) < 2: return t
    i = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i]))-len(" ".join(w[i:])))); return " ".join(w[:i])+"\n"+" ".join(w[i:])
def kontras(a, b):
    def l(h): return sum(w*(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for w, c in zip((.2126, .7152, .0722), (int(h[i:i+2], 16)/255 for i in (0, 2, 4))))
    x, y = sorted((l(a), l(b))); return (y+.05)/(x+.05)
def cek_warna(w):
    """Pasangan warna yang benar-benar dipakai untuk tulisan."""
    n = dict(zip("gelap terang utama sorot kedua penanda".split(), w), putih="FFFFFF"); P = [("putih", "gelap", 7), ("putih", "utama", 4.5), ("gelap", "terang", 7), ("sorot", "utama", 3), ("sorot", "gelap", 4), ("putih", "kedua", 3)]
    return [f"tulisan {a} di atas {b} sulit terbaca (kontras {kontras(n[a], n[b]):.1f}, butuh {m})" for a, b, m in P if kontras(n[a], n[b]) < m]
def berangka(r): return len(r) > 1 and len(r[0]) <= 14 and bool(re.search(r"\d", r[0]))


def pilih(v, i, n):
    """Susunan bawaan bila tidak ditulis di naskah."""
    if v.get("susunan"): return v["susunan"].lower()
    if i == 0: return "pembuka"
    if v["tabel"]: return "tabel"
    for k in ("layar", "rumus", "grafik"):
        if v.get(k): return k
    if v.get("kolom"): return "waktu"
    if not v["isi"]: return "penutup"
    if all(len(r) == 1 for r in v["isi"]): return "nomor"
    return "kartu" if all(berangka(r) for r in v["isi"]) else "papan"


def cek(kepala, S, bahan):
    """Kesalahan format, masing-masing dengan cara membetulkannya."""
    G, P = [], []; judul = {}
    if not S: return ["tidak ada slide: setiap slide harus dimulai dengan baris '## Judul Slide'"], P
    for k in kepala:
        if k not in KEPALA: P.append(f"baris '{k}:' di bagian atas tidak dikenal dan diabaikan. Yang dikenal: {', '.join(sorted(KEPALA))}")
    if not kepala.get("judul"): P.append("tulis 'judul: ...' di baris paling atas, sebelum slide pertama")
    if kepala.get("suasana", "kota").lower() not in SUASANA: G.append(f"suasana '{kepala['suasana']}' tidak ada. Pilih: {', '.join(SUASANA)}")
    if kepala.get("warna") and len(re.findall(r"\b[0-9A-Fa-f]{6}\b", kepala["warna"])) != 6: G.append("warna harus enam kode hex: gelap, terang, utama, sorot, kedua, penanda")
    else: G += [f"warna: {t}. Pakai warna yang lebih tua, atau hapus baris 'warna' dan pilih 'suasana'" for t in cek_warna(re.findall(r"\b[0-9A-Fa-f]{6}\b", kepala["warna"]))] if kepala.get("warna") else []
    tiga = [len(v["isi"]) == 3 for i, v in enumerate(S) if i and v["isi"]]
    if len(tiga) >= 6 and sum(tiga)/len(tiga) > .75: P.append(f"{sum(tiga)} dari {len(tiga)} slide berisi tepat tiga butir, sehingga terasa seragam. Gabungkan butir yang lemah atau pecah yang padat")
    for i, v in enumerate(S):
        n = f"slide {v['no']} '{v['judul']}'"; j = pilih(v, i, len(S)); m = len(v["isi"])
        if slug(v["judul"]) in judul: G.append(f"{n}: judul sama dengan slide {judul[slug(v['judul'])]}. Beri judul yang berbeda")
        judul[slug(v["judul"])] = v["no"]
        if j not in SUSUNAN: G.append(f"{n}: susunan '{j}' tidak ada. Pilih: {', '.join(SUSUNAN)}"); continue
        if v["asing"]: G.append(f"{n}: baris '{v['asing'][0][:50]}' tidak dikenal. Butir diawali '- ', keterangan ditulis 'kunci: isi'")
        if j in BATAS and m > BATAS[j]: G.append(f"{n}: {m} butir terlalu banyak untuk '{j}' (paling banyak {BATAS[j]}). Pecah menjadi dua slide atau hapus yang lemah")
        if j in ("kartu", "nomor", "batang", "alur", "waktu", "foto", "papan") and not m: G.append(f"{n}: susunan '{j}' membutuhkan butir yang diawali '- '")
        if j == "batang":
            for r in v["isi"]:
                if r[0] != "kartu" and (len(r) < 2 or angka(r[1]) is None): G.append(f"{n}: butir batang ditulis '- nama | angka', yang salah: '{' | '.join(r)}'")
        if j == "waktu":
            K = daftar(v.get("kolom"))
            if not K: G.append(f"{n}: tambahkan 'kolom: Januari, Februari, Maret'")
            for r in v["isi"]:
                if len(r) == 4 and K and None not in (a := posisi(r[2], K, 0), b := posisi(r[3], K, 1)) and (b-a)*11.5/len(K) < 2.3: P.append(f"{n}: balok '{r[0]}' sempit, jadi keterangannya '{r[1]}' tidak ditampilkan. Sebutkan di catatan")
            for r in v["isi"]:
                if len(r) != 4 or posisi(r[2], K, 0) is None or posisi(r[3], K, 1) is None: G.append(f"{n}: butir waktu ditulis '- nama | keterangan | kolom mulai | kolom selesai', yang salah: '{' | '.join(r)}'")
        if j == "tabel" and (len({len(r) for r in v["tabel"]}) != 1 or len(v["tabel"]) < 2): G.append(f"{n}: tabel ditulis '| a | b |' dengan jumlah kolom yang sama di setiap baris")
        if j == "tabel" and len(v["tabel"]) > 9: G.append(f"{n}: tabel {len(v['tabel'])} baris terlalu panjang, paling banyak 9")
        if j in ("layar", "rumus", "grafik") and not v.get(j): G.append(f"{n}: tambahkan '{j}: ...'")
        if len(v.get("sub", "")) > 62: P.append(f"{n}: sub {len(v['sub'])} huruf, akan dikecilkan. Pendekkan menjadi paling banyak 60")
        if not v.get("catatan") and j != "penutup": P.append(f"{n}: belum ada catatan pembicara")
        if not re.fullmatch(r"\d+", v.get("detik", "")) and not v.get("lampiran"): P.append(f"{n}: tulis 'detik: 40' (angka saja)")
        for x in [t.removesuffix(" balik") for t in daftar(v.get("foto"))]:
            if x != "tidak" and not bahan.cari("latar", x): P.append(f"{n}: foto '{x}' tidak ada di aset/latar")
    for k, L in (("foto", daftar(kepala.get("foto"))),):
        P += [f"foto '{x}' tidak ada di aset/latar" for x in L if not bahan.cari("latar", x)]
    J = " ".join(v["judul"].lower() for v in S)
    if len(S) >= 7 and "tujuan" in J and not re.search(r"simpulan|conclusion", J): P.append("ada slide tujuan tetapi tidak ada slide Simpulan. Tambahkan 'Simpulan' yang menjawab setiap tujuan dengan urutan yang sama dan memakai angka")
    if not any(v.get("bagian") for v in S): P.append("belum ada 'bagian:', padahal bagian dipakai untuk navigasi dan daftar isi")
    for v in S:
        for k in ("tombol", "lewati"):
            t = v.get(k, "").split("->")[-1].strip()
            if t and not t.startswith("http") and slug(t) not in judul: G.append(f"slide {v['no']}: {k} menuju '{t}', padahal tidak ada slide dengan judul itu")
    return G, P


def posisi(t, K, akhir):
    if t in K: return K.index(t)+akhir
    try: return float(t.replace(",", "."))
    except ValueError: return None


def ukuran(k, R, w):
    """Satu ukuran huruf untuk semua angka pada kartu yang sejajar."""
    u = 44
    while u > 24 and max(k.d.ukur.lebar(r[0], u, True) for r in R) > w-.55: u -= 2
    return u
def tumpuk_papan(k, R, x, y, w, yb, uk=18):
    n = len(R); sela = .2; h = min({1: 2.4, 2: 1.95}.get(n, 1.55), (yb-y-sela*(n-1))/n)
    for i, r in enumerate(R): k.papan(x, y+i*(h+sela), w, h, r[0] if len(r) > 1 else None, " ".join(r[1:]) or r[0], uk if h > 1.15 else 16, 24 if h > 1.15 else 20)
def baris_papan(k, R, y, h, x=XB, w=LB, uk=18):
    n = len(R); u = (w-.3*(n-1))/n
    for i, r in enumerate(R): k.papan(x+i*(u+.3), y, u, h, r[0] if len(r) > 1 else None, " ".join(r[1:]) or r[0], uk)
def baris_kartu(k, R, y, h, x=XB, w=LB, **kw):
    n = len(R); lebar = min(w, 4.6*n+.4*(n-1)); k.deret_kartu(x+(w-lebar)/2, y, lebar, h, [(r[0], " ".join(r[1:])) for r in R], sela=.4, pin=True, uk=ukuran(k, R, (lebar-.4*(n-1))/n), **kw)


def susun(v, j, foto, ragam, balik=False):
    """-> (foto latar, fungsi isi). ragam bergantian 0 dan 1 supaya slide bersebelahan tidak serupa."""
    R = v["isi"]; n = len(R); A = [r for r in R if berangka(r)]; P = [r for r in R if not berangka(r)]; campur = j in ("papan", "kartu") and A and P
    # Bentuk foto dipilih lebih dulu karena menentukan lebar isi.
    if j == "pembuka" or j == "penutup": bentuk = "penuh"
    elif j in ("tabel", "foto", "layar", "rumus", "grafik", "waktu"): bentuk = None
    elif campur: bentuk = "samping" if len(A) <= 2 and len(P) <= 3 else None
    elif j == "nomor": bentuk = "kuas" if ragam else "samping"
    elif j == "batang": bentuk = "samping"
    elif j == "alur": bentuk = "bawah"
    elif n > 3: bentuk = "bawah"
    else: bentuk = "bawah" if j == "kartu" and n == 3 or not ragam and n > 1 else "samping"
    ada = foto and bentuk
    f = None if not ada else dict(penuh=lambda: penuh(foto, gelap=.42, **(dict(balik=True, zoom=1.4, fokus=(0, .5)) if balik else {})), samping=lambda: samping(foto, x=8.0, w=7.4), kuas=lambda: kuas(foto), bawah=lambda: bawah(foto, y=3.6))[bentuk]()
    sempit = bentuk in ("samping", "kuas"); w = 6.9 if ada and sempit else LB

    def isi(k):
        if j == "pembuka":
            t = dua_baris(v["judul"].upper()); L = [" ".join(r) for r in R]; q = k.judul(t, v.get("sub"), x=.75, y=1.0, w=8.8, uk=76)
            if L: k.papan(.75, max(k.bawah_judul+.25, 4.5), 7.2, .3+.42*len(L), None, L, 19, alfa=75)
            return
        if j == "penutup":
            k.judul(dua_baris(v["judul"]), v.get("sub"), x=.75, y=2.4, w=9, uk=80)
            if R: k.papan(.75, k.bawah_judul+.25, 7.2, .3+.42*n, None, [" ".join(r) for r in R], 19, alfa=75)
            return
        k.judul(v["judul"], v.get("sub"), w=9.0 if not (ada and sempit) else 7.6)
        y = k.bawah_judul+.25; yb = 6.15 if v.get("tombol") else 6.6; t = yb-y
        if campur and len(A) <= 2 and len(P) <= 3:
            tumpuk_papan(k, P, XB, y, 6.9, yb); h = min(2.1, (t-.35*(len(A)-1))/len(A)); k.deret_kartu(8.35, y+.15, 4.2, h*len(A)+.35*(len(A)-1), [(r[0], " ".join(r[1:])) for r in A], sela=.35, tegak=True, pin=True, uk=ukuran(k, A, 4.2))
        elif campur: baris_papan(k, P, y, t*.46); baris_kartu(k, A, y+t*.46+.45, t*.54-.5)
        elif j == "kartu":
            if n > 4: a = (n+1)//2; h = (t-.6)/2; baris_kartu(k, R[:a], y+.12, h); baris_kartu(k, R[a:], y+h+.6, h)
            elif ada and sempit: h = min(2.2, (t-.3*(n-1))/n); k.deret_kartu(XB+.2, y+.1, 6.2, h*n+.3*(n-1), [(r[0], " ".join(r[1:])) for r in R], sela=.3, tegak=True, pin=True, uk=ukuran(k, R, 6.2))
            else: baris_kartu(k, R, y+(.35 if ada else .75), 2.5 if ada else 2.8)
        elif j == "papan":
            if sempit and ada: tumpuk_papan(k, R, XB, y, w, yb)
            elif n > 3: a = (n+1)//2; h = min(2.1, (t-.25)/2); baris_papan(k, R[:a], y, h); baris_papan(k, R[a:], y+h+.25, h)
            else: baris_papan(k, R, y+(.15 if ada else .55), (2.3 if ada else 2.8) if n > 1 else 1.9, uk=18 if ada else 20)
        elif j == "nomor": sela = .17; h = min(1.0, (t-sela*(n-1))/n); k.daftar_nomor(XB, y, w if ada else LB, [" ".join(r) for r in R], h=h, sela=sela)
        elif j == "batang":
            D = [r for r in R if r[0] != "kartu"]; C = [r[1:] for r in R if r[0] == "kartu"]; puncak = max(abs(angka(r[1])) for r in D); tanda = any("sorot" in r[2:] for r in D); lw = w if ada or not C else 7.4
            dy = min({1: 1.5, 2: 1.5, 3: 1.2}.get(len(D), .85), (t-.35)/len(D)); k.batang(XB+.25, y+.22, lw-.5, [(r[0], angka(r[1]), r[1], "sorot" if ("sorot" in r[2:] or not tanda and abs(angka(r[1])) == puncak) else "utama") for r in D], dy=dy, tb=min(.62, dy*.68), uk=17, lebar_nama=2.5 if lw < 8 else 3.6)
            if C: k.deret_kartu(8.7, y+.2, 3.7, 1.9*len(C)+.3*(len(C)-1), [(r[0], " ".join(r[1:])) for r in C], tegak=True, pin=True)
        elif j == "alur":
            y += 0 if ada else .5; k.alur(XB, y+.1, LB, 1.05, [(r[0], "ujung") if i in (0, n-1) else r[0] for i, r in enumerate(R)], uk=17); u = (LB-.45*(n-1))/n
            for i, r in enumerate(R):
                if len(r) > 1: k.papan(XB+i*(u+.45), y+1.4, u, 1.5, None, " ".join(r[1:]), 16)
        elif j == "waktu":
            K = daftar(v["kolom"]); W4 = ["utama", "kedua", "penanda", "utama"]; k.garis_waktu(y+.1, K, [(r[0], r[1] if (posisi(r[3], K, 1)-posisi(r[2], K, 0))*11.5/len(K) >= 2.3 else "", posisi(r[2], K, 0), posisi(r[3], K, 1), W4[i]) for i, r in enumerate(R)], dy=min(1.25, (t-1.0)/n))
        elif j == "foto": k.jemuran(y-.25, [(r[0], " ".join(r[1:])) for r in R], w={1: 5.4, 2: 4.7, 3: 3.85}.get(n), rasio=3/2)
        elif j == "tabel":
            T = v["tabel"]; L = [max(6, min(34, max(len(r[c]) for r in T)))+2 for c in range(len(T[0]))]; lt = min(LB, sum(L)*.17); lt = max(lt, 9.0); tb = min(.62, t/len(T)); k.tabel(XB, y, [lt*x/sum(L) for x in L], T, 20 if tb > .6 else 18 if tb > .5 else 15, tb)
        elif j == "layar":
            k.laptop(v["layar"], 6.5 if R else 3.2, y-.1, 6.4 if R else 6.9)
            if R: tumpuk_papan(k, R, XB, y, 5.5, yb)
        elif j == "rumus":
            k.rumus(v["rumus"], XB, y, LB, 2.1, skala=3.4)
            if R: baris_papan(k, R, y+2.4, min(1.7, t-2.4))
        elif j == "grafik":
            k.grafik(v["grafik"], XB+.15, y+.12, 7.2 if R else 9.0)
            if R: tumpuk_papan(k, R, 8.6, y, 4.0, yb, 16)
        if v.get("tombol"):
            a, _, b = v["tombol"].rpartition("->"); b = b.strip(); k.tombol(a.strip() or "Buka", 9.4, 6.3, 3.2, h=.5, uk=18, **({"url": b} if b.startswith("http") else {"ke": slug(b)}))
        if v.get("lewati"): k.tombol_lewati("Lewati", slug(v["lewati"].split("->")[-1]))
        if v.get("sumber"): k.sumber(v["sumber"] if v["sumber"].lower().startswith("sumber") else "Sumber: "+v["sumber"])
    return f, isi


def rakit(naskah, keluar, ubah=None):
    """ubah: {judul slide: fungsi(k)} untuk mengganti isi slide tertentu dengan kode sendiri (lihat mesin.md)."""
    kepala, S = baca_naskah(naskah); aset = Path(naskah).resolve().parent/(kepala.get("aset") or "aset")
    w = re.findall(r"\b[0-9A-Fa-f]{6}\b", kepala.get("warna", "")) or SUASANA[kepala.get("suasana", "kota").lower()].split()
    d = Deck(kepala.get("judul") or S[0]["judul"], aset=str(aset), tema=Tema(*w), penulis=kepala.get("penyaji", ""), maskot=[] if kepala.get("maskot", "").lower() == "tidak" else daftar(kepala.get("maskot")) or ["burung"], lintas=daftar(kepala.get("lintas")), istilah_asing=daftar(kepala.get("asing")))
    F = daftar(kepala.get("foto")) or sorted({p.stem for p in (aset/"latar").glob("*.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")})
    utama = [v for v in S if not v.get("lampiran")]; nb = sum(bool(v.get("bagian")) for v in utama); minta = kepala.get("daftar isi", "").lower(); isi_ya = minta == "ya" or minta != "tidak" and nb >= 3 and len(utama) >= 12
    g = 0; lalu = None
    for i, v in enumerate(utama):
        j = pilih(v, i, len(utama)); mau = daftar(v.get("foto")); balik = bool(mau) and mau[0].endswith(" balik"); mau = [mau[0].removesuffix(" balik")] if mau else []; f = None if mau == ["tidak"] else mau[0] if mau else (F[g % len(F)] if F else None)
        ft, fn = susun(v, j, f, i % 2, balik)
        if ft and not mau: g += 1
        if f and not ft and mau and mau != ["tidak"]: d.peringatan.append(f"[{v['judul']}] susunan '{j}' tidak memakai foto latar, jadi foto '{f}' tidak ditampilkan")
        b = [x.strip() for x in v.get("bagian", "").split("|")]; b = b if b[0] and b[0] != lalu else [""]; lalu = b[0] or lalu
        k = {"latar": "dalam", "detik": int(v.get("detik") or 40)} if j in ("pembuka", "penutup") else {"detik": int(v.get("detik") or 40)}
        d.slide(slug(v["judul"]), b[0] or None, (b[1] if len(b) > 1 else v["judul"]) if b[0] else "", foto=ft, catatan=v.get("catatan", ""), **k)((ubah or {}).get(v["judul"], fn))
        if i == 0 and isi_ya: d.daftar_isi(maskot=False)
    for v in S:
        if v.get("lampiran"): d.lampiran(slug(v["judul"]), catatan=v.get("catatan", ""))((ubah or {}).get(v["judul"], susun(v, pilih(v, 1, 9), None, 0)[1]))
    d.simpan(keluar); return d


def utama():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 1: sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    naskah, keluar = a[0], (a+["hasil.pptx"])[1]; kepala, S = baca_naskah(naskah)
    from bahan import Bahan
    G, P = cek(kepala, S, Bahan(str(Path(naskah).resolve().parent/(kepala.get("aset") or "aset")), Tema()))
    for t in P: print("SARAN", t)
    for t in G: print("SALAH", t)
    if G: sys.exit(f"\nBELUM DIRAKIT: betulkan {len(G)} baris SALAH di {naskah}, lalu jalankan lagi perintah yang sama.")
    T = laporan(naskah); lubang = re.findall(r"\[(?:isi|cek):[^\]]*\]", open(naskah, encoding="utf-8-sig").read())
    if (T or lubang) and "--draf" not in sys.argv: sys.exit(f"\nBELUM DIRAKIT: {len(T)} catatan teks dan {len(lubang)} tanda [isi:]/[cek:]. Tulis ulang yang ditandai dengan fakta dan tanyakan yang kosong kepada pengguna. Untuk melihat bentuknya dulu, tambahkan --draf.")
    rakit(naskah, keluar); sys.stdout.flush()
    subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).with_name("periksa.py")), keluar])
    print(f"\nLANGKAH BERIKUTNYA: render {keluar}, buka setiap gambarnya, lalu cocokkan dengan daftar di references/pemeriksaan.md.")


if __name__ == "__main__": utama()
