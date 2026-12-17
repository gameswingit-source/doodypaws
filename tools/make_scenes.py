"""Draws the site's own scene artwork (static/img/scene/*.svg): hero, category spots, footer lawn, 404.

Same flat colours and ink outline as the product drawings in make_product_art.py.
Run: python tools/make_scenes.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "static" / "img" / "scene"
G, GD, GL, GS, A, AS, W, INK = "#2e6b4f", "#23533d", "#7fb069", "#e3f0e8", "#f2b544", "#fdf1d6", "#ffffff", "#1f2a24"
TAN, BR, POO, POOD = "#dfa567", "#8a5a34", "#7a5232", "#5d3d24"
S = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'
S3 = S.replace('"4"', '"3"')


def at(x, y, s, body, extra=""):
    return f'<g transform="translate({x} {y}) scale({s}){extra}">{body}</g>'


def poop(c=POO, hi="#a87a52"):
    """Soft-serve pile, about 80 wide, standing on y=0."""
    return (f'<path d="M-36 0 C-48 -2 -46 -22 -30 -22 C-38 -36 -22 -42 -14 -40 C-20 -54 0 -54 4 -66 '
            f'C14 -60 18 -48 12 -40 C26 -42 34 -32 28 -22 C46 -22 48 -2 36 0 Z" fill="{c}" {S}/>'
            f'<path d="M-26 -11 C-16 -7 2 -7 12 -11 M-15 -30 C-8 -27 2 -27 9 -31" fill="none" stroke="{hi}" '
            'stroke-width="4" stroke-linecap="round"/>')


def flies():
    f = lambda x, y: (f'<g transform="translate({x} {y})"><ellipse cx="-3" cy="-3" rx="4" ry="2.4" fill="{W}" stroke="{INK}" '
                      f'stroke-width="1.5" transform="rotate(30)"/><circle r="3" fill="{INK}"/></g>')
    return (f(-34, -66) + f(30, -78) + f'<path d="M-34 -66 C-50 -72 -50 -88 -36 -90 M30 -78 C46 -82 50 -96 38 -104" '
            f'fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="1 6" stroke-linecap="round"/>')


def dog_head():
    """Front view, centred on 0,0, about 130 wide."""
    return (f'<path d="M-46 -34 C-76 -44 -84 -4 -68 26 C-60 38 -48 30 -44 14 Z" fill="{BR}" {S}/>'
            f'<path d="M46 -34 C76 -44 84 -4 68 26 C60 38 48 30 44 14 Z" fill="{BR}" {S}/>'
            f'<path d="M0 -54 C34 -54 50 -32 50 -4 C50 30 28 50 0 50 C-28 50 -50 30 -50 -4 C-50 -32 -34 -54 0 -54 Z" fill="{TAN}" {S}/>'
            f'<path d="M6 -52 C34 -52 48 -32 48 -6 C40 10 20 8 14 -8 C8 -22 2 -36 6 -52 Z" fill="{BR}"/>'
            f'<path d="M0 -54 C34 -54 50 -32 50 -4 C50 30 28 50 0 50 C-28 50 -50 30 -50 -4 C-50 -32 -34 -54 0 -54 Z" fill="none" {S}/>'
            f'<path d="M-10 34 C-10 58 12 58 12 34 Z" fill="#e8806f" {S3}/>'
            f'<ellipse cx="0" cy="22" rx="27" ry="20" fill="{W}" {S3}/>'
            f'<path d="M-11 11 C-11 4 11 4 11 11 C11 18 4 22 0 22 C-4 22 -11 18 -11 11 Z" fill="{INK}"/>'
            f'<path d="M0 22 V30 M0 30 C-5 36 -12 35 -14 31 M0 30 C5 36 12 35 14 31" fill="none" {S3}/>'
            f'<circle cx="-21" cy="-8" r="6.5" fill="{INK}"/><circle cx="23" cy="-8" r="6.5" fill="{INK}"/>'
            f'<circle cx="-19" cy="-10.500" r="2.200" fill="{W}"/><circle cx="25" cy="-10.500" r="2.200" fill="{W}"/>'
            f'<path d="M-30 -24 C-26 -29 -18 -29 -15 -25 M16 -27 C20 -31 28 -30 31 -25" fill="none" {S3}/>')


def dog():
    """Sitting dog, front view, feet on y=0, about 230 tall."""
    return (f'<path d="M58 -22 C92 -24 98 -58 84 -74" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M58 -22 C92 -24 98 -58 84 -74" fill="none" stroke="{TAN}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-34 -112 C-60 -70 -72 -30 -62 -4 H62 C72 -30 60 -70 34 -112 Z" fill="{TAN}" {S}/>'
            f'<path d="M-18 -104 C-26 -70 -20 -44 0 -40 C20 -44 26 -70 18 -104 Z" fill="{W}"/>'
            f'<ellipse cx="-46" cy="-10" rx="24" ry="13" fill="{TAN}" {S}/><ellipse cx="46" cy="-10" rx="24" ry="13" fill="{TAN}" {S}/>'
            f'<path d="M-26 -62 C-28 -36 -28 -18 -28 -6 H-4 V-52 M26 -62 C28 -36 28 -18 28 -6 H4 V-52" fill="{TAN}" {S}/>'
            f'<path d="M-30 -2 C-32 -14 -2 -14 -3 -2 Z M30 -2 C32 -14 2 -14 3 -2 Z" fill="{W}" {S}/>'
            f'<path d="M-36 -112 C-18 -98 18 -98 36 -112" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
            f'<path d="M-36 -112 C-18 -98 18 -98 36 -112" fill="none" stroke="{G}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-92" r="9" fill="{A}" {S3}/>' + at(0, -154, 1, dog_head(), " rotate(-5)"))


def tuft(x, y, s=1, c=GD):
    return at(x, y, s, f'<path d="M-10 0 C-10 -8 -14 -14 -18 -17 M-3 0 C-3 -12 -4 -20 -6 -25 M4 0 C4 -10 8 -18 12 -21 M11 0 C12 -6 16 -10 21 -11" '
              f'fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')


def flower(x, y, c=W):
    p = "".join(f'<circle cx="{dx}" cy="{dy}" r="4" fill="{c}"/>' for dx, dy in ((0, -5), (5, 0), (0, 5), (-5, 0)))
    return f'<g transform="translate({x} {y})"><path d="M0 4 V16" stroke="{GD}" stroke-width="3"/>{p}<circle r="3" fill="{A}"/></g>'


def scooper():
    return (f'<path d="M0 -170 V-34" fill="none" {S.replace(chr(34)+"4"+chr(34), chr(34)+"8"+chr(34))}/>'
            f'<rect x="-9" y="-182" width="18" height="44" rx="8" fill="{A}" {S}/>'
            f'<path d="M-30 -40 H30 L24 -4 C10 2 -10 2 -24 -4 Z" fill="{G}" {S}/><path d="M-18 -26 H18" stroke="{GS}" stroke-width="4" stroke-linecap="round"/>')


def sign():
    t = ('font-family="Fredoka Variable, Fredoka, Arial Rounded MT Bold, system-ui, sans-serif" font-weight="600" text-anchor="middle"')
    return (f'<path d="M-52 -60 V0 M52 -60 V0" {S.replace(chr(34)+"4"+chr(34), chr(34)+"11"+chr(34))}/><path d="M-52 -60 V-2 M52 -60 V-2" stroke="#c99a62" stroke-width="5"/>'
            f'<rect x="-92" y="-184" width="184" height="126" rx="14" fill="{W}" {S}/>'
            f'<rect x="-82" y="-174" width="164" height="106" rx="8" fill="{G}"/>'
            f'<g fill="{A}" transform="translate(0 -146) scale(1.15)"><ellipse cy="6" rx="9" ry="7.5"/><circle cx="-10" cy="-6" r="3.8"/><circle cx="-3.5" cy="-11" r="3.8"/><circle cx="3.5" cy="-11" r="3.8"/><circle cx="10" cy="-6" r="3.8"/></g>'
            f'<text {t} y="-108" font-size="25" fill="{W}">The scoop</text><text {t} y="-82" font-size="25" fill="{W}">on poop.</text>')


def fence(x0, x1, y):
    out = f'<path d="M{x0} {y-46} H{x1} M{x0} {y-20} H{x1}" stroke="{INK}" stroke-width="13"/><path d="M{x0} {y-46} H{x1} M{x0} {y-20} H{x1}" stroke="{W}" stroke-width="6"/>'
    x = x0 + 8
    while x + 20 <= x1:
        out += f'<path d="M{x} {y} V{y-60} L{x+10} {y-72} L{x+20} {y-60} V{y} Z" fill="{W}" {S3}/>'
        x += 36
    return out


def cloud(x, y, s):
    return at(x, y, s, f'<path d="M-40 0 C-60 0 -60 -24 -40 -25 C-38 -46 -8 -50 0 -32 C14 -42 34 -32 30 -18 C48 -18 48 0 32 0 Z" fill="{W}"/>')


def svg(w, h, body, label=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>\n'


def hero():
    b = (f'<circle cx="318" cy="150" r="42" fill="{A}"/>' + cloud(120, 150, 1.1) + cloud(566, 130, .9)
         + f'<path d="M0 352 C110 272 240 300 330 290 C440 270 540 268 640 352 V470 H0 Z" fill="#a9cf95"/>'
         + fence(34, 606, 350)
         + f'<path d="M-3 352 C160 330 420 330 643 352 V470 H-3 Z" fill="{GL}"/>'
         + at(196, 420, 1.2, sign()) + at(440, 424, 1.14, dog()) + at(332, 440, .74, poop() + flies())
         + at(580, 434, 1.05, scooper(), " rotate(9)")
         + "".join(tuft(*t) for t in ((40, 452, .9), (112, 428, .8), (276, 446, .8), (520, 456, .9), (610, 420, .7), (74, 392, .6), (312, 384, .6)))
         + flower(64, 408) + flower(252, 396, AS) + flower(386, 450) + flower(546, 400, AS))
    return svg(640, 470, b, "A dog sitting on a lawn beside a yard sign that says The scoop on poop")


def spot(body, bg):
    return svg(120, 100, f'<path d="M14 84 C0 52 18 16 54 14 C90 8 116 34 110 66 C108 78 102 84 98 84 Z" fill="{bg}"/>{body}')


def spots():
    lens = (f'<path d="M78 66 L94 84" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path d="M78 66 L94 84" stroke="{A}" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="58" cy="45" r="30" fill="{W}" {S}/>' + at(57, 60, .5, poop()) + f'<path d="M38 36 C41 29 46 26 51 25" fill="none" stroke="#b9c9bf" stroke-width="3.5" stroke-linecap="round"/>')
    yard = (f'<path d="M12 84 C34 74 88 74 108 84 Z" fill="{GL}" {S3}/>' + at(72, 84, .42, scooper(), " rotate(14)") + at(42, 82, .5, poop()) + tuft(24, 82, .55) + tuft(98, 83, .5))
    pup = at(60, 50, .66, dog_head())
    gear = (f'<path d="M78 40 C98 36 94 62 108 60 L109 78 C92 80 96 58 78 64 Z" fill="{GS}" {S3}/><rect x="30" y="30" width="50" height="52" rx="9" fill="{G}" {S3}/>'
            f'<ellipse cx="55" cy="31" rx="25" ry="8.500" fill="{GD}" {S3}/><ellipse cx="55" cy="31" rx="8" ry="3" fill="{AS}"/>'
            f'<g fill="{W}" transform="translate(55 62) scale(.95)"><ellipse cy="6" rx="9" ry="7.5"/><circle cx="-10" cy="-6" r="3.8"/><circle cx="-3.5" cy="-11" r="3.8"/><circle cx="3.5" cy="-11" r="3.8"/><circle cx="10" cy="-6" r="3.8"/></g>')
    truck = (f'<path d="M16 34 H70 V74 H16 Z" fill="{G}" {S3}/><path d="M70 46 H90 L104 60 V74 H70 Z" fill="{A}" {S3}/><path d="M78 52 H87 L95 60 H78 Z" fill="{W}" {S3}/>'
             f'<circle cx="34" cy="76" r="9" fill="{INK}"/><circle cx="34" cy="76" r="3.500" fill="{W}"/><circle cx="86" cy="76" r="9" fill="{INK}"/><circle cx="86" cy="76" r="3.500" fill="{W}"/>'
             f'<g fill="{W}" transform="translate(43 55) scale(.95)"><ellipse cy="6" rx="9" ry="7.5"/><circle cx="-10" cy="-6" r="3.8"/><circle cx="-3.5" cy="-11" r="3.8"/><circle cx="3.5" cy="-11" r="3.8"/><circle cx="10" cy="-6" r="3.8"/></g>')
    return {"spot-health": spot(lens, "#f9d9cf"), "spot-yard": spot(yard, "#d3e8da"), "spot-puppies": spot(pup, "#e2d5f0"),
            "spot-gear": spot(gear, "#fbe3ab"), "spot-services": spot(truck, "#d3dff5")}


def drawings():
    """Extra 200x200 drawings that sit with the product art (guide cards and headers)."""
    sc = spots()
    inner = {k: v.split("/>", 1)[1].rsplit("</svg>", 1)[0] for k, v in sc.items()}
    wrap = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img">{at(4, 22, 1.6, b)}</svg>\n'
    full = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img">{b}</svg>\n'
    pawp = lambda x, y, s, c: at(x, y, s, f'<g fill="{c}"><ellipse cy="6" rx="9" ry="7.5"/><circle cx="-10" cy="-6" r="3.8"/><circle cx="-3.5" cy="-11" r="3.8"/><circle cx="3.5" cy="-11" r="3.8"/><circle cx="10" cy="-6" r="3.8"/></g>')
    bone = lambda x, y, s, r: at(x, y, s, f'<path d="M-26 -8 C-30 -24 -50 -18 -44 -4 C-56 2 -46 22 -30 12 H30 C46 22 56 2 44 -4 C50 -18 30 -24 26 -8 Z" fill="{AS}" {S}/>', f" rotate({r})")
    flake = lambda x, y, s: at(x, y, s, f'<path d="M0 -12 V12 M-10 -6 L10 6 M-10 6 L10 -6" stroke="#8fb9cc" stroke-width="4" stroke-linecap="round"/>')
    germ = (f'<path d="M100 34 V56 M100 146 V168 M34 100 H56 M146 100 H168 M54 54 L70 70 M130 130 L146 146 M146 54 L130 70 M70 130 L54 146" {S.replace(chr(34)+"4"+chr(34), chr(34)+"7"+chr(34))}/>'
            f'<circle cx="100" cy="100" r="50" fill="#8fbf6a" {S}/><circle cx="82" cy="92" r="7" fill="{INK}"/><circle cx="116" cy="92" r="7" fill="{INK}"/>'
            f'<path d="M70 78 L88 84 M130 78 L112 84 M82 122 C92 112 108 112 118 122" fill="none" {S}/><circle cx="128" cy="116" r="6" fill="{G}"/><circle cx="98" cy="66" r="5" fill="{G}"/>')
    extra = {
        "dog-door": full(f'<path d="M48 26 H152 V174 H48 Z" fill="{G}" {S}/><path d="M62 40 H92 V76 H62 Z M108 40 H138 V76 H108 Z" fill="{GD}" {S3}/><circle cx="140" cy="94" r="5" fill="{A}" {S3}/>'
                         f'<path d="M66 106 C66 92 134 92 134 106 V174 H66 Z" fill="{GS}" {S}/><g transform="translate(100 138) scale(.5)">{dog_head()}</g><path d="M36 174 H164" {S}/>'),
        "law-sign": full(f'<path d="M100 120 V176" {S.replace(chr(34)+"4"+chr(34), chr(34)+"11"+chr(34))}/><circle cx="100" cy="80" r="56" fill="{W}" {S}/><circle cx="100" cy="80" r="46" fill="none" stroke="#c4472f" stroke-width="10"/>'
                         + at(100, 104, .72, poop()) + '<path d="M68 48 L132 112" stroke="#c4472f" stroke-width="10"/>' + tuft(76, 178, .7) + tuft(126, 178, .7)),
        "germ": full(germ),
        "puddle": full(f'<path d="M20 160 C14 142 50 138 70 142 C100 132 128 140 146 142 C184 142 186 162 160 168 C130 178 40 178 20 160 Z" fill="#f3d58c" {S}/>' + at(96, 156, .62, dog())),
        "snow": full(f'<path d="M14 172 C30 136 70 146 92 150 C120 134 168 140 186 172 Z" fill="#eaf5f9" {S}/>' + at(126, 152, .68, scooper(), " rotate(10)") + at(66, 156, .66, poop()) + flake(40, 54, 1) + flake(84, 34, .8) + flake(164, 44, .9) + flake(30, 100, .6)),
        "price-tag": full(f'<path d="M34 92 L92 34 H158 V100 L100 160 C94 166 88 166 82 160 L34 112 C28 106 28 98 34 92 Z" fill="{A}" {S}/><circle cx="136" cy="58" r="9" fill="{W}" {S}/>' + pawp(92, 106, 2.1, GD)),
        "treats": full(f'<path d="M50 62 H150 L142 168 H58 Z" fill="{G}" {S}/><path d="M46 46 H154 V68 H46 Z" fill="{GD}" {S}/><rect x="66" y="92" width="68" height="50" rx="8" fill="{W}" {S}/>' + bone(100, 117, .52, -12) + bone(46, 162, .56, 18) + bone(156, 168, .5, -20)),
        "dog": full(at(98, 182, .72, dog())),
        "comb": full(f'<path d="{" ".join(f"M{x} 100 V152" for x in range(48, 157, 12))}" {S3}/><path d="M36 62 H164 C170 62 172 66 172 72 V92 C172 98 170 102 164 102 H36 C30 102 28 98 28 92 V72 C28 66 30 62 36 62 Z" fill="{G}" {S}/><path d="M48 76 H152" stroke="{GS}" stroke-width="5" stroke-linecap="round"/>'),
        "cup": full(f'<path d="M118 84 H176 C184 84 184 100 176 100 H118" fill="{A}" {S}/><path d="M30 70 H126 L116 146 C115 152 112 154 106 154 H50 C44 154 41 152 40 146 Z" fill="{G}" {S}/><path d="M26 62 H130 V78 H26 Z" fill="{GD}" {S}/><path d="M92 98 H108 M90 114 H106 M88 130 H104" stroke="{W}" stroke-width="4" stroke-linecap="round"/><circle cx="50" cy="54" r="8" fill="#a8713c" {S3}/><circle cx="72" cy="50" r="9" fill="#a8713c" {S3}/><circle cx="94" cy="52" r="8" fill="#a8713c" {S3}/>'),
    }
    return {**extra, "poop-lens": wrap(inner["spot-health"]), "puppy": wrap(inner["spot-puppies"]), "truck": wrap(inner["spot-services"]),
            "pile": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img">{at(100, 168, 1.35, poop() + flies())}</svg>\n'}


def lawn(fill=INK):
    """Grass edge for the top of the footer. Tiles sideways every 480 units."""
    import random
    r = random.Random(7)
    pts, x = "M0 60 V34", 0
    while x < 480:
        w = min(r.choice((10, 12, 14, 16)), 480 - x)
        pts += f" Q{x + w * .35:.1f} 28 {x + w * r.uniform(.3, .75):.1f} {r.randint(6, 20)} Q{x + w * .75:.1f} 28 {x + w} 34"
        x += w
    return svg(480, 60, f'<path d="{pts} V60 Z" fill="{fill}"/>')


def lost():
    b = (f'<path d="M10 250 C120 226 300 226 410 250 C420 270 400 284 380 284 H40 C20 284 0 270 10 250 Z" fill="{GL}"/>'
         + at(150, 262, 1, dog()) + at(300, 266, 1.1, poop() + flies()) + tuft(60, 264, .9) + tuft(378, 262, .8) + flower(236, 254))
    return svg(420, 290, b, "A dog sitting next to a small pile of poop")


def cta():
    b = (f'<path d="M6 150 C60 134 200 134 254 150 C258 162 246 168 236 168 H24 C12 168 2 162 6 150 Z" fill="{GL}"/>'
         + at(96, 156, .86, scooper(), " rotate(-8)") + at(172, 156, .62, dog()) + at(44, 158, .55, poop()) + tuft(222, 156, .6) + tuft(128, 160, .5))
    return svg(260, 172, b)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"hero": hero(), "footer-lawn": lawn(), "grass-edge": lawn("#fcfdf9"), "lost": lost(), "cta": cta(), **spots()}
    for name, s in files.items():
        (OUT / f"{name}.svg").write_text(s, encoding="utf-8", newline="\n")
    for name, s in drawings().items():
        (OUT.parent / "products" / f"{name}.svg").write_text(s, encoding="utf-8", newline="\n")
    print("wrote", len(files), "scenes")
