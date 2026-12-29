"""Cari dan unduh foto berlisensi bebas lewat Openverse dan Wikimedia Commons (tanpa kunci API), lengkap dengan catatan kredit.

  python cari_foto.py cari hasil_cari "sawah=rice field aerial" "pagi=farm sunrise"
      -> lembar kontak bernomor hasil_cari/<nama>.jpg untuk dilihat, dan daftar <nama>.json
  python cari_foto.py ambil hasil_cari aset/latar sawah=3 pagi=0
      -> mengunduh pilihan nomor 3 dan 0, menambah baris di aset/KREDIT.md
         (awan=sawah:7 berarti nomor 7 dari pencarian "sawah", disimpan sebagai awan.jpg)

Kata kunci bahasa Inggris memberi hasil jauh lebih banyak. Unduh hanya setelah pengguna mengizinkan.
"""
import io, json, re, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = 200_000_000
KUNCI = threading.Lock()
UA = {"User-Agent": "slide-asset-search/1.0"}


def ambil(u, waktu=30, coba=2):
    for k in range(coba):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=waktu).read()
        except urllib.error.HTTPError as e:
            galat = e
            if e.code == 429: break  # jatah habis: mengulang tidak menolong
            time.sleep(2.5*(k+1))
        except Exception as e: galat = e; time.sleep(2.5*(k+1))
    if coba > 1: print("gagal", u[:90], galat)
    return None


def api(u):
    """Panggilan API satu per satu dengan jeda, supaya tidak ditolak karena terlalu sering."""
    with KUNCI: time.sleep(1.1); return ambil(u, coba=3)


def openverse(q):
    b = api("https://api.openverse.org/v1/images/?"+urllib.parse.urlencode(dict(q=q, license="cc0,pdm,by,by-sa", page_size=20)))
    return [dict(judul=(r.get("title") or "")[:90], oleh=(r.get("creator") or "tidak disebut")[:80], lisensi=f"{r['license'].upper()} {r.get('license_version') or ''}".strip(), url=r["url"], halaman=r.get("foreign_landing_url"), w=r.get("width") or 0, h=r.get("height") or 1, mini=r.get("thumbnail")) for r in (json.loads(b).get("results") or [] if b else [])]


def commons(q):
    u = "https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrsearch=q+" filetype:bitmap filew:>1900", gsrnamespace=6, gsrlimit=20, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=330))
    for k in range(4):  # layanan pencariannya sering menjawab "too busy" sesaat
        b = json.loads(api(u) or "{}")
        if "error" not in b: break
        time.sleep(3+3*k)
    else: print(f"Commons sedang sibuk untuk '{q}', coba lagi beberapa menit lagi")
    o = []
    for v in sorted(b.get("query", {}).get("pages", {}).values(), key=lambda v: v.get("index", 0)):
        i = v["imageinfo"][0]; m = i.get("extmetadata", {}); g = lambda k: re.sub("<[^>]+>", "", m.get(k, {}).get("value", "")).strip()
        o.append(dict(judul=v["title"][5:95], oleh=(g("Artist") or "tidak disebut").replace("\n", " ")[:80], lisensi=g("LicenseShortName"), url=i["url"], halaman=i["descriptionurl"], w=i["width"], h=i["height"], mini=i.get("thumburl")))
    return o


def satu(folder, p):
    nama, q = p.split("=", 1); R, ada = [], set()
    H = commons(q)
    if len(H) < 8: H += openverse(q)  # Openverse tanpa akun hanya memberi 10 pencarian per hari, jadi dipakai sebagai cadangan
    for r in H:
        if r["w"] >= 1800 and r["url"] not in ada and not re.search(r"\b(NC|ND)\b", r["lisensi"]): ada.add(r["url"]); R.append(r)
    R = R[:25]
    with ThreadPoolExecutor(5) as e: M = list(e.map(lambda r: ambil(r["mini"], 12, 1) if r["mini"] else None, R))
    S = Image.new("RGB", (5*300, 215*max(1, (len(R)+4)//5)), "white"); d = ImageDraw.Draw(S)
    for i, (r, m) in enumerate(zip(R, M)):
        x, y = i % 5*300, i//5*215; d.text((x+4, y+2), f"{i}  {r['w']}x{r['h']}  {r['lisensi']}", fill="red")
        try: im = Image.open(io.BytesIO(m)).convert("RGB"); im.thumbnail((294, 193)); S.paste(im, (x+3, y+17))
        except Exception: d.text((x+4, y+90), r["judul"][:44], fill="black")
    S.save(folder/f"{nama}.jpg", quality=85); (folder/f"{nama}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8"); return f"{nama}: {len(R)} foto -> {folder/nama}.jpg"


def cari(folder, pasangan):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as e:
        for t in e.map(lambda p: satu(folder, p), pasangan): print(t, flush=True)


def unduh(folder, tujuan, pilihan):
    tujuan = Path(tujuan); tujuan.mkdir(parents=True, exist_ok=True); kredit = tujuan.parent/"KREDIT.md"
    if not kredit.exists(): kredit.write_text("# Kredit aset\n\nLisensi BY dan BY-SA wajib dikreditkan di slide atau lampiran.\n\n| Berkas | Pembuat | Lisensi | Sumber |\n|---|---|---|---|\n", encoding="utf-8")
    for p in pilihan:
        nama, n = p.split("="); dari, _, n = n.rpartition(":"); r = json.loads((Path(folder)/f"{dari or nama}.json").read_text(encoding="utf-8"))[int(n)]; b = ambil(r["url"], 90)
        if not b: continue
        try: im = Image.open(io.BytesIO(b)); im.load()
        except Exception as e: print(nama, "bukan gambar yang sah:", e); continue
        im.thumbnail((4000, 4000)); im.convert("RGB").save(tujuan/f"{nama}.jpg", quality=92)
        with kredit.open("a", encoding="utf-8") as f: f.write(f"| {tujuan.name}/{nama} | {r['oleh']} | {r['lisensi']} | {r['halaman']} |\n")
        print(nama, im.size, r["lisensi"], r["oleh"])


if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    if sys.argv[1] == "cari": cari(sys.argv[2], sys.argv[3:])
    else: unduh(sys.argv[2], sys.argv[3], sys.argv[4:])
