"""Gaya matplotlib yang menyatu dengan papan gelap di slide. Gambar berlatar transparan, tulisan putih.

    from grafik import gaya, simpan
    w = gaya(tema)                       # w['sorot'], w['pembanding'], w['negatif'], w['positif'], w['putih']
    f, ax = plt.subplots(figsize=(7, 4)) # ukuran figure = ukuran di slide (inci), jadi huruf 12 pt tetap 12 pt
    ...
    simpan(f, "aset", "nama")            # -> aset/grafik/nama.png, dipanggil k.grafik("nama", x, y, 7)
"""
import os
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm


def _campur(a, b, k): return "#"+"".join(f"{int(int(a[i:i+2], 16)*(1-k)+int(b[i:i+2], 16)*k):02X}" for i in (0, 2, 4))
def gaya(tema):
    for d in (Path(os.environ.get("LOCALAPPDATA", "~")).expanduser()/"Microsoft/Windows/Fonts", Path("C:/Windows/Fonts"), Path("~/Library/Fonts").expanduser(), Path("~/.local/share/fonts").expanduser()):
        for f in d.glob(tema.huruf_isi.replace(" ", "")+"*.ttf") if d.exists() else (): fm.fontManager.addfont(f)
    ada = tema.huruf_isi in {f.name for f in fm.fontManager.ttflist}
    plt.rcParams.update({"font.family": tema.huruf_isi if ada else "sans-serif", "font.size": 12, "text.color": "white", "axes.labelcolor": "white", "xtick.color": "white", "ytick.color": "white", "axes.edgecolor": _campur(tema.gelap, "FFFFFF", .45),
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "white", "grid.alpha": .13, "axes.axisbelow": True, "legend.frameon": False, "axes.titlesize": 13, "axes.titleweight": "bold", "figure.constrained_layout.use": True})
    return dict(putih="#FFFFFF", sorot="#"+tema.sorot, pembanding=_campur(tema.utama, "FFFFFF", .55), negatif=_campur(tema.penanda, "FFFFFF", .40), positif=_campur(tema.kedua, "FFFFFF", .40))
def simpan(f, aset, nama):
    o = Path(aset)/"grafik"; o.mkdir(parents=True, exist_ok=True); f.savefig(o/f"{nama}.png", dpi=220, transparent=True); plt.close(f); return o/f"{nama}.png"
