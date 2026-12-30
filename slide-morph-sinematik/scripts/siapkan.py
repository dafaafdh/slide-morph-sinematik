"""Memeriksa perangkat dan membuat folder kerja. Jalankan sekali di awal:  python siapkan.py proyek"""
import importlib.util, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
ada = lambda m: importlib.util.find_spec(m) is not None

FAKTA = "| Fakta | Angka atau nama persis | Sumber | Dipakai di slide |\n|---|---|---|---|\n"


def main(p):
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    kurang = [n for m, n in (("pptx", "python-pptx"), ("PIL", "pillow"), ("numpy", "numpy"), ("lxml", "lxml")) if not ada(m)]
    print(f"Python {sys.version.split()[0]}:", "OK" if sys.version_info >= (3, 10) else "TERLALU LAMA, butuh 3.10 ke atas")
    print("pustaka wajib:", "OK" if not kurang else "BELUM ADA. Jalankan: pip install "+" ".join(kurang))
    if not kurang:
        from mesin import Tema, Ukur
        t = Tema(); u = Ukur(t)
        for j, n in ((True, "Barlow Condensed"), (False, "Plus Jakarta Sans")): print(f"huruf {n}:", "OK" if u.f[j] else "BELUM TERPASANG. Minta pengguna memasangnya dari Google Fonts, lalu rakit ulang")
    if sys.platform == "win32": print("render PowerPoint:", "pustaka OK" if ada("win32com") else "BELUM ADA. Jalankan: pip install pywin32")
    for m, n, g in (("matplotlib", "matplotlib", "grafik"), ("fitz", "pymupdf", "rumus dan render di Mac/Linux"), ("segno", "segno", "kode QR"), ("rembg", '"rembg[cpu]"', "menghapus latar foto")):
        if not ada(m): print(f"opsional, untuk {g}: pip install {n}")
    p = Path(p)
    for s in ("latar", "objek", "foto", "grafik"): (p/"aset"/s).mkdir(parents=True, exist_ok=True)
    for n, isi in (("fakta.md", FAKTA), ("naskah.md", Path(__file__).with_name("contoh_naskah.md").read_text(encoding="utf-8"))):
        if not (p/n).exists(): (p/n).write_text(isi, encoding="utf-8")
    print(f"\nfolder kerja: {p.resolve()}\nLANGKAH BERIKUTNYA: isi fakta.md dari bahan pengguna. naskah.md masih berisi contoh, ganti SELURUH isinya.")


if __name__ == "__main__": main(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__)
