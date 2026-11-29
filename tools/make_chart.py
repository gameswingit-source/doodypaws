"""Draw static/img/dog-poop-color-chart.png (1000x1500, Pinterest-friendly 2:3).

The wording matches the fact-checked guide; change it there first, then here.
Run: python tools/make_chart.py [out.png]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brand import (CREAM, GREEN, GREEN_DARK, INK, MUTED, ACCENT, font, paw)  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
S = 2  # supersample, then shrink for smooth edges
W, H = 1000 * S, 1500 * S

# (name, meaning, status, swatch)
ROWS = [
    ("Chocolate brown", "Normal, healthy digestion", "NORMAL", "brown"),
    ("Black or tarry", "Digested blood from higher in the gut", "CALL VET TODAY", "black"),
    ("Red streaks", "Fresh blood from the lower gut or rectum", "WATCH OR CALL", "streaks"),
    ("Raspberry jam", "Bloody diarrhea: serious gut bleeding", "GO NOW", "jam"),
    ("Yellow or orange", "Food, or a liver, gallbladder or bile issue", "WATCH", "yellow"),
    ("Green", "Usually grass; sometimes gallbladder", "WATCH", "green"),
    ("Grey and greasy", "Fat not being digested properly", "VET SOON", "grey"),
    ("White and chalky", "Often too much calcium from bones", "WATCH", "white"),
    ("Rice-like specks", "Tapeworm segments", "CALL VET", "specks"),
    ("Mucus coating", "An irritated or inflamed colon", "WATCH OR CALL", "mucus"),
]

# urgency scale: fg, bg
PILL = {
    "NORMAL": (GREEN, (222, 239, 228)),
    "WATCH": ((62, 84, 72), (236, 240, 234)),
    "WATCH OR CALL": ((140, 94, 10), (253, 238, 200)),
    "VET SOON": ((168, 76, 18), (253, 228, 208)),
    "CALL VET": ((168, 76, 18), (253, 228, 208)),
    "CALL VET TODAY": ((168, 76, 18), (253, 228, 208)),
    "GO NOW": ((255, 255, 255), (196, 57, 40)),
}

BROWN = (108, 72, 42)


def s(v):
    return int(round(v * S))


def swatch(d, cx, cy, r, kind):
    box = [cx - r, cy - r, cx + r, cy + r]
    base = {"brown": BROWN, "black": (33, 27, 24), "streaks": BROWN, "jam": (142, 27, 44),
            "yellow": (219, 165, 58), "green": (79, 125, 56), "grey": (156, 154, 146),
            "white": (238, 232, 216), "specks": (98, 64, 38), "mucus": (118, 80, 48)}[kind]
    d.ellipse(box, fill=base)
    if kind == "streaks":
        for (x1, y1, x2, y2) in [(-.55, -.2, .05, .1), (-.3, .3, .35, .42)]:
            d.line([cx + x1 * r, cy + y1 * r, cx + x2 * r, cy + y2 * r], fill=(205, 52, 52), width=s(5))
    elif kind == "jam":
        for (x, y, rr) in [(-.35, -.2, .26), (.25, -.3, .2), (.05, .3, .22)]:
            d.ellipse([cx + (x - rr) * r, cy + (y - rr) * r, cx + (x + rr) * r, cy + (y + rr) * r], fill=(214, 64, 74))
    elif kind == "grey":
        d.ellipse([cx - .45 * r, cy - .45 * r, cx + .25 * r, cy - .05 * r], fill=(214, 210, 196))
    elif kind == "white":
        d.ellipse(box, outline=(205, 198, 180), width=s(2))
    elif kind == "specks":
        for (x, y) in [(-.35, -.3), (.2, -.4), (-.1, .05), (.4, .05), (-.45, .3), (.15, .4)]:
            d.rounded_rectangle([cx + (x - .13) * r, cy + (y - .06) * r, cx + (x + .13) * r, cy + (y + .06) * r],
                                radius=s(3), fill=(246, 238, 220))
    elif kind == "mucus":
        d.ellipse([cx - .6 * r, cy - .45 * r, cx + .5 * r, cy + .2 * r], fill=(196, 178, 152))
    # soft top-left gloss, matching the logo's shine
    d.arc([cx - .72 * r, cy - .72 * r, cx + .72 * r, cy + .72 * r], 200, 250, fill=(255, 255, 255, 120), width=s(4))


def render():
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im, "RGBA")

    # header: green band with a warm glow and the glossy paw
    HEAD = s(300)
    d.rectangle([0, 0, W, HEAD], fill=GREEN)
    glow = Image.new("RGBA", (W, HEAD), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W - s(520), -s(260), W + s(260), s(320)], fill=ACCENT + (38,))
    glow = glow.filter(ImageFilter.GaussianBlur(s(90)))
    im.alpha_composite(glow, (0, 0))
    big = paw(s(230), color=GREEN_DARK, shine=(255, 255, 255), shine_alpha=.18, rotate=-12)
    im.alpha_composite(big, (W - s(275), s(36)))

    logo = paw(s(46), color=ACCENT, shine=(255, 255, 255), shine_alpha=.9)
    im.alpha_composite(logo, (s(60), s(42)))
    d.text((s(116), s(65)), "Doody Paws", font=font("Fredoka", 600, s(34)), fill=CREAM, anchor="lm")
    d.text((s(60), s(112)), "Dog Poop", font=font("Bricolage", 800, s(84)), fill=(255, 255, 255))
    d.text((s(60), s(190)), "Color Chart", font=font("Bricolage", 800, s(84)), fill=(255, 255, 255))

    # rows as cards
    top, left, right = s(324), s(36), W - s(36)
    rh, gap = s(94), s(8)
    name_f = font("Bricolage", 700, s(36))
    desc_f = font("Inter", 500, s(23))
    pill_f = font("Inter", 800, s(18))
    for i, (name, desc, status, kind) in enumerate(ROWS):
        y0 = top + i * (rh + gap)
        y1 = y0 + rh
        # card shadow + body
        sh = Image.new("RGBA", (right - left + s(40), rh + s(40)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([s(20), s(24), right - left + s(20), rh + s(20)], radius=s(22), fill=(31, 42, 36, 26))
        sh = sh.filter(ImageFilter.GaussianBlur(s(9)))
        im.alpha_composite(sh, (left - s(20), y0 - s(20)))
        d.rounded_rectangle([left, y0, right, y1], radius=s(22), fill=(255, 255, 255), outline=(236, 229, 214), width=s(1))
        cy = (y0 + y1) // 2
        swatch(d, left + s(62), cy, s(34), kind)
        d.text((left + s(122), cy - s(6)), name, font=name_f, fill=INK, anchor="ls")
        d.text((left + s(122), cy + s(30)), desc, font=desc_f, fill=MUTED, anchor="ls")
        fg, bg = PILL[status]
        tw = d.textlength(status, font=pill_f)
        px1 = right - s(26)
        px0 = px1 - tw - s(32)
        d.rounded_rectangle([px0, cy - s(19), px1, cy + s(19)], radius=s(19), fill=bg)
        d.text(((px0 + px1) / 2, cy + s(1)), status, font=pill_f, fill=fg, anchor="mm")

    # footer band
    FT = H - s(130)
    d.rectangle([0, FT, W, H], fill=GREEN)
    im.alpha_composite(paw(s(44), color=ACCENT, shine=(255, 255, 255)), (s(60), FT + s(26)))
    d.text((s(114), FT + s(50)), "doodypaws.com", font=font("Fredoka", 600, s(38)), fill=CREAM, anchor="lm")
    d.text((W - s(60), FT + s(50)), "A guide, not a diagnosis", font=font("Inter", 500, s(22)),
           fill=(214, 232, 221), anchor="rm")
    d.text((s(60), FT + s(98)), "Full guide: what each color means and when to call the vet",
           font=font("Inter", 500, s(22)), fill=(214, 232, 221), anchor="lm")

    return im.convert("RGB").resize((1000, 1500), Image.LANCZOS)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "static" / "img" / "dog-poop-color-chart.png"
    render().save(out, optimize=True)
    print("wrote", out)
