"""Removes the slash from the zeros in Atkinson Hyperlegible Next (allowed by the SIL OFL; no reserved name).

Run once on fresh font files: python tools/plain_zero.py static/fonts/atkinson-*.woff2
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib import instancer


def rebuild(font, name):
    """Outer contour as drawn, plus one open counter that fills the old pair's bounds."""
    g = font["glyf"][name]
    pts, ends = list(g.coordinates), g.endPtsOfContours
    outer, rest = pts[:ends[0] + 1], pts[ends[0] + 1:]
    ox, oy = [p[0] for p in outer], [p[1] for p in outer]
    rx, ry = [p[0] for p in rest], [p[1] for p in rest]
    m = lambda v, a, b, c, d: c + (v - a) * (d - c) / (b - a)
    inner = [(round(m(x, min(ox), max(ox), min(rx), max(rx))), round(m(y, min(oy), max(oy), min(ry), max(ry)))) for x, y in outer]
    flags = list(g.flags[:ends[0] + 1])
    # reverse direction, keeping the start point
    inner, iflags = [inner[0]] + inner[:0:-1], [flags[0]] + flags[:0:-1]
    return outer + inner, flags + iflags, len(outer)


for path in sys.argv[1:]:
    f = TTFont(path)
    ax = next(a for a in f["fvar"].axes if a.axisTag == "wght")
    lo, hi = (instancer.instantiateVariableFont(TTFont(path), {"wght": v}) for v in (ax.minValue, ax.maxValue))
    for name in ("zero", "zero.tf"):
        if f["glyf"][name].numberOfContours != 3:
            continue
        base, flags, n = rebuild(f, name)
        new = Glyph()
        new.numberOfContours, new.endPtsOfContours = 2, [n - 1, 2 * n - 1]
        new.coordinates, new.flags = GlyphCoordinates(base), bytearray(x & 1 for x in flags)
        from fontTools.ttLib.tables import ttProgram
        new.program = ttProgram.Program(); new.program.fromBytecode(b"")
        adv = f["hmtx"][name][0]
        tv = []
        for inst, region in ((lo, (-1, -1, 0)), (hi, (0, 1, 1))):
            if (region[1] < 0 and ax.minValue == ax.defaultValue) or (region[1] > 0 and ax.maxValue == ax.defaultValue):
                continue
            c, _, _ = rebuild(inst, name)
            d = [(a[0] - b[0], a[1] - b[1]) for a, b in zip(c, base)]
            tv.append(TupleVariation({"wght": region}, d + [(0, 0), (inst["hmtx"][name][0] - adv, 0), (0, 0), (0, 0)]))
        new.recalcBounds(f["glyf"])
        f["glyf"][name] = new
        f["gvar"].variations[name] = tv
    f.flavor = "woff2"
    f.save(path)
    print("plain zero:", path)
