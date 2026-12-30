"""Menandai ciri tulisan AI dan teks tanpa fakta.

  python periksa_teks.py naskah.md      sebelum slide dirakit (format naskah ada di references/penulisan.md)
  python periksa_teks.py hasil.pptx     setelah dirakit, termasuk catatan pembicara

Yang ditandai ditulis ulang dengan fakta, bukan diganti sinonim. Lolos pemeriksaan ini belum berarti teksnya bagus.
"""
import re, sys
from collections import Counter
from pathlib import Path

KOSONG = r"""signifikan(?! secara statistik)|komprehensif|holistik|inovatif|inovasi berkelanjutan|optimal(?!isasi|kan)|krusial|esensial|transformatif|sinergi\w*|revolusioner|mutakhir|canggih|unggul|tak ternilai|luar biasa|berharga|mendalam|menyeluruh dan|berdaya saing|berdampak (?:nyata|positif|besar)|dampak (?:positif|nyata|besar)|solusi (?:cerdas|terbaik|tepat)|era (?:digital|modern|globalisasi)|di tengah (?:dinamika|pesatnya)|perkembangan (?:teknologi )?yang pesat|(?:tidak|tak) dapat dipungkiri|(?:memainkan|memegang|memiliki) peran(?:an)? (?:yang )?(?:sangat )?(?:penting|krusial|vital)|kunci (?:utama|keberhasilan|sukses)|membuka (?:wawasan|peluang baru|jalan)|landasan (?:yang )?(?:kokoh|kuat)|lebih dari sekadar|masa depan (?:yang )?(?:lebih )?(?:cerah|baik|berkelanjutan)|merajut|menjelajahi|menyelami|menyongsong|menuju masa depan|wujud nyata|langkah nyata|secara (?:keseluruhan|optimal|efektif dan efisien)|efektif dan efisien|penting untuk (?:dicatat|diingat)|perlu diketahui|mari kita|dengan demikian dapat disimpulkan|diharapkan (?:dapat|mampu)|ke depannya
|delv(?:e|ing)|leverag\w+|seamless\w*|robust|pivotal|crucial|vital role|unlock\w*|empower\w*|game.?chang\w+|cutting.?edge|state.of.the.art|landscape|tapestry|testament|realm|holistic|synerg\w+|transformative|innovative|actionable insights?|in today'?s|fast.paced|ever.evolving|it'?s worth noting|at the end of the day|elevate|foster(?:ing)?|underscore\w*|showcas\w+|paradigm"""
POLA = [
    ("kata kosong", re.compile(r"\b(?:"+KOSONG.replace("\n", "")+r")\b", re.I)),
    ("kontras palsu, tulis bagian keduanya saja", re.compile(r"\b(?:bukan|tidak|tak) (?:hanya|sekadar|cuma|semata)\b.{3,90}?\b(?:tetapi|tapi|melainkan|namun)\b|\bnot (?:just|only|merely)\b.{3,90}?\bbut\b|\bbukan sekadar\b", re.I)),
    ("buntut yang menafsirkan, berhenti setelah faktanya", re.compile(r", (?:sehingga|yang) (?:menunjukkan|mencerminkan|menegaskan|membuktikan) (?:betapa|pentingnya|komitmen|bahwa pentingnya)[^.]*|\bmenunjukkan (?:betapa|pentingnya)\b|, (?:highlighting|underscoring|demonstrating|ensuring) [^.]*", re.I)),
    ("tanda pisah panjang, pakai koma atau titik", re.compile(r"\s*\u2014\s*|\s\u2013\s(?=[A-Za-z])")),
    ("titik koma, pecah kalimatnya", re.compile(r";")),
    ("tanda seru", re.compile(r"\w!")),
    ("emoji", re.compile("[\U0001F300-\U0001FAFF\u2600-\u26FF\u2705\u2728\u274C]")),
    ("kata mubazir", re.compile(r"\b(?:adalah merupakan|agar supaya|demi untuk|disebabkan karena|sejak dari|dan lain sebagainya)\b", re.I)),
]
BUKA = re.compile(r"^(?:pada|di|dalam) (?:slide|bagian|halaman) (?:ini|berikut)|^(?:selanjutnya|berikutnya),? (?:saya|kami|kita) akan|^(?:on|in) this slide", re.I)
TIGA = re.compile(r"\b[\w-]+, [\w-]+,? (?:dan|serta|and) [\w-]+\b")
FAKTA = re.compile(r"\d|\[isi:|(?<=[a-z,] )[A-Z][\w-]+|\b[A-Z]{2,}\b|\b(?:satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh|belas|puluh|ratus|ribu|juta|setengah|sepertiga|seperempat|half|one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|thousand|million)\b", re.M)


