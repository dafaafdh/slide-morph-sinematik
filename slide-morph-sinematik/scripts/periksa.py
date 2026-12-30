"""Pemeriksaan otomatis:  python periksa.py hasil.pptx [kata yang tidak boleh muncul ...]"""
import math, re, sys
from collections import Counter
from pptx import Presentation
if len(sys.argv) < 2: sys.exit(__doc__)
p = Presentation(sys.argv[1]); S = list(p.slides); W, H = p.slide_width, p.slide_height; ids = {s.slide_id: i for i, s in enumerate(S, 1)}; M = []
kelihatan = lambda q: q.left is not None and 0 <= q.left+q.width/2 <= W and 0 <= q.top+q.height/2 <= H
hias = re.compile(r"/(maskot|lintas|hiasan|foto latar|benang|objek)|dasar|^Latar"); detik = 0; sebelum = None
for i, s in enumerate(S, 1):
    B = [q for q in s.shapes if kelihatan(q)]; isi = [q for q in B if not hias.search(q.name)]
    for n, c in Counter(q.name for q in s.shapes).items():
        if c > 1: M.append(f"{i}: nama ganda '{n}' (Morph bisa salah memasangkan)")
    for q in isi:
        t = .02*W
        if q.left < -t or q.top < -t or q.left+q.width > W+t or q.top+q.height > H+t: M.append(f"{i}: '{q.name}' keluar dari layar")
        if q.has_text_frame:
            for r in (r for g in q.text_frame.paragraphs for r in g.runs):
                if r.font.size and r.font.size.pt < 11 and r.text.strip(): M.append(f"{i}: huruf {r.font.size.pt:g} pt terlalu kecil: '{r.text[:30]}'")
    def kotak(q):  # kotak pembatas setelah diputar
        r = math.radians(q.rotation); w = abs(q.width*math.cos(r))+abs(q.height*math.sin(r)); h = abs(q.width*math.sin(r))+abs(q.height*math.cos(r)); x, y = q.left+q.width/2, q.top+q.height/2
        return q, x-w/2, y-h/2, x+w/2, y+h/2
    K = [kotak(q) for q in isi if (q.shape_type == 13 or (q.has_text_frame and q.text_frame.text.strip())) and not re.search(r" (pin|alas|teks)$|label|sapu|navigasi", q.name) and "logo" not in q.name]
    for a in range(len(K)):  # benda isi yang saling menimpa sebagian
        for b in range(a+1, len(K)):
            u, v = K[a], K[b]; lx, ly = min(u[3], v[3])-max(u[1], v[1]), min(u[4], v[4])-max(u[2], v[2]); kecil = min(u[0].width*u[0].height, v[0].width*v[0].height) or 1
            if lx > .012*W and ly > .02*H and lx*ly < .85*kecil: M.append(f"{i}: '{u[0].name}' menimpa '{v[0].name}'")
    kata = sum(len(q.text_frame.text.split()) for q in isi if q.has_text_frame)
    if kata > 110: M.append(f"{i}: {kata} kata di layar, terlalu padat untuk presentasi lisan")
    for q in B:
        if q.shape_type == 13 and not q._element.nvPicPr.cNvPr.get("descr"): M.append(f"{i}: gambar '{q.name}' tanpa teks alternatif")
        if hasattr(q, "click_action") and "tombol" in q.name:
            c = q.click_action; t = c.target_slide; print(f"  slide {i} {q.text_frame.text!r} ->", ids[t.slide_id] if t is not None else c.hyperlink.address)
            if t is None and not c.hyperlink.address: M.append(f"{i}: tombol tanpa tujuan")
    f = {q.image.sha1 for q in B if "/foto latar" in q.name and q.shape_type == 13}
    if f and f == sebelum: M.append(f"{i}: foto latar sama dengan slide sebelumnya")
    sebelum = f; n = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""; m = re.search(r"sekitar (\d+) detik", n); detik += int(m[1]) if m else 0
    if len(n.split()) < 5: M.append(f"{i}: catatan pembicara kosong")
    semua = " ".join([n]+[q.text_frame.text for q in s.shapes if q.has_text_frame])
    for k in sys.argv[2:]:
        if k.lower() in semua.lower(): M.append(f"{i}: memuat '{k}'")
print(f"{len(S)} slide, {detik/60:.1f} menit menurut catatan"); print("\n".join("PERHATIAN "+m for m in M) or "tata letak: tidak ada masalah")
from periksa_teks import laporan
laporan(sys.argv[1])
