"""Lembar kontak dari hasil render:  python lembar.py <folder render> [per_lembar=6] -> lembar-1.jpg, lembar-2.jpg, ..."""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw
r = Path(sys.argv[1]); per = int(sys.argv[2]) if len(sys.argv) > 2 else 6
F = sorted((f for f in r.iterdir() if re.fullmatch(r"slide-?\d+\.(png|jpg)", f.name.lower())), key=lambda f: int(re.search(r"\d+", f.stem)[0]))
for i in range(0, len(F), per):
    G = F[i:i+per]; L = Image.new("RGB", (2*960+8, (len(G)+1)//2*548), "white")
    for k, f in enumerate(G):
        x, y = k % 2*968, k//2*548; L.paste(Image.open(f).convert("RGB").resize((960, 540)), (x, y)); d = ImageDraw.Draw(L); d.rectangle((x, y, x+34, y+16), fill="black"); d.text((x+4, y+2), re.search(r"\d+", f.stem)[0], fill="white")
    o = r/f"lembar-{i//per+1}.jpg"; L.save(o, quality=88); print(o)
