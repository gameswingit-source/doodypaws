"""Per-page social share images (1200x630) for guides and city pages.

build.py calls generate(items); each item is (slug, title, category). Files land in
static/img/og/<slug>.png and are only rewritten when the bytes change, so git stays quiet.
"""
import io
from pathlib import Path

import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand import CREAM, GREEN, INK, font, paw, wrap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "img" / "og"
CAT = {  # text colour, soft background (matches style.css)
    "Health": ((196, 71, 47), (253, 238, 233)),
    "Yard": ((46, 107, 79), (227, 240, 232)),
    "Puppies": ((122, 79, 160), (241, 234, 248)),
    "Gear": ((154, 106, 18), (253, 241, 214)),
    "Services": ((61, 90, 153), (230, 236, 248)),
}
S = 2  # supersample


def render(title, category):
    color, soft = CAT.get(category, CAT["Yard"])
    W, H = 1200 * S, 630 * S
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im)
    # soft category panel on the right with the big glossy paw
    d.rounded_rectangle([790 * S, -60 * S, 1260 * S, 556 * S], radius=64 * S, fill=soft)
    big = paw(360 * S, color=GREEN, rotate=-12)
    pad = 80 * S  # room for the blur to fade out
    a = Image.new("L", (big.width + 2 * pad, big.height + 2 * pad), 0)
    a.paste(big.split()[-1].point(lambda v: v * 50 // 255), (pad, pad))
    sh = Image.new("RGBA", a.size, (20, 40, 30, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(18 * S)))
    sh_box = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh_box.paste(sh, (830 * S - pad, 130 * S - pad))
    im.alpha_composite(sh_box)
    im.alpha_composite(big, (820 * S, 105 * S))
    # category pill
    pill = font("Inter", 800, 26 * S)
    label = category.upper()
    tw = d.textlength(label, font=pill)
    d.rounded_rectangle([72 * S, 66 * S, 72 * S + tw + 44 * S, 114 * S], radius=24 * S, fill=soft)
    d.text((94 * S, 90 * S), label, font=pill, fill=color, anchor="lm")
    # title, shrinking until it fits in 4 lines
    for size in (74, 66, 58, 52, 46):
        f = font("Bricolage", 800, size * S)
        lines = wrap(d, title, f, 680 * S)
        if len(lines) <= 4:
            break
    y = 150 * S
    for ln in lines[:4]:
        d.text((72 * S, y), ln, font=f, fill=INK)
        y += int(size * 1.14) * S
    # footer band with the logo lockup
    d.rectangle([0, 556 * S, W, H], fill=GREEN)
    im.alpha_composite(paw(44 * S, color=(242, 181, 68)), (70 * S, 571 * S))
    d.text((124 * S, 594 * S), "Doody Paws", font=font("Fredoka", 600, 32 * S), fill=CREAM, anchor="lm")
    d.text((1128 * S, 594 * S), "The scoop on poop.", font=font("Fredoka", 500, 28 * S), fill=(214, 232, 221), anchor="rm")
    im = im.convert("RGB").resize((1200, 630), Image.LANCZOS)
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
