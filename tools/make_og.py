"""Per-page social share images (1200x630) for guides and city pages.

build.py calls generate(items); each item is (slug, title, category). Files land in
static/img/og/<slug>.png and are only rewritten when the bytes change, so git stays quiet.
"""
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "img" / "og"
FONTS = Path("C:/Windows/Fonts")
CREAM, SAND, INK, MUTED = (255, 252, 247), (246, 239, 226), (31, 42, 36), (91, 107, 98)
GREEN = (46, 107, 79)
CAT = {  # text colour, soft background (matches style.css)
    "Health": ((196, 71, 47), (253, 238, 233)),
    "Yard": ((46, 107, 79), (227, 240, 232)),
    "Puppies": ((122, 79, 160), (241, 234, 248)),
    "Gear": ((154, 106, 18), (253, 241, 214)),
    "Services": ((61, 90, 153), (230, 236, 248)),
}


def font(name, size):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:
        return ImageFont.load_default()


def paw(d, x, y, s, fill):
    for cx, cy, rx, ry in [(18, 22, 6, 8), (30, 14, 6, 8), (44, 16, 6, 8), (53, 29, 5.5, 7.5)]:
        d.ellipse([x + (cx - rx) * s, y + (cy - ry) * s, x + (cx + rx) * s, y + (cy + ry) * s], fill=fill)
    d.ellipse([x + 16 * s, y + 30 * s, x + 50 * s, y + 56 * s], fill=fill)


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def render(title, category):
    color, soft = CAT.get(category, CAT["Yard"])
    im = Image.new("RGB", (1200, 630), CREAM)
    d = ImageDraw.Draw(im)
    # soft category panel on the right with a big tilted paw
    d.rounded_rectangle([790, -40, 1240, 560], radius=60, fill=soft)
    pw = Image.new("RGBA", (1260, 1260), (0, 0, 0, 0))  # draw at 3x, then shrink for smooth edges
    paw(ImageDraw.Draw(pw), 60, 30, 18.0, color + (235,))
    pw = pw.rotate(-14, resample=Image.BICUBIC, expand=False).resize((420, 420), Image.LANCZOS)
    im.paste(pw, (790, 90), pw)
    # category pill
    pill = font("segoeuib.ttf", 30)
    label = category.upper()
    tw = d.textlength(label, font=pill)
    d.rounded_rectangle([72, 64, 72 + tw + 44, 116], radius=26, fill=soft)
    d.text((94, 70), label, font=pill, fill=color)
    # title, shrinking until it fits in 4 lines
    for size in (76, 68, 60, 54, 48):
        f = font("seguibl.ttf", size)
        lines = wrap(d, title, f, 680)
        if len(lines) <= 4:
            break
    y = 150
    for ln in lines[:4]:
        d.text((72, y), ln, font=f, fill=INK)
        y += int(size * 1.18)
    # footer band
    d.rectangle([0, 560, 1200, 630], fill=GREEN)
    paw(d, 72, 572, 0.75, CREAM)
    d.text((128, 574), "doodypaws.com", font=font("segoeuib.ttf", 32), fill=CREAM)
    d.text((1128, 580), "The no-nonsense guide to dog poop", font=font("segoeui.ttf", 26), fill=(214, 232, 221), anchor="ra")
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def generate(items):
    OUT.mkdir(parents=True, exist_ok=True)
    changed = 0
    for slug, title, category in items:
        data = render(title, category)
        p = OUT / f"{slug}.png"
        if not p.exists() or p.read_bytes() != data:
            p.write_bytes(data)
            changed += 1
    return changed


if __name__ == "__main__":
    import sys
    Path(sys.argv[1] if len(sys.argv) > 1 else "og-test.png").write_bytes(
        render("Best Dog Poop Bags: Compostable vs. Biodegradable vs. Plastic", "Gear"))
