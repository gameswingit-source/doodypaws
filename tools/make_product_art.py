"""Draws the generic product-type illustrations in static/img/products/*.svg.

These stand in for product photos until Amazon's Creators API supplies real ones. They show the
kind of product (a bag roll, a scooper, a supplement tub), never a specific brand's packaging.
Run: python tools/make_product_art.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "static" / "img" / "products"
G, GD, GS, A, AS, W, INK, SAND, R, RS = ("#2e6b4f", "#23533d", "#e3f0e8", "#f2b544", "#fdf1d6", "#ffffff",
                                        "#1f2a24", "#f6efe2", "#c4472f", "#fdeee9")
S = f'stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'


def paw(x, y, s=1.0, c=W):
    return (f'<g fill="{c}" transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="6" rx="9" ry="7.5"/>'
            '<circle cx="-10" cy="-6" r="3.8"/><circle cx="-3.5" cy="-11" r="3.8"/>'
            '<circle cx="3.5" cy="-11" r="3.8"/><circle cx="10" cy="-6" r="3.8"/></g>')


def label(x, y, w, h, c=W):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}" {S}/>'


ART = {
    # poop bag roll with a bag pulled out
    "bags": f'''<path d="M118 92 C150 88 150 120 170 116 L172 146 C150 150 150 120 120 124 Z" fill="{GS}" {S}/>
<rect x="44" y="62" width="80" height="92" rx="14" fill="{G}" {S}/>
<ellipse cx="84" cy="62" rx="40" ry="12" fill="{GD}" {S}/><ellipse cx="84" cy="62" rx="12" ry="4" fill="{SAND}"/>
<path d="M50 96 H118 M50 124 H118" stroke="{GD}" stroke-width="3"/>''',
    # box of handle bags
    "handle-bags": f'''<path d="M92 58 C92 34 120 34 120 58" fill="none" {S}/>
<path d="M84 58 L128 58 L124 80 L88 80 Z" fill="{GS}" {S}/>
<rect x="46" y="76" width="112" height="82" rx="10" fill="{G}" {S}/>
{label(70, 98, 64, 36)}{paw(102, 117, .9, G)}''',
    # bag dispenser on a leash clip
    "dispenser": f'''<path d="M100 30 C86 30 86 52 100 52" fill="none" {S}/><circle cx="100" cy="58" r="8" fill="{A}" {S}/>
<rect x="62" y="64" width="76" height="98" rx="34" fill="{G}" {S}/>
<circle cx="100" cy="113" r="18" fill="{GD}" {S}/><path d="M100 131 C104 148 120 150 124 168" fill="none" stroke="{GS}" stroke-width="8" stroke-linecap="round"/>''',
    # rake and pan scooper
    "scooper": f'''<path d="M58 36 L76 140" {S}/><path d="M140 36 L120 128" {S}/>
<path d="M52 140 L104 140 L100 160 L56 160 Z" fill="{G}" {S}/>
<rect x="104" y="124" width="44" height="12" rx="3" fill="{A}" {S}/><path d="M110 136 v14 M120 136 v14 M130 136 v14 M140 136 v14" {S}/>''',
    # jaw-style scooper
    "jaw-scooper": f'''<path d="M70 36 L104 112" {S}/><rect x="58" y="30" width="22" height="16" rx="6" fill="{A}" {S}/>
<path d="M92 108 L132 108 L136 150 C120 166 96 166 88 150 Z" fill="{G}" {S}/>
<path d="M92 150 l6 -10 l6 10 l6 -10 l6 10 l6 -10 l6 10 l6 -10" fill="none" stroke="{W}" stroke-width="3"/>''',
    # yard / park waste station
    "station": f'''<rect x="92" y="62" width="16" height="104" fill="{GD}" {S}/>
<rect x="56" y="30" width="88" height="44" rx="8" fill="{G}" {S}/>{paw(100, 54, 1.1)}
<rect x="66" y="96" width="68" height="62" rx="8" fill="{A}" {S}/><path d="M72 108 H128" {S}/>
<path d="M70 166 H130" {S}/>''',
    # outdoor trash can with lid
    "trash-can": f'''<path d="M58 70 L142 70 L134 160 L66 160 Z" fill="#9aa5a0" {S}/>
<rect x="50" y="56" width="100" height="16" rx="5" fill="#c3cbc7" {S}/><path d="M88 56 C88 42 112 42 112 56" fill="none" {S}/>
<path d="M82 84 L86 148 M100 84 V148 M118 84 L114 148" stroke="{INK}" stroke-width="3" opacity=".45"/>''',
    # odor-sealing pail
    "pail": f'''<rect x="60" y="62" width="80" height="98" rx="16" fill="{G}" {S}/>
<path d="M60 76 C60 52 140 52 140 76 Z" fill="{GD}" {S}/><rect x="86" y="42" width="28" height="12" rx="5" fill="{A}" {S}/>
{label(76, 96, 48, 30)}{paw(100, 112, .8, G)}''',
    # in-ground digester
    "digester": f'''<path d="M30 112 H170" stroke="{GD}" stroke-width="6" stroke-linecap="round"/>
<path d="M30 112 H170 V170 H30 Z" fill="#c9a77c" opacity=".55"/>
<rect x="72" y="88" width="56" height="74" rx="10" fill="{G}" {S}/><ellipse cx="100" cy="88" rx="34" ry="10" fill="{A}" {S}/>
<path d="M44 108 l6 -10 l6 10 M146 108 l6 -10 l6 10" fill="none" stroke="{G}" stroke-width="4"/>''',
    # trigger spray bottle
    "spray": f'''<path d="M88 40 H122 L132 60 H84 Z" fill="{A}" {S}/><path d="M122 46 H146 L146 56" fill="none" {S}/>
<path d="M90 60 H118 L120 72 H88 Z" fill="{AS}" {S}/>
<path d="M80 72 H128 C134 72 138 80 138 90 V156 C138 162 134 166 128 166 H80 C74 166 70 162 70 156 V90 C70 80 74 72 80 72 Z" fill="{G}" {S}/>
{label(80, 100, 48, 40)}{paw(104, 121, .85, G)}''',
    # supplement or powder tub
    "tub": f'''<rect x="54" y="64" width="92" height="96" rx="14" fill="{G}" {S}/>
<rect x="48" y="50" width="104" height="22" rx="8" fill="{A}" {S}/>
{label(68, 92, 64, 44)}{paw(100, 115, 1.0, G)}''',
    # portable carpet spot cleaner: body, clear tank, carry handle, hose and nozzle
    "spot-cleaner": f'''<rect x="44" y="78" width="88" height="86" rx="16" fill="{G}" {S}/>
<rect x="54" y="58" width="52" height="34" rx="8" fill="{GS}" {S}/><path d="M60 80 H100" stroke="#7fb3d5" stroke-width="8"/>
<path d="M62 58 V40 H112 V78" fill="none" {S}/>
<path d="M132 120 C162 120 170 100 160 80 C152 64 136 62 132 46" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
<path d="M124 34 H146 L150 48 H120 Z" fill="{A}" {S}/>
{label(58, 110, 48, 30)}{paw(82, 125, .8, G)}<circle cx="60" cy="168" r="0" fill="none"/>''',
    # chews jar with a chew
    "chews": f'''<rect x="58" y="62" width="84" height="98" rx="18" fill="{G}" {S}/>
<rect x="64" y="46" width="72" height="20" rx="7" fill="{A}" {S}/>
{label(72, 92, 56, 40)}<path d="M132 138 C150 126 168 140 160 156 C150 170 128 160 132 138 Z" fill="#b5713b" {S}/>''',
    # pill or softgel bottle with capsules
    "capsules": f'''<rect x="66" y="60" width="68" height="100" rx="14" fill="{W}" {S}/>
<rect x="62" y="42" width="76" height="22" rx="6" fill="{G}" {S}/>{label(74, 92, 52, 40, GS)}
<rect x="134" y="132" width="34" height="16" rx="8" fill="{A}" {S} transform="rotate(-25 151 140)"/>''',
    # pump bottle of oil
    "oil": f'''<path d="M96 30 H130 V40" fill="none" {S}/><rect x="92" y="30" width="16" height="26" fill="{A}" {S}/>
<path d="M84 56 H116 L120 72 H80 Z" fill="{A}" {S}/>
<path d="M78 72 H122 C130 72 136 80 136 90 V156 C136 162 132 166 126 166 H74 C68 166 64 162 64 156 V90 C64 80 70 72 78 72 Z" fill="#e0a43a" {S}/>
<path d="M100 104 C86 122 90 140 100 140 C110 140 114 122 100 104 Z" fill="{W}" {S}/>''',
    # squeeze bottle with nozzle (ear cleaner)
    "ear-bottle": f'''<path d="M94 26 L106 26 L110 52 H90 Z" fill="{W}" {S}/>
<rect x="84" y="52" width="32" height="14" rx="4" fill="{G}" {S}/>
<path d="M74 66 H126 C132 66 136 72 136 80 V156 C136 162 132 166 126 166 H74 C68 166 64 162 64 156 V80 C64 72 68 66 74 66 Z" fill="{GS}" {S}/>
{label(76, 96, 48, 44)}<path d="M96 108 C112 108 112 128 98 128 C104 122 102 114 96 114" fill="none" stroke="{G}" stroke-width="4" stroke-linecap="round"/>''',
    # shampoo bottle with flip cap
    "shampoo": f'''<rect x="78" y="40" width="44" height="20" rx="6" fill="{A}" {S}/>
<path d="M72 60 H128 C138 60 144 72 144 86 V152 C144 160 138 166 130 166 H70 C62 166 56 160 56 152 V86 C56 72 62 60 72 60 Z" fill="{G}" {S}/>
{label(72, 92, 56, 44)}<circle cx="150" cy="48" r="8" fill="{W}" {S}/><circle cx="160" cy="70" r="5" fill="{W}" {S}/>''',
    # pack of wipes
    "wipes": f'''<path d="M46 86 C46 70 154 70 154 86 V140 C154 156 46 156 46 140 Z" fill="{G}" {S}/>
<rect x="74" y="72" width="52" height="24" rx="10" fill="{A}" {S}/>
<path d="M88 80 C96 60 110 60 116 76 L104 86 Z" fill="{W}" {S}/>{paw(100, 124, 1.0)}''',
    # dog diaper or belly band
    "diaper": f'''<path d="M44 76 C70 66 130 66 156 76 L148 118 C130 140 70 140 52 118 Z" fill="{W}" {S}/>
<rect x="44" y="72" width="22" height="24" rx="5" fill="{A}" {S}/><rect x="134" y="72" width="22" height="24" rx="5" fill="{A}" {S}/>
<circle cx="100" cy="112" r="10" fill="none" stroke="{G}" stroke-width="4"/><path d="M60 128 C80 146 120 146 140 128" fill="none" stroke="{GS}" stroke-width="6"/>''',
    # pee pad
    "pads": f'''<path d="M40 74 L140 58 L164 118 L62 136 Z" fill="{W}" {S}/>
<path d="M56 82 L136 70 L150 112 L70 124 Z" fill="#cfe6f2"/>
<path d="M76 92 L134 84 M82 108 L140 100" stroke="{W}" stroke-width="3"/>{paw(108, 100, .9, "#7fb6d3")}''',
    # indoor potty with grass
    "potty": f'''<rect x="40" y="104" width="120" height="44" rx="10" fill="{G}" {S}/>
<path d="M48 104 l6 -16 l6 16 l6 -18 l6 18 l6 -16 l6 16 l6 -18 l6 18 l6 -16 l6 16 l6 -18 l6 18 l6 -16 l6 16 l6 -18 l6 16" fill="#6fb36a" {S}/>
<path d="M54 126 H146" stroke="{GD}" stroke-width="3"/>''',
    # wire crate
    "crate": f'''<rect x="40" y="58" width="120" height="96" rx="6" fill="{SAND}" {S}/>
<path d="M58 58 V154 M76 58 V154 M94 58 V154 M112 58 V154 M130 58 V154 M148 58 V154 M40 90 H160 M40 122 H160" stroke="{INK}" stroke-width="2.5"/>
<rect x="40" y="148" width="120" height="10" rx="3" fill="{G}" {S}/><rect x="88" y="40" width="24" height="18" rx="5" fill="none" {S}/>''',
    # exercise pen
    "pen": f'''<path d="M30 78 L70 64 L130 64 L170 78 L170 140 L130 156 L70 156 L30 140 Z" fill="{SAND}" {S}/>
<path d="M50 72 V148 M70 64 V156 M100 64 V156 M130 64 V156 M150 72 V148 M30 108 L70 110 L130 110 L170 108" stroke="{INK}" stroke-width="2.5"/>''',
    # dog bed or pad
    "bed": f'''<rect x="32" y="92" width="136" height="54" rx="22" fill="{G}" {S}/>
<rect x="48" y="104" width="104" height="30" rx="14" fill="{GS}" {S}/>{paw(100, 120, .9, G)}''',
    # canned food or pumpkin
    "can": f'''<rect x="60" y="58" width="80" height="102" rx="8" fill="{A}" {S}/>
<ellipse cx="100" cy="58" rx="40" ry="10" fill="#d7dcd9" {S}/>
<rect x="60" y="88" width="80" height="44" fill="{W}" {S}/>
<path d="M100 96 C84 96 80 126 100 126 C120 126 116 96 100 96 Z" fill="#e8913a" {S}/><path d="M100 96 V90" {S}/>''',
    # bag of dry food
    "food-bag": f'''<path d="M58 54 H142 L150 160 H50 Z" fill="{G}" {S}/><path d="M58 54 L66 40 H134 L142 54" fill="{GD}" {S}/>
{label(70, 92, 60, 44)}<path d="M84 114 a10 6 0 1 0 20 0 a10 6 0 1 0 -20 0 M100 120 a8 5 0 1 0 16 0" fill="#b5713b"/>''',
    # support harness with handle
    "harness": f'''<path d="M82 64 C82 40 118 40 118 64" fill="none" stroke="{A}" stroke-width="10" stroke-linecap="round"/>
<path d="M44 92 C70 64 130 64 156 92 L148 136 C120 154 80 154 52 136 Z" fill="{G}" {S}/>
<path d="M60 104 H140" stroke="{GS}" stroke-width="5"/><rect x="92" y="96" width="16" height="16" rx="3" fill="{A}" {S}/>''',
    # paw boots and grips
    "boots": f'''<path d="M58 54 H96 V128 C96 146 84 156 66 156 H44 C40 156 38 152 40 148 L58 128 Z" fill="{G}" {S}/>
<path d="M58 70 H96" stroke="{A}" stroke-width="6"/>
<path d="M112 70 H150 V136 C150 152 140 160 124 160 H104 C100 160 98 156 100 152 L112 136 Z" fill="{GD}" {S}/>
<path d="M112 86 H150" stroke="{A}" stroke-width="6"/>''',
    # pet ramp
    "ramp": f'''<path d="M36 150 L150 70 L164 70 L164 150 Z" fill="{G}" {S}/>
<path d="M58 140 L72 130 M82 124 L96 114 M106 106 L120 96 M130 90 L144 80" stroke="{GS}" stroke-width="5" stroke-linecap="round"/>''',
    # recovery cone
    "cone": f'''<path d="M44 58 L156 58 L124 146 L76 146 Z" fill="#cfe6f2" fill-opacity=".85" {S}/>
<ellipse cx="100" cy="146" rx="24" ry="8" fill="{W}" {S}/><path d="M60 72 H140" stroke="{W}" stroke-width="4"/>''',
    # flea and tick topical
    "flea": f'''<rect x="44" y="52" width="112" height="100" rx="10" fill="{G}" {S}/>
<path d="M76 80 L98 80 L104 92 V130 C104 136 98 140 92 140 H82 C76 140 70 136 70 130 V92 Z" fill="{W}" {S}/>
<path d="M118 80 L140 80 L146 92 V130 C146 136 140 140 134 140 H124 C118 140 112 136 112 130 V92 Z" fill="{W}" {S}/>
<path d="M80 108 H94 M122 108 H136" stroke="{A}" stroke-width="5" stroke-linecap="round"/>''',
    # basket muzzle
    "muzzle": f'''<path d="M58 70 C58 50 142 50 142 70 V124 C142 150 58 150 58 124 Z" fill="{GS}" {S}/>
<path d="M58 92 H142 M58 116 H142 M82 56 V146 M100 54 V148 M118 56 V146" stroke="{G}" stroke-width="4"/>
<path d="M58 70 C40 60 34 44 44 36" fill="none" stroke="{A}" stroke-width="6" stroke-linecap="round"/>''',
    # slow feeder bowl
    "bowl": f'''<path d="M36 100 H164 L150 146 C146 154 140 158 132 158 H68 C60 158 54 154 50 146 Z" fill="{G}" {S}/>
<ellipse cx="100" cy="100" rx="64" ry="16" fill="{GS}" {S}/>
<path d="M68 100 C80 88 92 112 104 100 C116 88 128 112 138 100" fill="none" stroke="{G}" stroke-width="5" stroke-linecap="round"/>''',
    # covered litter box
    "litter-box": f'''<rect x="44" y="70" width="112" height="84" rx="12" fill="{G}" {S}/>
<path d="M44 92 H156" stroke="{GD}" stroke-width="3"/><ellipse cx="100" cy="70" rx="36" ry="8" fill="{GS}" {S}/>
<path d="M84 70 l6 -6 l6 6 l6 -6 l6 6 l6 -6" fill="none" stroke="{G}" stroke-width="3"/>''',
    # potty bells
    "bells": f'''<path d="M100 26 V170" stroke="{G}" stroke-width="12" stroke-linecap="round"/>
<circle cx="100" cy="64" r="16" fill="{A}" {S}/><circle cx="100" cy="104" r="16" fill="{A}" {S}/><circle cx="100" cy="144" r="16" fill="{A}" {S}/>
<path d="M92 64 H108 M92 104 H108 M92 144 H108" {S}/>''',
    # water fountain
    "fountain": f'''<path d="M56 108 H144 L136 154 H64 Z" fill="{W}" {S}/>
<ellipse cx="100" cy="108" rx="44" ry="10" fill="#cfe6f2" {S}/>
<path d="M100 104 C100 70 132 66 136 92" fill="none" stroke="#5aa6d1" stroke-width="6" stroke-linecap="round"/>
<path d="M64 140 H136" stroke="{G}" stroke-width="6"/>''',
    # pet trimmer
    "trimmer": f'''<path d="M78 70 H122 V150 C122 160 116 166 106 166 H94 C84 166 78 160 78 150 Z" fill="{G}" {S}/>
<rect x="74" y="44" width="52" height="28" rx="6" fill="#c3cbc7" {S}/>
<path d="M80 44 V36 M88 44 V36 M96 44 V36 M104 44 V36 M112 44 V36 M120 44 V36" {S}/><circle cx="100" cy="104" r="8" fill="{A}" {S}/>''',
    # lawn repair seed bag
    "lawn": f'''<path d="M60 48 H140 L146 160 H54 Z" fill="{A}" {S}/><path d="M60 48 L68 36 H132 L140 48" fill="#e0a43a" {S}/>
<rect x="54" y="118" width="92" height="42" fill="#6fb36a" {S}/>
<path d="M66 118 l4 -10 l4 10 M84 118 l4 -12 l4 12 M104 118 l4 -10 l4 10 M122 118 l4 -12 l4 12" fill="none" stroke="{G}" stroke-width="3"/>
{paw(100, 82, 1.0, G)}''',
    # non-slip runner rug
    "rug": f'''<path d="M30 92 L152 66 L172 116 L50 144 Z" fill="{G}" {S}/>
<path d="M50 102 L150 80 L162 110 L62 132 Z" fill="none" stroke="{A}" stroke-width="4"/>''',
    # balm tin
    "balm": f'''<ellipse cx="100" cy="128" rx="54" ry="18" fill="{GD}" {S}/><rect x="46" y="100" width="108" height="28" fill="{G}"/>
<path d="M46 100 V128 M154 100 V128" {S}/><ellipse cx="100" cy="100" rx="54" ry="18" fill="{A}" {S}/>{paw(100, 102, .8, G)}''',
    # sachet box (powder packets)
    "sachets": f'''<rect x="50" y="70" width="100" height="88" rx="8" fill="{G}" {S}/>
<path d="M64 70 L72 44 H96 L92 70 M98 70 L106 40 H130 L124 70" fill="{W}" {S}/>
{label(68, 96, 64, 40)}{paw(100, 116, .85, G)}''',
}

MAIN_LABEL = {
    "bags": "poop bag roll", "handle-bags": "box of poop bags", "dispenser": "poop bag dispenser",
    "scooper": "rake and pan pooper scooper", "jaw-scooper": "jaw-style pooper scooper", "station": "dog waste station",
    "trash-can": "outdoor trash can", "pail": "dog waste pail", "digester": "in-ground dog waste digester",
    "spray": "spray bottle", "tub": "supplement tub", "chews": "jar of soft chews", "capsules": "bottle of capsules",
    "oil": "pump bottle of fish oil", "ear-bottle": "ear cleaner bottle", "shampoo": "shampoo bottle",
    "wipes": "pack of wipes", "diaper": "dog diaper", "pads": "pee pad", "potty": "indoor grass potty",
    "crate": "wire dog crate", "pen": "exercise pen", "bed": "dog bed", "can": "can of pumpkin or food",
    "food-bag": "bag of dog food", "harness": "support harness", "boots": "dog boots", "ramp": "pet ramp",
    "cone": "recovery cone", "flea": "flea and tick treatment", "muzzle": "basket muzzle", "bowl": "slow feeder bowl",
    "litter-box": "covered litter box", "bells": "potty bells", "fountain": "pet water fountain",
    "trimmer": "pet trimmer", "lawn": "lawn repair seed", "rug": "runner rug", "balm": "tin of paw balm",
    "treats": "tub of small dog treats", "comb": "flea comb", "cup": "measuring cup of kibble",
    "sachets": "box of probiotic packets", "spot-cleaner": "portable carpet spot cleaner",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, body in ART.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img">'
               f'{body}</svg>\n')  # no background: the page supplies the tint
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"wrote {len(ART)} illustrations to {OUT}")


if __name__ == "__main__":
    main()