KUNCI = "bagian detik sub susunan sumber foto layar grafik rumus kolom tombol lewati lampiran catatan".split()


def baca_naskah(f):
    """naskah.md -> (kepala, [slide]). Dipakai juga oleh rakit.py, jadi hanya ada satu aturan format."""
    s = open(f, encoding="utf-8-sig").read(); s = re.sub(r"^```\w*\s*$", "", s, flags=re.M); B = re.split(r"^##(?!#) *", s, flags=re.M); kepala, S = {}, []
    for l in B[0].splitlines():
        m = re.match(r"\s*([A-Za-z ]+?) *: *(.*)$", l)
        if m: kepala[m[1].lower()] = m[2].strip()
    for b in B[1:]:
        L = b.strip().splitlines(); v = dict(no=len(S)+1, judul=L[0].strip() if L else "", isi=[], tabel=[], asing=[]); di = False
        for l in L[1:]:
            l = l.strip(); m = re.match(r"([A-Za-z ]{3,12}?) *: *(.*)$", l); k = m and {"note": "catatan", "notes": "catatan"}.get(m[1].lower(), m[1].lower())
            if k in KUNCI: v[k] = m[2].strip(); di = k == "catatan"
            elif re.match(r"\|.*\|$", l):
                r = [t.strip() for t in l.strip("|").split("|")]; di = False
                if not all(re.fullmatch(r":?-+:?", t) for t in r): v["tabel"].append(r)
            elif re.match(r"[-*] |\d+\. ", l): v["isi"].append([t.strip() for t in re.sub(r"^(?:[-*]|\d+\.) +", "", l).split("|") if t.strip()]); di = False
            elif l and di: v["catatan"] += " "+l
            elif l and not l.startswith(("#", "---", "<!--")): v["asing"].append(l)
        S.append(v)
    return kepala, S


def dari_md(f):
    """-> [(nomor, judul, sub, [teks lain], catatan)]"""
    H = []
    for v in baca_naskah(f)[1]:
        sus = v.get("susunan", ""); isi = [t for r in v["isi"] for t in (r[1:] if sus == "foto" else r[:2] if sus == "waktu" else r) if t not in ("sorot", "kartu")]
        H.append((v["no"], v["judul"], v.get("sub", ""), isi+v["asing"], v.get("catatan", "")))
    return H


def dari_pptx(f):
    from pptx import Presentation
    p = Presentation(f); W, H = p.slide_width, p.slide_height; S = []
    for i, s in enumerate(p.slides, 1):
        J, isi = [], []
        for q in s.shapes:
            if q.has_table if hasattr(q, "has_table") else False: continue  # isi tabel bukan kalimat
            if not q.has_text_frame or q.left is None or not (0 <= q.left+q.width/2 <= W and 0 <= q.top+q.height/2 <= H): continue
            t = [g.text.replace("\x0b", " ").strip() for g in q.text_frame.paragraphs if g.text.strip()]
            if re.search(r"navigasi|tombol|sumber", q.name) or (t and re.match(r"(?:sumber|source|data|foto|photo) ?:", t[0], re.I)): continue
            (J if "judul" in q.name else isi).append(t)
        J = [" ".join(t) for t in J if t]; isi = [x for t in isi for x in t]
        c = re.sub(r"\s*\(sekitar \d+ detik\)\s*$", "", s.notes_slide.notes_text_frame.text) if s.has_notes_slide else ""
        S.append((i, J[0] if J else "", J[1] if len(J) > 1 else "", isi, c.strip()))
    return S


def periksa(S):
    M, tiga, mulai = [], 0, Counter()
    for n, judul, sub, isi, cat in S:
        T = [("judul", judul), ("keterangan judul", sub)]+[("isi", t) for t in isi]+[("catatan", cat)]
        for di, t in T:
            for nama, r in POLA:
                for m in r.finditer(t): M.append((n, f"{di}: {nama}: '{(m[0] if len(m[0].strip()) > 3 else t[max(0, m.start()-25):m.end()+20]).strip()[:80]}'"))
        for di, t in T[:2]:
            if t.rstrip().endswith("?"): M.append((n, f"{di} berupa pertanyaan pancingan: '{t[:60]}'"))
        if len(judul.split()) > 9: M.append((n, f"judul {len(judul.split())} kata, jadikan topik 2 sampai 5 kata"))
        if len(sub.split()) > 15: M.append((n, f"keterangan judul {len(sub.split())} kata, paling banyak sekitar 12"))
        for t in isi:
            for k in re.split(r"(?<=[.!?]) +", t):
                if len(k.split()) > 24: M.append((n, f"kalimat {len(k.split())} kata di layar: '{k[:60]}...'"))
        kata = sum(len(t.split()) for t in [judul, sub]+isi)
        if kata > 95: M.append((n, f"{kata} kata di layar, terlalu padat"))
        layar = "\n".join([sub]+isi)
        if len(layar.split()) >= max(14, 4*len(isi)) and not FAKTA.search(layar): M.append((n, "tidak ada angka, nama, atau tempat di layar: isi dengan fakta atau hapus slide ini"))
        if BUKA.search(cat): M.append((n, "catatan dibuka dengan 'pada slide ini', mulai langsung dari isinya"))
        A, B = set(re.findall(r"\w{4,}", cat.lower())), set(re.findall(r"\w{4,}", (judul+" "+layar).lower()))
        ac, al = (set(re.findall(r"\d+(?:[.,]\d+)*", t)) for t in (cat, judul+" "+layar)); kc = [k for k in re.split(r"(?<=[.!?]) +", cat) if k]
        if len(ac) >= 3 and ac <= al and len(kc) <= 3 and len(cat.split()) <= 35: M.append((n, "catatan hanya menyebut ulang angka di layar, tambahkan sebab, cara membaca, atau kejadian di baliknya"))
        elif len(A) >= 8 and len(A & B)/len(A) > .8: M.append((n, "catatan hanya membacakan slide, tambahkan hal yang tidak tertulis"))
        tiga += bool(TIGA.search(layar+" "+cat))
        for k in re.split(r"(?<=[.!?]) +", cat):
            w = re.findall(r"\w+", k.lower())[:2]
            if len(w) == 2: mulai[" ".join(w)] += 1
    N = len(S)
    if N >= 6 and tiga/N > .6: M.append((0, f"pola 'a, b, dan c' ada di {tiga} dari {N} slide, terlalu seragam"))
    for w, c in mulai.most_common(3):
        if c >= 5 and c/max(1, N) > .3: M.append((0, f"{c} kalimat catatan dibuka dengan '{w}', variasikan"))
    return M


def tambahan_md(f, S):
    """Waktu tiap slide dan angka yang tidak ada di fakta.md."""
    M, jumlah = [], 0; s = open(f, encoding="utf-8-sig").read(); fk = Path(f).with_name("fakta.md")
    for (n, judul, sub, isi, cat), b in zip(S, re.split(r"^## +", s, flags=re.M)[1:]):
        m = re.search(r"^detik *: *(\d+)", b, re.M | re.I)
        if m:
            d = int(m[1]); jumlah += d
            if len(cat.split()) > 2.4*d: M.append((n, f"catatan {len(cat.split())} kata tidak cukup diucapkan dalam {d} detik"))
    if fk.exists():
        angka = lambda t: set(re.findall(r"\d+(?:[.,]\d+)*", t)); A = angka(fk.read_text(encoding="utf-8-sig"))
        for n, judul, sub, isi, cat in S:
            x = sorted(angka("\n".join([judul, sub, *isi, cat]))-A)
            if x: M.append((n, f"angka {', '.join(x)} tidak ada di fakta.md: tambahkan sumber atau hitungannya, atau hapus"))
    if jumlah: print(f"{jumlah/60:.1f} menit menurut naskah")
    return M


def laporan(f):
    S = dari_pptx(f) if f.lower().endswith(".pptx") else dari_md(f); M = periksa(S)
    if not f.lower().endswith(".pptx"): M = sorted(M+tambahan_md(f, S), key=lambda m: m[0])
    if not S: print("tidak ada slide yang terbaca, naskah harus memakai '## Judul'")
    for n, t in M: print(f"TEKS {n or 'seluruh deck'}: {t}")
    print(f"{len(S)} slide, {len(M)} catatan teks"+("" if M else ". Lanjutkan dengan membaca judul dan keterangannya secara berurutan."))
    isi = sum(bool(re.search(r"\[(?:isi|cek):", " ".join([s[1], s[2], *s[3], s[4]]))) for s in S)
    if isi: print(f"{isi} slide masih menunggu pengguna ([isi: ...] atau [cek: ...])")
    return M


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    laporan(sys.argv[1])
