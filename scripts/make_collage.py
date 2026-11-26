"""Build a 5x4 collage of the Jazzwise top 20 covers (rank 1-20).

Usage:  python3 scripts/make_collage.py [output.jpg]
Default output: assets/collage_top20.jpg   (requires Pillow)
"""
import json, os, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "collage_top20.jpg")
src = open(os.path.join(ROOT, "data", "albums.js"), encoding="utf-8").read()
albums = json.loads(src[src.index("["): src.rindex("]") + 1])
files = [os.path.join(ROOT, a["img"]) for a in sorted((a for a in albums if a.get("rank")), key=lambda a: a["rank"])]

cols, rows, tile, gap = 5, 4, 400, 8
W, H = cols*tile + (cols+1)*gap, rows*tile + (rows+1)*gap
canvas = Image.new("RGB", (W, H), "white")
for i, f in enumerate(files[:cols*rows]):
    im = Image.open(f).convert("RGB")
    ar = im.width / im.height
    if max(ar, 1/ar) > 1.25:  # very wide/tall: letterbox instead of cropping
        im = ImageOps.pad(im, (tile, tile), Image.LANCZOS, color=(20, 20, 20))
    else:
        im = ImageOps.fit(im, (tile, tile), Image.LANCZOS, centering=(0.5, 0.5))
    r, c = divmod(i, cols)
    canvas.paste(im, (gap + c*(tile+gap), gap + r*(tile+gap)))
canvas.save(out, quality=92)
print(len(files), canvas.size)
