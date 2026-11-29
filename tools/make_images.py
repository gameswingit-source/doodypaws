"""Generate static/og.png (default social share image) and static/logo-512.png. Needs Pillow."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand import ACCENT, CREAM, GREEN, GREEN_SOFT, INK, MUTED, font, paw  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S = 2


def soft_shadow(im, art, xy, alpha=50, blur=18):
    pad = blur * 4
    a = Image.new("L", (art.width + 2 * pad, art.height + 2 * pad), 0)
    a.paste(art.split()[-1].point(lambda v: v * alpha // 255), (pad, pad))
    sh = Image.new("RGBA", a.size, (20, 40, 30, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)))
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    layer.paste(sh, (xy[0] - pad, xy[1] - pad))
    im.alpha_composite(layer)


# default share image
W, H = 1200 * S, 630 * S
og = Image.new("RGBA", (W, H), CREAM + (255,))
d = ImageDraw.Draw(og)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([700 * S, -200 * S, 1400 * S, 520 * S], fill=ACCENT + (60,))
og.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90 * S)))
big = paw(380 * S, color=GREEN, rotate=-12)
soft_shadow(og, big, (790 * S, 110 * S), blur=18 * S)
og.alpha_composite(big, (780 * S, 85 * S))
d.text((80 * S, 150 * S), "Doody Paws", font=font("Fredoka", 700, 104 * S), fill=GREEN)
d.text((84 * S, 290 * S), "The scoop on poop.", font=font("Bricolage", 800, 58 * S), fill=INK)
d.text((84 * S, 380 * S), "Straight answers on dog health, yard cleanup,", font=font("Inter", 500, 30 * S), fill=MUTED)
d.text((84 * S, 424 * S), "potty training, gear and services.", font=font("Inter", 500, 30 * S), fill=MUTED)
d.rectangle([0, 556 * S, W, H], fill=GREEN)
og.alpha_composite(paw(44 * S, color=ACCENT), (70 * S, 571 * S))
d.text((124 * S, 594 * S), "doodypaws.com", font=font("Fredoka", 600, 32 * S), fill=CREAM, anchor="lm")
og.convert("RGB").resize((1200, 630), Image.LANCZOS).save(ROOT / "static" / "og.png", optimize=True)

# square logo for structured data: green paw on a cream tile
L = 512 * S
logo = Image.new("RGBA", (L, L), CREAM + (255,))
mark = paw(440 * S, color=GREEN)
logo.alpha_composite(mark, (36 * S, 36 * S))
logo.convert("RGB").resize((512, 512), Image.LANCZOS).save(ROOT / "static" / "logo-512.png", optimize=True)
print("ok")
