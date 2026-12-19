"""Build Android launcher icons from assets/icon-master.jpg."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "icon-master.jpg"
RES = ROOT / "android-icon" / "res"

# --- 1. Master: crop the dark frame away so the art is full-bleed ---
im = Image.open(SRC).convert("RGBA")
gray = im.convert("L")
mask = gray.point(lambda v: 255 if v > 45 else 0)
bbox = mask.getbbox()  # (left, top, right, bottom) of the rounded artwork
l, t, r, b = bbox
side = min(r - l, b - t)
cx, cy = (l + r) / 2, (t + b) / 2
inset = 16  # grow inward until the crop square has no black rounded corners
while inset < side // 2:
    h = side / 2 - inset
    crop = im.crop((int(cx - h), int(cy - h), int(cx + h), int(cy + h))).convert("RGB")
    w = crop.size[0]
    corners = [crop.getpixel(p) for p in [(0, 0), (w - 1, 0), (0, w - 1), (w - 1, w - 1)]]
    if all(sum(c) / 3 > 70 for c in corners):
        break
    inset += 2
half = side / 2 - inset
crop = im.crop((int(cx - half), int(cy - half), int(cx + half), int(cy + half)))
master = crop.resize((1024, 1024), Image.LANCZOS).convert("RGB")
master.save(ROOT / "assets" / "icon-1024.png")

# --- 2. Android mipmaps ---
DENS = {"mdpi": (48, 108), "hdpi": (72, 162), "xhdpi": (96, 216),
        "xxhdpi": (144, 324), "xxxhdpi": (192, 432)}

def round_icon(size):
    ic = master.resize((size, size), Image.LANCZOS).convert("RGBA")
    ss = size * 4
    m = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(m).ellipse((0, 0, ss - 1, ss - 1), fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    ic.putalpha(m)
    return ic

def adaptive_foreground(size):
    """108dp canvas: full art fills the visible 72dp window, edges extended behind."""
    vis = round(size * 72 / 108)
    bg = master.resize((size, size), Image.LANCZOS).filter(ImageFilter.GaussianBlur(size * 0.03))
    fg = bg.convert("RGBA")
    art = master.resize((vis, vis), Image.LANCZOS).convert("RGBA")
    off = (size - vis) // 2
    fg.paste(art, (off, off))
    return fg

for d, (legacy, fg_size) in DENS.items():
    out = RES / f"mipmap-{d}"
    out.mkdir(parents=True, exist_ok=True)
    master.resize((legacy, legacy), Image.LANCZOS).save(out / "ic_launcher.png")
    round_icon(legacy).save(out / "ic_launcher_round.png")
    adaptive_foreground(fg_size).save(out / "ic_launcher_foreground.png")

# Dark background colour for the adaptive icon (behind the foreground).
vals = RES / "values"
vals.mkdir(parents=True, exist_ok=True)
(vals / "ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<resources>\n    <color name="ic_launcher_background">#10151C</color>\n</resources>\n',
    encoding="utf-8",
)
print("done")
