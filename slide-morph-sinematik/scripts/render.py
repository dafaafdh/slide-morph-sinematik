"""Merender slide menjadi gambar supaya bisa dilihat, langsung dengan lembar kontaknya.

  python render.py hasil.pptx render            semua slide
  python render.py hasil.pptx render 3,7,12     hanya slide itu
  python render.py hasil.pptx render video      gerak.mp4 untuk memeriksa transisi (hanya PowerPoint)

Windows: PowerPoint asli (pip install pywin32). Mac dan Linux: LibreOffice, dan transisinya tidak terlihat.
"""
import shutil, subprocess, sys, time
from pathlib import Path


def powerpoint(f, o, nomor, video):
    import win32com.client
    try: win32com.client.GetActiveObject("PowerPoint.Application"); sudah = True
    except Exception: sudah = False
    a = win32com.client.Dispatch("PowerPoint.Application"); d = a.Presentations.Open(str(f), True, False, False)
    try:
        for n in [] if video else nomor or range(1, d.Slides.Count+1): d.Slides.Item(n).Export(str(o/f"Slide{n}.png"), "PNG", 1280, 720)
        if video:
            d.CreateVideo(str(o/"gerak.mp4"), False, 2, 720, 30, 65)
            while d.CreateVideoStatus in (1, 2): time.sleep(.7)
            print("video selesai:" if d.CreateVideoStatus == 3 else "video GAGAL:", o/"gerak.mp4")
    finally:
        d.Close()
        if not sudah: a.Quit()


def libreoffice(f, o, nomor):
    p = shutil.which("soffice") or shutil.which("libreoffice") or next((x for x in ("/Applications/LibreOffice.app/Contents/MacOS/soffice", "C:/Program Files/LibreOffice/program/soffice.exe") if Path(x).exists()), None)
    if not p: sys.exit("TIDAK BISA RENDER: PowerPoint (dengan pip install pywin32) dan LibreOffice tidak ditemukan. Minta pengguna membuka file ini di PowerPoint lalu mengirim tangkapan layar, dan katakan bahwa tampilannya belum kamu periksa.")
    try: import fitz
    except ImportError: sys.exit("jalankan dulu: pip install pymupdf")
    subprocess.run([p, "--headless", "--convert-to", "pdf", "--outdir", str(o), str(f)], check=True, stdout=subprocess.DEVNULL)
    for i, h in enumerate(fitz.open(o/(f.stem+".pdf")), 1):
        if not nomor or i in nomor: h.get_pixmap(dpi=96).save(o/f"Slide{i}.png")
    print("catatan: dirender dengan LibreOffice, jadi huruf bisa berbeda dan transisi belum diperiksa")


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    f, o = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); x = (sys.argv+[""])[3]; video = x == "video"; nomor = [int(n) for n in x.split(",") if n.strip().isdigit()]
    if not f.exists(): sys.exit(f"berkas tidak ada: {f}")
    o.mkdir(parents=True, exist_ok=True)
    if not nomor and not video: [p.unlink() for p in o.glob("*") if p.is_file() and p.name.startswith(("Slide", "lembar-"))]  # hasil render lama
    try: import win32com.client; ada = True
    except ImportError: ada = False
    if ada:
        try: powerpoint(f, o, nomor, video)
        except Exception as e:
            if video: sys.exit(f"video gagal: {e}")
            print("PowerPoint tidak bisa dipakai:", str(e)[:120]); libreoffice(f, o, nomor)
    else: libreoffice(f, o, nomor)
    if not video:
        print("gambar slide:", o); subprocess.run([sys.executable, str(Path(__file__).with_name("lembar.py")), str(o)])
        print("LANGKAH BERIKUTNYA: buka dan lihat setiap lembar-*.jpg di atas.")
