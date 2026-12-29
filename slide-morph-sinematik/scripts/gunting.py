"""Hapus latar foto menjadi PNG transparan, berjalan lokal.  Butuh: pip install rembg[cpu]  (atau rembg[gpu])

  python gunting.py aset/objek mobil.jpg ikan.jpg            # model bawaan: isnet-general-use (ringan, 180 MB)
  python gunting.py --model birefnet-general aset/objek ...  # tepi bulu, daun, dan rambut lebih halus (sekitar 1 GB)

Hasil juga ditempel di latar magenta (<nama>-cek.jpg) supaya sisa latar dan tepi kotor mudah terlihat.
"""
import os, sys, tempfile
from pathlib import Path
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir())/"nb"))  # menghindari galat path terlalu panjang di Windows
from PIL import Image, ImageOps
import numpy as np


def utama(a):
    model = "isnet-general-use"
    if a[0] == "--model": model, a = a[1], a[2:]
    from rembg import new_session, remove
    o = Path(a[0]); o.mkdir(parents=True, exist_ok=True); ses = new_session(model)
    for f in map(Path, a[1:]):
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB"); im.thumbnail((2400, 2400)); z = remove(im, session=ses)
        al = np.asarray(z.getchannel("A")); kotak = Image.fromarray((al > 12).astype(np.uint8)*255).getbbox()
        if not kotak: print(f.name, "GAGAL: objek tidak terdeteksi, pilih foto lain"); continue
        tepi = [n for n, v in (("kiri", al[:, :3]), ("kanan", al[:, -3:]), ("atas", al[:3]), ("bawah", al[-3:])) if (v > 128).mean() > .02]
        z.crop(kotak).save(o/f"{f.stem}.png"); m = Image.new("RGB", z.size, (255, 0, 255)); m.paste(z, (0, 0), z); m.thumbnail((900, 900)); m.save(o/f"{f.stem}-cek.jpg", quality=85)
        print(f.name, "ok", z.crop(kotak).size, f"| objek terpotong di tepi {', '.join(tepi)}" if tepi else "")


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    utama(sys.argv[1:])
