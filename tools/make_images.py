"""Generate static/og.png (social share image) and static/logo-512.png. Run once; needs Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
GREEN, CREAM, ACCENT, INK = (46, 107, 79), (255, 252, 247), (242, 181, 68), (31, 42, 36)
FONTS = Path("C:/Windows/Fonts")


def paw(draw, x, y, s, fill):
    """Draw the paw mark (64-unit design) at x,y scaled by s."""
    for cx, cy, rx, ry in [(18, 22, 6, 8), (30, 14, 6, 8), (44, 16, 6, 8), (53, 29, 5.5, 7.5)]:
        draw.ellipse([x + (cx - rx) * s, y + (cy - ry) * s, x + (cx + rx) * s, y + (cy + ry) * s], fill=fill)
    draw.ellipse([x + 16 * s, y + 30 * s, x + 50 * s, y + 56 * s], fill=fill)


def font(name, size):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:
        return ImageFont.load_default()


og = Image.new("RGB", (1200, 630), CREAM)
d = ImageDraw.Draw(og)
d.rectangle([0, 560, 1200, 630], fill=GREEN)
paw(d, 820, 120, 5.2, GREEN)
d.text((80, 150), "Doody Paws", font=font("seguibl.ttf", 96), fill=INK)
d.text((84, 280), "The no-nonsense guide", font=font("segoeuib.ttf", 52), fill=GREEN)
d.text((84, 344), "to dog poop.", font=font("segoeuib.ttf", 52), fill=GREEN)
d.text((84, 440), "Health signs  ·  Yard cleanup  ·  Gear  ·  Services", font=font("segoeui.ttf", 32), fill=(91, 107, 98))
d.text((80, 578), "doodypaws.com", font=font("segoeuib.ttf", 32), fill=CREAM)
og.save(ROOT / "static" / "og.png", optimize=True)

logo = Image.new("RGB", (512, 512), GREEN)
d = ImageDraw.Draw(logo)
paw(d, 64, 56, 6.0, CREAM)
logo.save(ROOT / "static" / "logo-512.png", optimize=True)
print("ok")
