"""Shared brand pieces for Pillow-drawn images: the site's fonts (static TTF cuts of the
self-hosted web fonts) and the glossy paw logo, rendered from masks in tools/brand/."""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageFont

BRAND = Path(__file__).resolve().parent / "brand"

CREAM = (255, 252, 247)
SAND = (246, 239, 226)
INK = (31, 42, 36)
MUTED = (91, 107, 98)
GREEN = (46, 107, 79)
GREEN_DARK = (35, 83, 61)
GREEN_SOFT = (227, 240, 232)
ACCENT = (242, 181, 68)
LINE = (232, 224, 208)


@lru_cache(maxsize=None)
def font(family, weight, size):
    """family: 'Bricolage' (headings), 'Inter' (body), 'Fredoka' (wordmark)."""
    return ImageFont.truetype(str(BRAND / f"{family}-{weight}.ttf"), size)


@lru_cache(maxsize=None)
def _mask(name):
    return Image.open(BRAND / f"paw-{name}-mask.png").convert("L")


def paw(size, color=GREEN, shine=(255, 255, 255), shine_alpha=0.9, rotate=0):
    """The logo paw as an RGBA image size x size, with its white highlights."""
    body = _mask("body").resize((size, size), Image.LANCZOS)
    hi = _mask("hi").resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), color + (0,))
    out.putalpha(body)
    if shine is not None:
        layer = Image.new("RGBA", (size, size), shine + (0,))
        layer.putalpha(hi.point(lambda v: int(v * shine_alpha)))
        out = Image.alpha_composite(out, layer)
    if rotate:
        out = out.rotate(rotate, resample=Image.BICUBIC)
    return out


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines
